import pandas as pd
import numpy as np

# -------------------------
# 1. Read simulation results
# -------------------------
df = pd.read_csv("simulation_results.csv")

# -------------------------
# 2. Voltage Compliance Ratio (VCR)
# -------------------------
N_total = len(df)
N_valid = ((df["voltage"] >= 0.9) & (df["voltage"] <= 1.1)).sum()
VCR = N_valid / N_total * 100

# -------------------------
# 3. Self-sufficiency Ratio (SSR)
# -------------------------
E_load_total = df["load"].sum()             # Total load demand (kWh)
E_bess_discharge = df.loc[df["bess_p"] > 0, "bess_p"].sum()  # Battery discharge (kWh)
E_pv_consumed = np.minimum(df["pv"], df["load"]).sum()       # PV consumed locally (kWh)
SSR = (E_pv_consumed + E_bess_discharge) / E_load_total * 100

# -------------------------
# 4. Self-consumption Ratio (SCR)
# -------------------------
E_pv_total = df["pv"].sum()                 # Total PV generation (kWh)
SCR = E_pv_consumed / E_pv_total * 100

# -------------------------
# 5. Print results
# -------------------------
print("Performance Indicators:")
print(f"Voltage Compliance Ratio (VCR): {VCR:.2f}%")
print(f"Self-sufficiency Ratio (SSR): {SSR:.2f}%")
print(f"Self-consumption Ratio (SCR): {SCR:.2f}%")
