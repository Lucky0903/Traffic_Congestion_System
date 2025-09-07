# sumo/runner.py
import os, sys, time
from pathlib import Path

# ---- add SUMO tools to Python path ----
if "SUMO_HOME" in os.environ:
    tools = Path(os.environ["SUMO_HOME"]) / "tools"
    sys.path.append(str(tools))
else:
    raise EnvironmentError(
        "SUMO_HOME is not set. Set it to your SUMO install path, e.g. "
        r'setx SUMO_HOME "C:\Program Files (x86)\Eclipse\Sumo" and reopen the terminal.'
    )

import traci
import sumolib

# Paths
HERE = Path(__file__).resolve()
ROOT = HERE.parents[1]                    # .../TrafficControl
CFG = ROOT / "run.sumocfg"                # change to ROOT/"sumo"/"run.sumocfg" if your cfg is inside /sumo

def run_sumo(steps=50):
    """Start SUMO-GUI, step 'steps' times, and return a simple list of counts."""
    if not CFG.exists():
        raise FileNotFoundError(f"Could not find SUMO config: {CFG}")

    sumoBinary = sumolib.checkBinary("sumo-gui")
    # --start lets it run without pressing Play; --quit-on-end closes when finished
    traci.start([sumoBinary, "-c", str(CFG), "--start", "--quit-on-end"])

    data = []
    try:
        for step in range(steps):
            traci.simulationStep()                 # advance one tick
            n = traci.vehicle.getIDCount()         # how many vehicles are in the network now
            data.append({"step": step, "vehicles": n})
            time.sleep(0.05)                       # tiny pause so GUI can draw
    finally:
        traci.close(False)

    return data

if __name__ == "_main_":
    # quick test: python sumo/runner.py
    print(run_sumo(steps=20))