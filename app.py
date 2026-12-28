import streamlit as st
import pandas as pd

st.set_page_config(page_title="SmartSave UPI App", page_icon="💳", layout="centered")

if 'bank_balance' not in st.session_state:
    st.session_state.bank_balance = 8000.0
if 'wallet_balance' not in st.session_state:
    st.session_state.wallet_balance = 450.0
if 'withdraw_count' not in st.session_state:
    st.session_state.withdraw_count = 0
if 'fake_reason_count' not in st.session_state:
    st.session_state.fake_reason_count = 0
if 'last_withdraw_reason' not in st.session_state:
    st.session_state.last_withdraw_reason = None
if 'history' not in st.session_state:
    st.session_state.history = []

st.title("💳 SmartSave UPI (GPay Prototype)")
st.caption("Context-Aware Lifestyle Round-Up & Month-End Financial Coach")

col1, col2 = st.columns(2)
with col1:
    st.metric(label="🏦 Main Bank Balance", value=f"₹{st.session_state.bank_balance:,.2f}")
with col2:
    st.metric(label="💰 GPay SmartSave Wallet", value=f"₹{st.session_state.wallet_balance:,.2f}")

if st.session_state.bank_balance > 5000:
    st.success("🟢 **Green Zone (Safe Balance):** Lifestyle செலவுகளுக்கு அடுத்த ₹50-க்கு Round-Up சேமிப்பு இயங்குகிறது.")
elif 1500 <= st.session_state.bank_balance <= 5000:
    st.warning("🟡 **Yellow Zone (Moderate Balance):** சேமிப்பு வேகம் குறைக்கப்பட்டு அடுத்த ₹10-க்கு மட்டும் Round-Up ஆகும்.")
else:
    st.error("🔴 **Red Zone (Month-End Stress Alert):** பேலன்ஸ் ₹1,500-க்கு கீழ் உள்ளதால் சேமிப்பு தானாக நிறுத்தப்பட்டுள்ளது (Auto-Pause)!")

st.divider()

tab1, tab2, tab3 = st.tabs(["💸 Make UPI Payment", "🏧 Withdraw Savings", "📈 6-Month Maturity & Interest"])

with tab1:
    st.subheader("புதிய UPI பேமெண்ட் செய்யவும்")
    merchant_type = st.selectbox("கடையின் வகை (Merchant Category - MCC):", [
        "🏥 Hospital / Pharmacy (MCC 5912 - Essential)",
        "🛒 Groceries / Electricity Bill (MCC 5411 - Essential)",
        "🛍️ Clothing / Shopping Mall (MCC 5651 - Lifestyle)",
        "🍔 Restaurant / Swiggy / Zomato (MCC 5812 - Lifestyle)",
        "🎬 Movies / Entertainment (MCC 7832 - Lifestyle)"
    ])
    spend_amount = st.number_input("செலவுத் தொகை (₹):", min_value=10.0, max_value=20000.0, value=235.0, step=10.0)
    
    if st.button("Pay via UPI", type="primary"):
        is_essential = "Essential" in merchant_type
        category = "Essential" if is_essential else "Lifestyle"
        
        if st.session_state.last_withdraw_reason == "Medical" and not is_essential:
            st.session_state.fake_reason_count += 1
            st.error("🚨 **MCC Intent Mismatch Detected!** நீங்கள் 'Medical' எனக் காரணம் சொல்லிப் பணம் எடுத்துவிட்டு, இப்போது Lifestyle/Shopping செலவு செய்துள்ளீர்கள்!")
            st.session_state.last_withdraw_reason = None
        elif st.session_state.last_withdraw_reason == "Medical" and is_essential:
            st.success("✅ **Verified Medical Need:** உண்மையான மருத்துவச் செலவு உறுதி செய்யப்பட்டது.")
            st.session_state.last_withdraw_reason = None

        if st.session_state.bank_balance >= spend_amount:
            st.session_state.bank_balance -= spend_amount
            roundup = 0.0
            
            if not is_essential:
                if st.session_state.bank_balance > 5000:
                    roundup = (50 - (spend_amount % 50)) if (spend_amount % 50) != 0 else 0
                elif 1500 <= st.session_state.bank_balance <= 5000:
                    roundup = (10 - (spend_amount % 10)) if (spend_amount % 10) != 0 else 0
            
            if roundup > 0 and st.session_state.bank_balance >= roundup:
                st.session_state.bank_balance -= roundup
                st.session_state.wallet_balance += roundup
                st.toast(f"Paid ₹{spend_amount} | 🎉 ₹{roundup:.2f} Saved to SmartSave Wallet!")
            elif is_essential:
                st.info(f"Paid ₹{spend_amount} | 🛡️ Essential Spend: ₹0 Round-Up (பணம் பாதுகாக்கப்பட்டது)")
            else:
                st.warning(f"Paid ₹{spend_amount} | ⏸️ Auto-Paused (Red Zone / Exact Amount)")
                
            st.session_state.history.insert(0, {"Category": category, "Merchant": merchant_type.split(" (")[0], "Paid (₹)": spend_amount, "Saved (₹)": roundup})
            st.rerun()
        else:
            st.error("❌ வங்கிக் கணக்கில் போதுமான பேலன்ஸ் இல்லை!")

