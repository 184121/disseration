import pandas as pd

def generate_pv_from_irradiance(
    irradiance_file,
    output_file,
    area_m2=25.0,
    module_efficiency=0.20,
    system_efficiency=0.95
):
    """
    Compute hourly PV array output from irradiance data.

    Parameters:
    irradiance_file (str): Path to input CSV containing irradiance (e.g., 'swgdn' in W/m²).
    output_file (str): Path to output CSV file with columns 'hour' and 'pv_generation_W'.
    area_m2 (float): Total area of the PV array in square metres. Default is 25 m².
    module_efficiency (float): PV module conversion efficiency (e.g., 0.20 for 20%).
    system_efficiency (float): System efficiency accounting for inverter, wiring losses, etc. Default is 95%.
    """
    # Read the irradiance data, skip comment lines starting with '#'
    df = pd.read_csv(irradiance_file, comment='#')

    # Determine which column contains the irradiance values; adjust if your column name differs
    irradiance_col = 'swgdn'
    if irradiance_col not in df.columns:
        raise ValueError(f"Column '{irradiance_col}' not found in input file.")

    # Calculate PV power (W) for each hour: irradiance * area * module efficiency * system efficiency
    df['pv_generation_W'] = (
        df[irradiance_col] * area_m2 * module_efficiency * system_efficiency
    )

    # Create an hour index starting from 0
    df['hour'] = range(len(df))

    # Write the result to a new CSV containing only the hour index and PV generation columns
    df[['hour', 'pv_generation_W']].to_csv(output_file, index=False)

# Example usage:
# Convert irradiance data (e.g., 'solar_irradiance.csv') to PV generation file 'pv_generation_only.csv'
generate_pv_from_irradiance(
    irradiance_file='solar irradiance.csv',
    output_file='pv_generation.csv',
    area_m2=25.0,
    module_efficiency=0.20,
    system_efficiency=0.95
)
