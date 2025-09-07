# dashboard/dashboard.py
import streamlit as st
import pandas as pd
import traci
import sumolib
from pathlib import Path
import sys
from pathlib import Path

# Ensure cv/ is in Python path
sys.path.append(str(Path(__file__).resolve().parent.parent / "cv"))

import detector

# --- Streamlit page setup ---
st.set_page_config(page_title="Smart Traffic Dashboard", layout="wide")

st.title("🚦 Smart Traffic Dashboard")

# --- Paths ---
ROOT = Path(__file__).resolve().parent.parent
SUMO_DIR = ROOT / "sumo"
CFG_FILE = str(SUMO_DIR / "run.sumocfg")

# --- SUMO runner function ---
def run_sumo(steps=50):
    """Run SUMO simulation and return vehicle counts per step."""
    sim_data = []
    sumoBinary = sumolib.checkBinary("sumo-gui")  # GUI version
    traci.start([sumoBinary, "-c", CFG_FILE, "--start", "--quit-on-end"])

    for step in range(steps):
        traci.simulationStep()
        veh_count = traci.simulation.getMinExpectedNumber()
        sim_data.append({"step": step, "vehicles": veh_count})
    traci.close()
    return sim_data


# --- Sidebar Navigation ---
st.sidebar.title("Navigation")
mode = st.sidebar.radio("Choose Mode:", ["YOLO Detection", "SUMO Simulation"])

# ==========================================================
# 🔹 YOLO Detection Section
# ==========================================================
if mode == "YOLO Detection":
    st.header("🟢 YOLO Vehicle Detection")

    option = st.radio("Choose Input Source", ["Webcam", "Upload Image"])

    if option == "Webcam":
        col1, col2 = st.columns(2)

        with col1:
            if st.button("Start Webcam Detection"):
                detector.start_webcam_detection()

        with col2:
            if st.button("Stop Webcam Detection"):
                detector.stop_webcam_detection()

    elif option == "Upload Image":
        uploaded_file = st.file_uploader("Upload an Image", type=["jpg", "jpeg", "png"])
        if uploaded_file is not None:
            detector.detect_on_image(uploaded_file)


# ==========================================================
# 🔹 SUMO Simulation Section
# ==========================================================
elif mode == "SUMO Simulation":
    st.header("🟢 SUMO Traffic Simulation")

    if st.button("▶ Run SUMO Simulation"):
        st.info("Running SUMO... Please wait.")
        sim_data = run_sumo(steps=50)
        df = pd.DataFrame(sim_data)

        st.subheader("📊 Vehicles per Step")
        st.line_chart(df.set_index("step"))
        st.dataframe(df)