with tab2:
    st.subheader("SmartSave Wallet-லிருந்து பணம் எடுக்கவும்")
    if st.session_state.wallet_balance > 0:
        w_amt = st.number_input("எடுக்க வேண்டிய தொகை (₹):", min_value=10.0, max_value=float(st.session_state.wallet_balance), value=min(100.0, float(st.session_state.wallet_balance)))
        reason = st.radio("எந்தக் காரணத்திற்காக இந்தப் பணத்தை எடுக்கிறீர்கள்? (Intent Tag):", [
            "Medical", "Groceries", "Bills / Rent", "Shopping / Entertainment"
        ])
        
        if st.button("Withdraw to Bank Account"):
            st.session_state.wallet_balance -= w_amt
            st.session_state.bank_balance += w_amt
            st.session_state.withdraw_count += 1
            st.session_state.last_withdraw_reason = reason
            st.success(f"✅ ₹{w_amt:.2f} உங்கள் வங்கிக் கணக்கிற்கு மாற்றப்பட்டது! (காரணம்: {reason})")
            st.rerun()
    else:
        st.info("உங்கள் SmartSave Wallet-ல் தற்போது இருப்பு இல்லை.")

with tab3:
    st.subheader("6-மாத முதிர்வு & வட்டி கணக்கீடு (Maturity Payout)")
    principal = st.session_state.wallet_balance
    w_count = st.session_state.withdraw_count
    f_count = st.session_state.fake_reason_count
    
    if w_count == 0 and principal > 0:
        tier = "🌟 Super Saver (7.0% p.a. + ₹100 Bonus)"
        rate = 0.070
        bonus = 100.0 if principal >= 500 else 0.0
    elif w_count <= 2 and f_count == 0 and principal > 0:
        tier = "✅ Smart Saver (5.5% p.a.)"
        rate = 0.055
        bonus = 0.0
    else:
        tier = "⚠️ Basic Saver (3.0% p.a. - Frequent/Mismatch Withdrawal)"
        rate = 0.030
        bonus = 0.0
        
    interest_6m = round(principal * rate * 0.5, 2)
    final_payout = round(principal + interest_6m + bonus, 2)
    
    st.write(f"**உங்கள் சேமிப்பு நிலை:** {tier}")
    st.write(f"**அசல் சேமிப்பு (Principal):** ₹{principal:,.2f}")
    st.write(f"**6-மாத வட்டி (Interest):** ₹{interest_6m:,.2f}")
    st.write(f"**Loyalty Bonus:** ₹{bonus:,.2f}")
    st.success(f"### 🎁 6 மாத முடிவில் கிடைக்கும் மொத்தத் தொகை: ₹{final_payout:,.2f}")

if st.session_state.history:
    st.divider()
    st.subheader("📜 சமீபத்திய பரிவர்த்தனைகள் (Live Logs)")
    st.dataframe(pd.DataFrame(st.session_state.history), use_container_width=True)
    
