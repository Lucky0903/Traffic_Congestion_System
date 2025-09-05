import streamlit as st
import pandas as pd
import time
import random

# ----------------------------------------
# 1. Title and description
# ----------------------------------------
st.set_page_config(page_title="Smart Traffic Management", layout="wide")

st.title("🚦 Smart Traffic Management Dashboard")
st.write("AI-powered system to optimize signal timings and reduce urban congestion.")

# ----------------------------------------
# 2. Sidebar controls
# ----------------------------------------
st.sidebar.header("⚙ Controls")
start_sim = st.sidebar.button("▶ Start Simulation")
stop_sim = st.sidebar.button("⏹ Stop Simulation")
signal_choice = st.sidebar.selectbox("Select Signal to Monitor", ["Signal A", "Signal B", "Signal C", "Signal D"])

# ----------------------------------------
# 3. Simulation data (placeholder)
# ----------------------------------------
# In real project: This will come from SUMO + YOLO + RL model
def generate_fake_data():
    return {
        "Signal A": random.randint(5, 50),
        "Signal B": random.randint(10, 70),
        "Signal C": random.randint(0, 30),
        "Signal D": random.randint(20, 80)
    }

# ----------------------------------------
# 4. Live traffic update
# ----------------------------------------
if start_sim and not stop_sim:
    st.subheader("📊 Live Traffic Data")
    placeholder = st.empty()

    for i in range(20):  # run simulation for 20 updates
        data = generate_fake_data()
        df = pd.DataFrame(list(data.items()), columns=["Signal", "Vehicle Count"])

        with placeholder.container():
            st.bar_chart(df.set_index("Signal"))
            st.metric(label="Current Focus", value=signal_choice, delta=f"Cars: {data[signal_choice]}")

        time.sleep(1)

# ----------------------------------------
# 5. Results section
# ----------------------------------------
st.subheader("📉 Expected Outcome")
st.write("""
- Reduce average commute time by *10%*
- Optimize green light timing dynamically
- Dashboard for monitoring congestion
""")