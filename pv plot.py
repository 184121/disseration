import pandas as pd
import matplotlib.pyplot as plt

# Read the CSV and parse the 'datetime' column as datetime objects
df = pd.read_csv('pv_sim_30pct_25m2_20kwh_in_w2.csv', parse_dates=['datetime'])

# Calculate daily total energy (in kWh)
df['date'] = df['datetime'].dt.date
daily = df.groupby('date').agg({
    'load_W': lambda x: x.sum() / 1000,         # Aggregate hourly power and convert to kWh
    'pv_generation_W': lambda x: x.sum() / 1000,
    'battery_SOC_Wh': 'last'                    # Use the last value of battery SOC (Wh) per day
}).rename(columns={
    'load_W': 'load_kWh',
    'pv_generation_W': 'pv_kWh',
    'battery_SOC_Wh': 'battery_Wh'
})

# Figure 1: Daily load vs. PV generation
plt.figure(figsize=(12, 4))
plt.plot(daily.index, daily['load_kWh'], label='Load (kWh)', color='red')
plt.plot(daily.index, daily['pv_kWh'], label='PV generation (kWh)', color='blue')
plt.xlabel('Date')
plt.ylabel('Energy (kWh)')
plt.title('Daily Load and PV Generation')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig('daily_energy_plot.png')

# Figure 2: Daily load, PV generation, and battery state of charge
plt.figure(figsize=(12, 4))
plt.plot(daily.index, daily['load_kWh'], label='Load (kWh)', color='red')
plt.plot(daily.index, daily['pv_kWh'], label='PV generation (kWh)', color='blue')
plt.plot(daily.index, daily['battery_Wh'] / 1000, label='Battery SOC (kWh)', color='green')
plt.xlabel('Date')
plt.ylabel('Energy (kWh)')
plt.title('Daily Load, PV Generation and Battery SOC')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig('daily_energy_battery_plot.png')

# Figure 3: Typical day power profile
# Select the day with load closest to the median as the representative day
typical_date = daily.iloc[(daily['load_kWh'] - daily['load_kWh'].median()).abs().argsort()].index[0]
df_typical = df[df['date'] == typical_date]

plt.figure(figsize=(12, 4))
plt.plot(df_typical['datetime'], df_typical['load_W'], label='Load Power (W)', color='red')
plt.plot(df_typical['datetime'], df_typical['pv_generation_W'], label='PV Generation (W)', color='blue')
plt.xlabel('Time')
plt.ylabel('Power (W)')
plt.title(f'Typical Day Power Profile ({typical_date})')
plt.legend()
plt.grid(True)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('typical_day_plot.png')

print(f'Typical day selected: {typical_date}')
