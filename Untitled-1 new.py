
"""
SmartSalary FinTech MVP - Streamlit Frontend
AI-Powered Secure Transaction Platform with Real-Time Fraud Detection
"""
import streamlit as st
import requests
import json
from datetime import datetime

# ============ PAGE SETUP ============
st.set_page_config(
    page_title="SmartSalary FinTech",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Backend URL
API_URL = "http://localhost:5000"

# ============ SESSION STATE ============
if "token" not in st.session_state:
    st.session_state.token = None
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "email" not in st.session_state:
    st.session_state.email = None

# ============ HELPER FUNCTIONS ============

def get_headers():
    """Get authorization headers"""
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}

def check_backend():
    """Check if backend is running"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False

# ============ AUTH SECTION ============
if not st.session_state.token:
    st.title("💰 SmartSalary – FinTech MVP")
    st.write("AI-powered secure transaction platform with fraud detection")
    
    # Check backend
    if not check_backend():
        st.error("⚠️ Backend not responding. Make sure to run `python main.py` in backend/")
        st.stop()
    
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    # ---- LOGIN TAB ----
    with tab1:
        st.subheader("🔐 Login")
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")
        
        if st.button("Login", key="login_btn"):
            if email and password:
                try:
                    response = requests.post(
                        f"{API_URL}/auth/login",
                        json={"email": email, "password": password}
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        st.session_state.token = data["access_token"]
                        st.session_state.email = email
                        st.success("✅ Login successful!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid email or password")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
            else:
                st.warning("Please enter email and password")
    
    # ---- REGISTER TAB ----
    with tab2:
        st.subheader("📝 Register New Account")
        first_name = st.text_input("First Name", key="reg_first")
        last_name = st.text_input("Last Name", key="reg_last")
        email = st.text_input("Email", key="reg_email")
        password = st.text_input("Password (min 8 chars)", type="password", key="reg_password")
        phone = st.text_input("Phone (optional)", key="reg_phone")
        
        if st.button("Register", key="register_btn"):
            if first_name and last_name and email and password:
                try:
                    response = requests.post(
                        f"{API_URL}/auth/register",
                        json={
                            "first_name": first_name,
                            "last_name": last_name,
                            "email": email,
                            "password": password,
                            "phone": phone if phone else None
                        }
                    )
                    
                    if response.status_code == 200:
                        st.success("✅ Account created! Now login with your credentials.")
                    else:
                        st.error(f"❌ Registration failed: {response.json().get('detail', 'Unknown error')}")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
            else:
                st.warning("Please fill in all required fields")
    
    # Demo credentials info
    with st.expander("📚 Demo Credentials"):
        st.info("""
        **Test Users (Pre-created):**
        - alice@example.com / SecurePass123
        - bob@example.com / BobPassword456
        - charlie@example.com / CharlieSecure789
        """)

# ============ MAIN DASHBOARD ============
else:
    # Sidebar
    with st.sidebar:
        st.write(f"👤 Logged in as: **{st.session_state.email}**")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.token = None
            st.session_state.email = None
            st.session_state.user_id = None
            st.rerun()
    
    st.title("💰 SmartSalary Dashboard")
    st.write("Secure Transactions with AI-Powered Fraud Detection")
    
    # Navigation tabs
    tab_wallet, tab_transactions, tab_fraud, tab_insights = st.tabs([
        "🏦 Wallet", "💳 Transactions", "🛡️ Fraud Detection", "📊 Insights"
    ])
    
    # ---- WALLET TAB ----
    with tab_wallet:
        st.subheader("Wallet Management")
        
        col1, col2 = st.columns(2)
        
        # Get balance
        with col1:
            if st.button("Refresh Balance"):
                try:
                    response = requests.get(
                        f"{API_URL}/wallet/balance",
                        headers=get_headers()
                    )
                    if response.status_code == 200:
                        balance = response.json()["balance"]
                        st.metric("Current Balance", f"₹ {balance:,.2f}", delta=None)
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        
        # Deposit
        with col2:
            st.subheader("💵 Add Funds")
            amount = st.number_input("Amount (₹)", min_value=100, step=100)
            if st.button("Deposit"):
                try:
                    response = requests.post(
                        f"{API_URL}/wallet/deposit?amount={amount}",
                        headers=get_headers()
                    )
                    if response.status_code == 200:
                        data = response.json()
                        st.success(f"✅ {data['message']}")
                        st.info(f"New Balance: ₹ {data['new_balance']:,.2f}")
                    else:
                        st.error(f"❌ {response.json().get('detail', 'Error')}")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    # ---- TRANSACTIONS TAB ----
    with tab_transactions:
        st.subheader("Transaction History")
        
        col1, col2 = st.columns([3, 1])
        with col2:
            if st.button("🔄 Refresh"):
                pass
        
        # Get transactions
        try:
            response = requests.get(
                f"{API_URL}/transactions?limit=20",
                headers=get_headers()
            )
            
            if response.status_code == 200:
                txns = response.json()["transactions"]
                
                if txns:
                    for txn in txns[:10]:
                        with st.expander(
                            f"💳 {txn['transaction_type']} - ₹{txn['amount']} - {txn['status']}"
                        ):
                            col1, col2 = st.columns(2)
                            with col1:
                                st.write(f"**ID:** {txn['transaction_id']}")
                                st.write(f"**Type:** {txn['transaction_type']}")
                                st.write(f"**Amount:** ₹ {txn['amount']:,.2f}")
                            with col2:
                                st.write(f"**Status:** {txn['status']}")
                                st.write(f"**Risk Level:** {txn.get('risk_level', 'N/A')}")
                                st.write(f"**Created:** {txn['created_at'][:10]}")
                else:
                    st.info("No transactions yet")
        except Exception as e:
            st.error(f"Error: {str(e)}")
        
        # Create new transaction
        st.divider()
        st.subheader("➕ Create Transaction")
        
        col1, col2 = st.columns(2)
        with col1:
            amount = st.number_input("Amount (₹)", min_value=1, step=100, key="txn_amount")
            txn_type = st.selectbox("Type", ["PAYMENT", "TRANSFER", "WITHDRAWAL"])
        
        with col2:
            merchant = st.text_input("Recipient/Merchant", key="txn_merchant")
            category = st.selectbox(
                "Category",
                ["Shopping", "Groceries", "Fuel", "Gambling", "Adult", "Other"]
            )
        
        location = st.text_input("Location", value="Mumbai")
        
        if st.button("💳 Process Transaction"):
            try:
                response = requests.post(
                    f"{API_URL}/transactions/create",
                    headers=get_headers(),
                    json={
                        "amount": amount,
                        "transaction_type": txn_type,
                        "recipient": merchant,
                        "merchant_category": category,
                        "location": location
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Show risk assessment
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        risk_color = {
                            "LOW": "🟢",
                            "MEDIUM": "🟡",
                            "HIGH": "🔴",
                            "CRITICAL": "🔴"
                        }
                        st.metric(
                            "Risk Level",
                            f"{risk_color.get(data['risk_level'], '❓')} {data['risk_level']}"
                        )
                    with col2:
                        st.metric("Risk Score", f"{data['risk_score']}/100")
                    with col3:
                        st.metric("Action", data['recommended_action'])
                    
                    st.divider()
                    st.write(f"**Explanation:** {data['explanation']}")
                    
                    if data['flags']:
                        st.warning(f"**Flags:** {', '.join(data['flags'])}")
                else:
                    st.error(f"❌ Error: {response.json().get('detail', 'Unknown error')}")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    
    # ---- FRAUD DETECTION TAB ----
    with tab_fraud:
        st.subheader("🛡️ Risk Pre-Check")
        st.write("Analyze risk BEFORE executing transaction")
        
        col1, col2 = st.columns(2)
        with col1:
            amount = st.number_input("Amount (₹)", min_value=1, step=1000, key="risk_amount")
            txn_type = st.selectbox("Type", ["PAYMENT", "TRANSFER", "WITHDRAWAL"], key="risk_type")
        
        with col2:
            category = st.selectbox(
                "Category",
                ["Shopping", "Groceries", "Fuel", "Gambling", "Adult", "Other"],
                key="risk_category"
            )
            location = st.text_input("Location", value="Mumbai", key="risk_location")
        
        if st.button("🔍 Analyze Risk"):
            try:
                response = requests.post(
                    f"{API_URL}/risk/analyze?" +
                    f"amount={amount}&transaction_type={txn_type}&" +
                    f"merchant_category={category}&location={location}",
                    headers=get_headers()
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Risk gauge
                    risk_color = {
                        "LOW": "🟢",
                        "MEDIUM": "🟡",
                        "HIGH": "🔴",
                        "CRITICAL": "🔴"
                    }
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Risk Score", f"{data['risk_score']}/100")
                    with col2:
                        st.metric("Level", f"{risk_color.get(data['risk_level'])} {data['risk_level']}")
                    with col3:
                        st.metric("Confidence", f"{int(data['confidence']*100)}%")
                    with col4:
                        st.metric("Action", data['recommended_action'])
                    
                    st.divider()
                    
                    # Explanation
                    st.write("**Analysis:**")
                    st.info(data['explanation'])
                    
                    # Flags
                    if data['flags']:
                        st.warning(f"**Risk Flags:** {', '.join(data['flags'])}")
                else:
                    st.error("Error analyzing risk")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    
    # ---- INSIGHTS TAB ----
    with tab_insights:
        st.subheader("📊 Financial Insights")
        
        try:
            response = requests.get(
                f"{API_URL}/insights/dashboard",
                headers=get_headers()
            )
            
            if response.status_code == 200:
                data = response.json()
                insights = data["insights"]
                
                # Summary cards
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Balance", f"₹ {data['balance']:,.0f}")
                with col2:
                    st.metric("Total Transactions", insights['total_transactions'])
                with col3:
                    st.metric("Total Volume", f"₹ {insights['total_volume']:,.0f}")
                with col4:
                    st.metric("Average Amount", f"₹ {insights['average_transaction_amount']:,.0f}")
                
                st.divider()
                
                # Risk metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("High-Risk Txns", insights['high_risk_transactions'])
                with col2:
                    st.metric("Blocked Txns", insights['blocked_transactions'])
                with col3:
                    st.metric("Risk Ratio", f"{insights['risk_ratio']:.1f}%")
                
                st.divider()
                
                # Category info
                if insights['primary_category']:
                    st.info(f"**Primary Category:** {insights['primary_category']}")
        except Exception as e:
            st.error(f"Error: {str(e)}")
        