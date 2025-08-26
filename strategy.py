import pandas as pd
import matplotlib.pyplot as plt

load_df = pd.read_csv("total_load_8760h_scaled_30pct.csv")  
pv_df = pd.read_csv("pv_generation_only.csv")                
price_df = pd.read_csv("price_hourly.csv")                  

load_df["load_kWh"] = load_df["total_power_w"] / 1000
pv_df["pv_kWh"] = pv_df["pv_generation_W"] / 1000
price_df["import_price_gbp"] = price_df["import_price_p"] / 100
price_df["export_price_gbp"] = price_df["export_price_p"] / 100

bess_capacity = 20
soc = 0.5 * bess_capacity
soc_min, soc_max = 0.1 * bess_capacity, 0.9 * bess_capacity
soc_trace = []
import_list, export_list = [], []
bess_state = []

for i in range(len(load_df)):
    demand = load_df["load_kWh"].iloc[i]
    pv_gen = pv_df["pv_kWh"].iloc[i]
    price_buy = price_df["import_price_gbp"].iloc[i]
    price_sell = price_df["export_price_gbp"].iloc[i]
    net_demand = demand - pv_gen

    if net_demand > 0:
        if soc > soc_min and price_buy > price_sell:
            discharge = min(net_demand, soc - soc_min)
            soc -= discharge
            import_list.append(net_demand - discharge)
            export_list.append(0)
            bess_state.append(-1)
        else:
            import_list.append(net_demand)
            export_list.append(0)
            bess_state.append(0)
    else:
        surplus = -net_demand
        if soc < soc_max:
            charge = min(surplus, soc_max - soc)
            soc += charge
            export_list.append(surplus - charge)
            import_list.append(0)
            bess_state.append(1)
        else:
            export_list.append(surplus)
            import_list.append(0)
            bess_state.append(0)

    soc_trace.append(soc)

results = pd.DataFrame({
    "grid_import_kWh": import_list,
    "grid_export_kWh": export_list,
    "bess_state": bess_state,
    "soc": soc_trace
})

cost_with_bess = (results["grid_import_kWh"] * price_df["import_price_gbp"] -
                  results["grid_export_kWh"] * price_df["export_price_gbp"]).sum()
cost_without_bess = (load_df["load_kWh"] * price_df["import_price_gbp"] -
                     pv_df["pv_kWh"] * price_df["export_price_gbp"]).sum()


summer_day = results.iloc[200*24:201*24]
winter_day = results.iloc[20*24:21*24]

fig1, ax1 = plt.subplots(figsize=(10, 4))
ax1.step(range(24), summer_day["bess_state"], where="mid", color="orange", label="Summer Day")
ax1.step(range(24), winter_day["bess_state"], where="mid", color="blue", label="Winter Day")
ax1.set_title("Typical Summer and Winter Day BESS Charge/Discharge State")
ax1.set_yticks([-1, 0, 1])
ax1.set_yticklabels(["Discharge", "Idle", "Charge"])
ax1.set_xlabel("Hour of Day")
ax1.legend()
plt.tight_layout()
plt.savefig("fig_bess_state_summer_winter.png", dpi=300)

import numpy as np
x_vals = np.arange(len(results))
y_import = results["grid_import_kWh"].values
y_export = results["grid_export_kWh"].values

fig2, ax2 = plt.subplots(figsize=(10, 4))
ax2.fill_between(x_vals, y_import, alpha=0.5, label="Grid Import")
ax2.fill_between(x_vals, y_export, alpha=0.5, label="Grid Export")
ax2.set_title("Grid Import and Export Over One Year")
ax2.set_ylabel("Energy (kWh)")
ax2.set_xlabel("Hour of the Year")
ax2.legend()
plt.tight_layout()
plt.savefig("fig_grid_import_export.png", dpi=300)

fig3, ax3 = plt.subplots(figsize=(6, 4))
ax3.bar(["With Battery", "Without Battery"], [cost_with_bess, cost_without_bess], color=["green", "red"])
ax3.set_ylabel("Total Cost (£)")
ax3.set_title("Annual Cost Comparison: With vs Without Battery")
plt.tight_layout()
plt.savefig("fig_cost_comparison.png", dpi=300)
