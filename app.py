import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from analytics import calculate_risk_score_and_profile, calculate_features, calculate_historical_scores

st.set_page_config(page_title="Financial Impulse Detector", layout="wide", page_icon="💳")

# Custom CSS for better aesthetics
st.markdown("""
<style>
    .risk-score-box {
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        color: white;
    }
    .high-risk { background-color: #ff4b4b; }
    .medium-risk { background-color: #ffa500; }
    .low-risk { background-color: #00cc66; }
    
    .profile-box {
        padding: 15px;
        background-color: #f0f2f6;
        border-radius: 10px;
        text-align: center;
        font-weight: bold;
        color: #31333F;
    }
    .nudge-box {
        padding: 15px;
        background-color: #e6f3ff;
        border-left: 5px solid #0066cc;
        border-radius: 5px;
        margin-bottom: 10px;
        color: #31333F;
    }
    
    /* Dark mode support for info boxes */
    @media (prefers-color-scheme: dark) {
        .profile-box, .nudge-box {
            background-color: #262730;
            color: #FAFAFA;
        }
    }
</style>
""", unsafe_allow_html=True)

st.title("💸 Financial Impulse Behaviour Detector")
st.markdown("This dashboard identifies patterns like Late-night splurges, Weekend spikes, and Emotional spending to predict impulsive behaviour and suggest personalized nudges.")

@st.cache_data
def load_data():
    try:
        df = pd.read_csv("synthetic_transactions.csv")
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df
    except FileNotFoundError:
        st.error("Data not found. Please run the data generator script first.")
        return pd.DataFrame()

df = load_data()

if not df.empty:
    st.sidebar.header("User Selection")
    users = df['user_id'].unique()
    selected_user = st.sidebar.selectbox("Select a User Profile", users)
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("👤 Create New User")
    with st.sidebar.form("create_user_form"):
        new_username = st.text_input("New User ID (e.g. USR999)")
        create_user_btn = st.form_submit_button("Create User")
        
        if create_user_btn and new_username:
            if new_username in users:
                st.sidebar.error("User already exists!")
            else:
                new_row = {
                    'transaction_id': f"TXN{np.random.randint(100000, 999999)}",
                    'user_id': new_username,
                    'profile': "New User",
                    'timestamp': pd.to_datetime('today'),
                    'amount': 0.0,
                    'merchant_category': 'Utilities',
                    'category_type': 'essential'
                }
                existing_df = pd.read_csv("synthetic_transactions.csv") 
                new_df = pd.DataFrame([new_row])
                updated_df = pd.concat([existing_df, new_df], ignore_index=True)
                updated_df.to_csv("synthetic_transactions.csv", index=False)
                st.cache_data.clear()
                st.rerun()

    st.sidebar.markdown("---")
    st.sidebar.subheader("➕ Add Transaction")
    
    with st.sidebar.form("add_tx_form"):
        tx_amount = st.number_input("Amount ($)", min_value=1.0, value=20.0, step=1.0)
        
        category_options = {
            'Groceries': 'essential', 'Utilities': 'essential', 'Rent': 'essential', 
            'Transport': 'essential', 'Healthcare': 'essential',
            'Gaming': 'non_essential', 'Dining Out': 'non_essential', 'Fashion': 'non_essential', 
            'Entertainment': 'non_essential', 'Electronics': 'non_essential'
        }
        tx_merchant = st.selectbox("Merchant Category", list(category_options.keys()))
        
        tx_date = st.date_input("Date", value=pd.to_datetime('today'))
        tx_time = st.time_input("Time", value=pd.to_datetime('now').time())
        tx_timestamp = pd.to_datetime(f"{tx_date} {tx_time}")

        submit_btn = st.form_submit_button("Submit Transaction")

        if submit_btn:
            new_row = {
                'transaction_id': f"TXN{np.random.randint(100000, 999999)}",
                'user_id': selected_user,
                'profile': df[df['user_id'] == selected_user]['profile'].iloc[0] if not df[df['user_id'] == selected_user].empty else "Unknown",
                'timestamp': tx_timestamp,
                'amount': tx_amount,
                'merchant_category': tx_merchant,
                'category_type': category_options[tx_merchant]
            }
            
            existing_df = pd.read_csv("synthetic_transactions.csv") 
            new_df = pd.DataFrame([new_row])
            updated_df = pd.concat([existing_df, new_df], ignore_index=True)
            updated_df = updated_df.sort_values(by=['user_id', 'timestamp']).reset_index(drop=True)
            updated_df.to_csv("synthetic_transactions.csv", index=False)
            
            st.cache_data.clear()
            st.rerun()

    user_data = df[df['user_id'] == selected_user].copy()
    
    # Analytics Engine
    score, profile, nudges, feat_df = calculate_risk_score_and_profile(user_data)
    
    # Top Row: Metrics and Profile
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        st.subheader("Impulse Risk")
        risk_class = "high-risk" if score >= 70 else "medium-risk" if score >= 40 else "low-risk"
        st.markdown(f'<div class="risk-score-box {risk_class}"><h2>{score} / 100</h2></div>', unsafe_allow_html=True)
        
    with col2:
        st.subheader("Behaviour Profile")
        st.markdown(f'<div class="profile-box"><h3>{profile}</h3></div>', unsafe_allow_html=True)
        
    with col3:
        st.subheader("Personalized Nudges")
        if nudges:
            for nudge in nudges:
                st.markdown(f'<div class="nudge-box">{nudge}</div>', unsafe_allow_html=True)
        else:
            st.info("No urgent nudges at this time.")

    st.markdown("---")
    
    # Middle Row: Risk Trend and Spending Timeline
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.subheader("Risk Score Trend")
        # Calculate historical trend
        trend_df = calculate_historical_scores(user_data)
        if not trend_df.empty:
            fig1 = px.line(trend_df, x='timestamp', y='Score', title="Impulse Risk Score Over Time", markers=True)
            # Add colored horizontal zones for risk levels
            fig1.add_hrect(y0=0, y1=40, line_width=0, fillcolor="green", opacity=0.1)
            fig1.add_hrect(y0=40, y1=70, line_width=0, fillcolor="orange", opacity=0.1)
            fig1.add_hrect(y0=70, y1=100, line_width=0, fillcolor="red", opacity=0.1)
            fig1.update_yaxes(range=[0, 105])
            st.plotly_chart(fig1, use_container_width=True)
        else:
            st.info("Not enough data to show a trend yet.")
            
    with col_chart2:
        st.subheader("Transaction Timeline")
        fig2 = px.scatter(feat_df, x='timestamp', y='amount', color='category_type', 
                          size='amount', hover_data=['merchant_category'],
                          title="Recent Transactions (Bubble Size = Amount)")
        st.plotly_chart(fig2, use_container_width=True)
        
    st.markdown("---")
    
    # Bottom Row: Underlying Data
    st.subheader("Engineered Feature View (Recent Transactions)")
    display_cols = ['timestamp', 'merchant_category', 'amount', 'category_type', 'is_late_night', 'is_frequency_spike']
    st.dataframe(feat_df.tail(15)[display_cols].sort_values('timestamp', ascending=False), use_container_width=True)
