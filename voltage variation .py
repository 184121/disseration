import pandapower as pp
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# -------------------------
# 1. Create the weak grid model
# -------------------------
net = pp.create_empty_network()

bus0 = pp.create_bus(net, vn_kv=0.4, name="Grid Connection")
bus1 = pp.create_bus(net, vn_kv=0.4, name="Edge Bus")

pp.create_line_from_parameters(net, from_bus=bus0, to_bus=bus1,
                               length_km=1.0, r_ohm_per_km=0.642,
                               x_ohm_per_km=0.083, c_nf_per_km=210,
                               max_i_ka=0.143, name="Feeder")

pp.create_ext_grid(net, bus=bus0, vm_pu=1.0)

# -------------------------
# 2. Read load and PV generation data (in Watts)
# -------------------------
df = pd.read_csv("pv_sim_30pct_25m2_20kwh_in_w2.csv")  # ← Replace with your actual file path
load_profile = df["load_W"].values
pv_profile = df["pv_generation_W"].values
hours = len(load_profile)

# -------------------------
# 3. Add load, PV generator, and battery storage
# -------------------------
pp.create_load(net, bus=bus1, p_mw=0.0, q_mvar=0.0005, name="Cabin Load")
pp.create_sgen(net, bus=bus1, p_mw=0.0, q_mvar=0, name="PV Array")
pp.create_storage(net, bus=bus1, p_mw=0, max_e_mwh=0.150, soc_percent=50, name="BESS")

# -------------------------
# 4. Simulation loop
# -------------------------
soc = 0.5 * 150   # Initial SOC = 75 kWh
soc_curve, voltage_curve, bess_power_curve = [], [], []

for t in range(hours):
    # Set current load and PV generation (W → MW)
    net.load.loc[0, "p_mw"] = load_profile[t] / 1e6
    net.sgen.loc[0, "p_mw"] = pv_profile[t] / 1e6
    
    # Run power flow calculation
    pp.runpp(net)
    v_edge = net.res_bus.vm_pu[bus1]
    
    # Battery control logic
    bess_p = 0
    if v_edge < 0.98 and soc > 0:       # Undervoltage → Discharge
        bess_p = min(50, soc) / 1000    # Convert kW → MW
        soc -= bess_p * 1000 * 1        # Convert back to kWh
    elif v_edge > 1.02 and soc < 150:   # Overvoltage → Charge
        bess_p = -min(50, 150 - soc) / 1000
        soc -= bess_p * 1000 * 1        # bess_p is negative → SOC increases
    else:
        bess_p = 0

    # Update BESS output power
    net.storage.loc[0, "p_mw"] = bess_p
    
    # Store results
    soc_curve.append(soc)
    voltage_curve.append(v_edge)
    bess_power_curve.append(bess_p * 1000)  # Convert to kW

# -------------------------
# 5. Save results to DataFrame for post-analysis
# -------------------------
results = pd.DataFrame({
    "load": load_profile / 1000,    # W → kW
    "pv": pv_profile / 1000,        # W → kW
    "bess_p": bess_power_curve,     # BESS power: positive = discharge, negative = charge
    "soc": soc_curve,               # State of charge in kWh
    "voltage": voltage_curve        # Bus voltage in p.u.
})

results.to_csv("simulation_results.csv", index=False)
print("✅ Simulation results saved to simulation_results.csv")

# -------------------------
# 6. Plotting example: Edge bus voltage stability
# -------------------------
plt.figure(figsize=(12,4))
plt.plot(results["voltage"], label="Edge Bus Voltage")
plt.axhline(0.98, color='r', linestyle='--', label="Lower Limit")
plt.axhline(1.02, color='r', linestyle='--', label="Upper Limit")
plt.title("Edge Bus Voltage Stability with BESS")
plt.ylabel("Voltage (p.u.)")
plt.xlabel("Time (hours)")
plt.legend()
plt.show()
