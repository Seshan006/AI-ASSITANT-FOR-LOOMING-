import streamlit as st
import pandas as pd
import plotly.express as px
import datetime

# --- SET UP PAGE & THEME ---
st.set_page_config(page_title="Loom Intelligence AI", layout="wide", initial_sidebar_state="collapsed")

# --- ADVANCED UI/UX STYLING (CSS) ---
st.markdown("""
    <style>
    .main { background-color: #0E1117; color: #FFFFFF; }
    .stMetric { background: rgba(255, 255, 255, 0.05); border-radius: 15px; padding: 20px; border: 1px solid rgba(255, 255, 255, 0.1); }
    div[data-testid="stForm"] { background: rgba(255, 255, 255, 0.03); border-radius: 20px; border: 1px solid #4B39EF; }
    .stTextInput>div>div>input { background-color: #1A1C24; color: white; border-radius: 10px; border: 1px solid #4B39EF; }
    h1, h2, h3 { color: #4B39EF; font-family: 'Inter', sans-serif; }
    </style>
    """, unsafe_allow_html=True)

# --- STEP 1: LOAD / CREATE DATA ---
# This simulates your 108 looms. Replace with pd.read_excel('data.xlsx') later.
@st.cache_data
def get_loom_data():
    data = []
    for i in range(1, 109):
        shed = "Shed 1" if i <= 60 else "Shed 2"
        data.append({
            "Date": datetime.date.today(),
            "Loom_No": i,
            "Shed": shed,
            "Weaver": f"Weaver {((i-1)//10)+1}",
            "Sort": "Cotton-Standard" if i % 2 == 0 else "Silk-Premium",
            "Count": 40 if i <= 54 else 80,
            "TC": 120 if i % 3 == 0 else 180,
            "Actual_Picks": 880 if i % 5 != 0 else 600,
            "Target_Picks": 1000,
            "Efficiency": 0 # Calculated below
        })
    df = pd.DataFrame(data)
    df['Efficiency'] = (df['Actual_Picks'] / df['Target_Picks']) * 100
    return df

df = get_loom_data()

# --- STEP 2: UI HEADER ---
st.title("🧶 AI Weaving Assistant")
st.markdown("### Advanced Production Monitoring & Analytics")

# --- STEP 3: EMPLOYEE DATA ENTRY (The Sidebar) ---
with st.sidebar:
    st.header("📥 Data Entry")
    with st.form("entry"):
        l_num = st.number_input("Loom No", 1, 108)
        act_p = st.number_input("Actual Picks", 0)
        tar_p = st.number_input("Target Picks", 1000)
        date_val = st.date_input("Date", datetime.date.today())
        if st.form_submit_button("Update Records"):
            st.success(f"Loom {l_num} updated successfully!")

# --- STEP 4: THE AI CHATBOT (THE BRAIN) ---
st.divider()
st.subheader("🤖 Ask the AI Assistant")
user_input = st.text_input("Type your query (e.g. 'Show 40s count eff' or 'Shed 2 weaver performance')")

if user_input:
    q = user_input.lower()
    
    # 1. Loom Wise & Shed Wise
    if "shed 1" in q:
        res = df[df['Shed'] == "Shed 1"]
        st.write("#### Shed 1 (Looms 1-60) Analysis")
        st.metric("Shed 1 Avg Efficiency", f"{res['Efficiency'].mean():.1f}%")
        st.plotly_chart(px.bar(res, x="Loom_No", y="Efficiency", color="Efficiency", title="Loom-wise Eff (Shed 1)"))
    
    elif "shed 2" in q:
        res = df[df['Shed'] == "Shed 2"]
        st.write("#### Shed 2 (Looms 61-108) Analysis")
        st.metric("Shed 2 Avg Efficiency", f"{res['Efficiency'].mean():.1f}%")
        st.plotly_chart(px.bar(res, x="Loom_No", y="Efficiency", color="Efficiency", title="Loom-wise Eff (Shed 2)"))

    # 2. Weaver Wise
    elif "weaver" in q:
        w_eff = df.groupby("Weaver")["Efficiency"].mean().reset_index()
        st.write("#### Weaver Efficiency Ranking")
        st.table(w_eff.sort_values(by="Efficiency", ascending=False))

    # 3. Count Wise (40s / 80s)
    elif "40s" in q or "80s" in q:
        target_count = 40 if "40s" in q else 80
        res = df[df['Count'] == target_count]
        st.info(f"Analysis for {target_count}s Count")
        st.dataframe(res[['Loom_No', 'Weaver', 'Efficiency']])

    # 4. Range Efficiency
    elif "range" in q or "low" in q:
        low_eff = df[df['Efficiency'] < 75]
        st.warning(f"Alert: {len(low_eff)} looms are running below 75% efficiency!")
        st.table(low_eff[['Loom_No', 'Shed', 'Efficiency']])

    # 5. TC Wise
    elif "tc" in q:
        tc_eff = df.groupby("TC")["Efficiency"].mean().reset_index()
        st.write("#### TC Wise Efficiency Breakdown")
        st.plotly_chart(px.pie(tc_eff, names='TC', values='Efficiency', hole=0.4))

    else:
        st.error("Try asking: 'Shed 1 eff', '40s count wise', or 'Weaver performance'")

# --- STEP 5: VISUAL DASHBOARD (Static UX) ---
st.divider()
st.subheader("📊 Live Overview")
c1, c2, c3 = st.columns(3)
c1.metric("Overall Eff", f"{df['Efficiency'].mean():.1f}%", "2.1%")
c2.metric("Shed 1 Eff", f"{df[df['Shed']=='Shed 1']['Efficiency'].mean():.1f}%")
c3.metric("Shed 2 Eff", f"{df[df['Shed']=='Shed 2']['Efficiency'].mean():.1f}%")

st.plotly_chart(px.line(df, x="Loom_No", y="Efficiency", markers=True, title="All 108 Looms Efficiency Trend"), use_container_width=True)