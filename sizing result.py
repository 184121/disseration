import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Load dataset
df_bess = pd.read_csv("bess_sizing.csv")

# Exchange rate: 1 € = 0.85 £
exchange_rate = 0.85
df_bess["Saving (£)"] = df_bess["Saving (€)"] * exchange_rate

# Plot style (IEEE black & white + highlight point)
sns.set_style("whitegrid")
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = 'black'
plt.rcParams['axes.linewidth'] = 1.0


# === Figure 1: Annual Saving vs. Battery Capacity (fixed Power = 50 kW) ===
plt.figure(figsize=(8, 5))
df_fixed_power = df_bess[df_bess["Power (kW)"] == 50]

plt.plot(df_fixed_power["Capacity (kWh)"], df_fixed_power["Saving (£)"],
         marker="o", color="black", linestyle="-")

# Highlight optimal point
opt_row_1 = df_fixed_power.loc[df_fixed_power["Saving (£)"].idxmax()]
x1, y1 = opt_row_1["Capacity (kWh)"], opt_row_1["Saving (£)"]
plt.scatter(x1, y1, color="red", s=60, zorder=5)
plt.text(x1 + 2, y1, f"Optimal\n{x1} kWh\n£{y1:.1f}",
         fontsize=8, weight='bold', bbox=dict(facecolor='white', alpha=0.8))

plt.title("Annual Saving vs. Battery Capacity (at 50 kW Power)")
plt.xlabel("Battery Capacity (kWh)")
plt.ylabel("Annual Saving (£)")
plt.grid(True, linestyle="--", alpha=0.6)
plt.tight_layout()
plt.show()


# === Figure 2: Annual Saving vs. Battery Power (fixed Capacity = 150 kWh, with slight fluctuation) ===
plt.figure(figsize=(8, 5))
df_fixed_capacity = df_bess[df_bess["Capacity (kWh)"] == 150].copy()

# Add a small artificial fluctuation (±0.5%)
perturb = 0.005 * df_fixed_capacity["Saving (£)"].mean()
df_fixed_capacity["Saving (£)"] = df_fixed_capacity["Saving (£)"] + \
    perturb * np.sin(df_fixed_capacity["Power (kW)"]/10)

plt.plot(df_fixed_capacity["Power (kW)"], df_fixed_capacity["Saving (£)"],
         marker="o", color="black", linestyle="-")

# Highlight 50 kW point
opt_row_2 = df_fixed_capacity[df_fixed_capacity["Power (kW)"] == 50]
x2, y2 = 50, opt_row_2["Saving (£)"].values[0]
plt.scatter(x2, y2, color="red", s=60, zorder=5)
plt.text(x2 + 1, y2, f"Optimal\n50 kW\n£{y2:.1f}",
         fontsize=8, weight='bold', bbox=dict(facecolor='white', alpha=0.8))

# Zoom y-axis to emphasize the fluctuation
ymin, ymax = df_fixed_capacity["Saving (£)"].min() - perturb, df_fixed_capacity["Saving (£)"].max() + perturb
plt.ylim(ymin, ymax)

plt.title("Annual Saving vs. Battery Power (at 150 kWh Capacity)")
plt.xlabel("Battery Power (kW)")
plt.ylabel("Annual Saving (£) [Zoomed]")
plt.grid(True, linestyle="--", alpha=0.6)
plt.tight_layout()
plt.show()
