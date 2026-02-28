import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_synthetic_transactions(num_users=3, days=90):
    """
    Generates synthetic transaction data for multiple users.
    Simulates different spending profiles like:
    1. The Emotional Spender (late night spikes, non-essentials)
    2. The Disciplined Saver (regular, essentials, rare spikes)
    3. The Weekend Spurger (high frequency on weekends)
    """
    np.random.seed(42)
    random.seed(42)
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    categories = {
        'essential': ['Groceries', 'Utilities', 'Rent', 'Transport', 'Healthcare'],
        'non_essential': ['Gaming', 'Dining Out', 'Fashion', 'Entertainment', 'Electronics']
    }
    
    profiles = ['Emotional Spender', 'Disciplined Saver', 'Weekend Spurger']
    
    all_transactions = []
    
    for i in range(num_users):
        user_id = f"USR{str(i+1).zfill(3)}"
        profile = profiles[i % len(profiles)]
        
        current_date = start_date
        while current_date <= end_date:
            # Base probability of a transaction on a given hour
            for hour in range(24):
                prob = 0.05 # base prob
                
                # Profile specific adjustments
                if profile == 'Emotional Spender':
                    if hour >= 22 or hour <= 3:
                        prob += 0.2 # High chance of late night spending
                    if current_date.day >= 25:
                        prob += 0.1 # End of month surge
                        
                elif profile == 'Weekend Spurger':
                    if current_date.weekday() >= 5: # Weekend
                        prob += 0.3
                    
                elif profile == 'Disciplined Saver':
                    # Mostly active during day, low frequency
                    if 9 <= hour <= 20:
                        prob = 0.08
                    else:
                        prob = 0.01

                # Decide if transaction happens
                if random.random() < prob:
                    # Decide category
                    cat_type = 'essential' if random.random() < 0.7 else 'non_essential'
                    
                    if profile == 'Emotional Spender' and (hour >= 22 or hour <= 3):
                        cat_type = 'non_essential'
                    elif profile == 'Weekend Spurger' and current_date.weekday() >= 5:
                        cat_type = 'non_essential'

                    merchant = random.choice(categories[cat_type])
                    
                    # Amount
                    if cat_type == 'essential':
                        amount = round(np.random.lognormal(mean=3.0, sigma=0.8), 2)
                    else:
                        if profile == 'Emotional Spender':
                            amount = round(np.random.lognormal(mean=4.0, sigma=1.0), 2)
                        elif profile == 'Weekend Spurger':
                            amount = round(np.random.lognormal(mean=4.5, sigma=0.8), 2)
                        else:
                            amount = round(np.random.lognormal(mean=3.0, sigma=0.5), 2)

                    # Ensure realistic minimums
                    amount = max(amount, 1.0)
                    
                    tx_time = current_date.replace(hour=hour, minute=random.randint(0, 59))
                    
                    all_transactions.append({
                        'transaction_id': f"TXN{random.randint(100000, 999999)}",
                        'user_id': user_id,
                        'profile': profile, # Ground truth for display
                        'timestamp': tx_time,
                        'amount': amount,
                        'merchant_category': merchant,
                        'category_type': cat_type
                    })
                    
            current_date += timedelta(days=1)
            
    df = pd.DataFrame(all_transactions)
    # Sort by time
    df = df.sort_values(by=['user_id', 'timestamp']).reset_index(drop=True)
    return df

if __name__ == "__main__":
    df = generate_synthetic_transactions(num_users=3, days=90)
    print(f"Generated {len(df)} transactions.")
    df.to_csv("synthetic_transactions.csv", index=False)
    print(df.head())
