import traci
import sumolib

def run():
    step = 0
    while step < 100:  # run for 100 steps (seconds)
        traci.simulationStep()
        print("Step:", step, "Cars on road e1:", traci.edge.getLastStepVehicleNumber("e1"))
        step += 1
    traci.close()

if _name_ == "_main_":
    sumoBinary = sumolib.checkBinary('sumo-gui')  # use "sumo" (no GUI) or "sumo-gui" (with GUI)
    traci.start([sumoBinary, "-c", "config.sumocfg"])
    run()