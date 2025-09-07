import traci
import sumolib

# Path to SUMO config
sumo_config = "run.sumocfg"

# Use SUMO GUI (so you can see simulation)
sumoBinary = sumolib.checkBinary("sumo-gui")

# Start SUMO with TraCI
traci.start([sumoBinary, "-c", sumo_config, "start"])

print("SUMO simulation started!")

# Run simulation for 50 steps
for step in range(50):
    print(f"Step: {step}")
    traci.simulationStep()

# Close SUMO
traci.close()
print("Simulation finished.")