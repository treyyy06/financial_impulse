import pandas as pd
import numpy as np

def calculate_features(df):
    """
    Calculates features for the risk scoring model.
    Assumes df has ['timestamp', 'amount', 'merchant_category', 'category_type']
    """
    df = df.copy()
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Time-based features
    df['hour'] = df['timestamp'].dt.hour
    df['is_late_night'] = ((df['hour'] >= 22) | (df['hour'] <= 3)).astype(int)
    df['is_weekend'] = (df['timestamp'].dt.weekday >= 5).astype(int)
    df['is_end_of_month'] = (df['timestamp'].dt.day >= 25).astype(int)
    
    # Category features
    df['is_non_essential'] = (df['category_type'] == 'non_essential').astype(int)
    
    # Calculate rolling frequency (e.g. transactions in the last 48 hours)
    # We do this per user. The input df should be data for a single user, sorted.
    df = df.sort_values('timestamp')
    rolling_count = df.set_index('timestamp').rolling('48h')['transaction_id'].count().values
    df['tx_count_48h'] = rolling_count
    
    # A spike is if they do more than 4 transactions in 48h (just heuristic)
    df['is_frequency_spike'] = (df['tx_count_48h'] > 4).astype(int)
    
    return df

def calculate_risk_score_and_profile(user_df):
    """
    Calculates the overall risk score and assigns a behavioural profile and nudges.
    Takes a single user's transaction dataframe.
    """
    if len(user_df) == 0:
        return 0, "Unknown", [], pd.DataFrame()
        
    df = calculate_features(user_df)
    
    # Aggregate stats over the recent period (last 30 transactions) to make it highly reactive to new data
    recent_df = df.tail(30)
    total_tx = len(recent_df)
    total_spent = recent_df['amount'].sum()
    
    late_night_ratio = recent_df['is_late_night'].mean() if total_tx > 0 else 0
    weekend_ratio = recent_df['is_weekend'].mean() if total_tx > 0 else 0
    non_essential_ratio = recent_df['is_non_essential'].mean() if total_tx > 0 else 0
    
    # Find active spikes
    recent_spikes = recent_df['is_frequency_spike'].iloc[-10:].sum() if total_tx > 0 else 0
    
    # Score out of 100
    # Weights (heuristic)
    score = (
        (late_night_ratio * 30) + 
        (non_essential_ratio * 40) + 
        (min(recent_spikes / 5.0, 1.0) * 20) + 
        (weekend_ratio * 10)
    )
    score = min(max(int(score), 0), 100)
    
    # Profile assignment
    nudges = []
    
    if score >= 70:
        if late_night_ratio > 0.3:
            profile = "Emotional Spender"
            nudges.append("🚨 We noticed several late-night purchases. Try a 24-hour cart abandonment rule!")
        else:
            profile = "Impulsive Shopper"
            nudges.append("🚨 Your transaction frequency has spiked recently. Review your non-essential spending.")
    elif weekend_ratio > 0.4 and non_essential_ratio > 0.5:
        profile = "Weekend Spurger"
        score = max(score, 60) # Bump up risk if they are heavy weekend spurgers
        nudges.append("⚠️ Most of your spending happens on weekends. Try setting a specific weekend budget.")
    elif non_essential_ratio <= 0.3:
        profile = "Disciplined Saver"
        score = min(score, 30)
        nudges.append("✅ Great job keeping non-essential spending low!")
    else:
        profile = "Moderate Spender"
        nudges.append("📊 You are maintaining a balanced spending profile.")
        
    if df['is_end_of_month'].iloc[-10:].mean() > 0.5 and total_spent > 500:
        nudges.append("📅 Watch out for end-of-month splurges as pay day approaches.")
        
    return score, profile, nudges, df

def calculate_historical_scores(user_df):
    """
    Simulates the risk score over time for plotting a trend line.
    Calculates the score at each transaction point based on the trailing window.
    """
    scores = []
    dates = []
    
    if len(user_df) == 0:
        return pd.DataFrame(columns=['timestamp', 'Score'])
        
    user_df = user_df.sort_values('timestamp').reset_index(drop=True)
    
    # Start calculating after the first 5 transactions
    start_idx = min(5, len(user_df))
    
    for i in range(start_idx, len(user_df) + 1):
        window_df = user_df.iloc[:i] 
        score, _, _, _ = calculate_risk_score_and_profile(window_df)
        scores.append(score)
        dates.append(user_df.iloc[i-1]['timestamp'])
        
    return pd.DataFrame({'timestamp': dates, 'Score': scores})
