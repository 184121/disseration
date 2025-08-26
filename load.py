import pandas as pd
import matplotlib.pyplot as plt

# Load dataset
df = pd.read_csv("total_load_8760h_scaled_30pct.csv")  # replace with your file path

# Add helper columns
df["day"] = (df["hour"] - 1) // 24 + 1
df["hour_of_day"] = (df["hour"] - 1) % 24
df["month"] = ((df["day"] - 1) // 30.42 + 1).astype(int)  # approximate months

# ===============================
# 1. Annual daily average load trend
# ===============================
daily_avg = df.groupby("day")["total_power_w"].mean()
plt.figure(figsize=(10, 5))
plt.plot(daily_avg.index, daily_avg.values, color="orange")
plt.xlabel("Day (1–365)")
plt.ylabel("Average Daily Load (W)")
plt.title("Annual Daily Average Load Trend")
plt.grid(True)
plt.tight_layout()
plt.savefig("annual_daily_avg_load.png", dpi=300)
plt.close()

# ===============================
# 2. Annual energy consumption share (pie chart)
# ===============================
modules = ["heating", "cooking", "lighting", "bath", "plug"]
annual_energy = df[modules].sum() / 1000  # convert Wh → kWh
plt.figure(figsize=(6, 6))
plt.pie(annual_energy, labels=modules, autopct="%.1f%%", startangle=90)
plt.title("Annual Energy Consumption Share by Module (kWh)")
plt.tight_layout()
plt.savefig("annual_energy_share.png", dpi=300)
plt.close()

# ===============================
# 3. Typical day load profiles: Summer vs Winter
# ===============================
summer_day = df[df["day"] == 196]  # July 15
winter_day = df[df["day"] == 15]   # January 15

plt.figure(figsize=(8, 5))
plt.plot(summer_day["hour_of_day"], summer_day["total_power_w"], 
         marker="o", label="Summer Typical Day (July 15)")
plt.plot(winter_day["hour_of_day"], winter_day["total_power_w"], 
         marker="s", label="Winter Typical Day (Jan 15)")
plt.xlabel("Hour of Day")
plt.ylabel("Total Power (W)")
plt.title("Typical Day Load Profiles - Summer vs Winter")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("typical_day_load_summer_winter.png", dpi=300)
plt.close()

# ===============================
# 4. Seasonal energy share: Summer vs Winter
# ===============================
summer = df[(df["month"] >= 6) & (df["month"] <= 8)][modules].sum() / 1000
winter = df[(df["month"] == 12) | (df["month"] <= 2)][modules].sum() / 1000

fig, axs = plt.subplots(1, 2, figsize=(12, 5))
axs[0].pie(summer, labels=modules, autopct="%.1f%%", startangle=90)
axs[0].set_title("Summer Energy Share (Jun–Aug)")
axs[1].pie(winter, labels=modules, autopct="%.1f%%", startangle=90)
axs[1].set_title("Winter Energy Share (Dec–Feb)")
plt.tight_layout()
plt.savefig("seasonal_energy_share.png", dpi=300)
plt.close()

# ===============================
# 5. Annual total energy consumption
# ===============================
annual_total_kwh = df["total_power_w"].sum() / 1000  # Wh → kWh
print(f"✅ Annual Total Energy Consumption: {annual_total_kwh:.1f} kWh")

print("Generated figures:")
print("- annual_daily_avg_load.png")
print("- annual_energy_share.png")
print("- typical_day_load_summer_winter.png")
print("- seasonal_energy_share.png")
