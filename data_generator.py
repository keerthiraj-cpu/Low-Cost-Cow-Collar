import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_cow_data(cow_id, start_date, num_days):
    """Generates synthetic hourly data for a cow."""
    
    start_datetime = datetime.strptime(start_date, '%Y-%m-%d')
    total_hours = num_days * 24
    timestamps = [start_datetime + timedelta(hours=i) for i in range(total_hours)]
    
    # Baseline Healthy Stats
    mu_rum, sigma_rum = 55.0, 5.0
    mu_act, sigma_act = 450.0, 70.0
    mu_temp, sigma_temp = 38.0, 0.2

    # Generate Healthy Data
    rumination = np.random.normal(mu_rum, sigma_rum, total_hours)
    activity = np.random.normal(mu_act, sigma_act, total_hours)
    temperature = np.random.normal(mu_temp, sigma_temp, total_hours)
    
    # --- Simulated Illness Event (Negative Anomaly) ---
    # Illness starts 10 hours into Day 8 (index 178) and lasts 48 hours
    illness_start_index = (7 * 24) + 10 
    illness_end_index = illness_start_index + 48
    
    if illness_end_index < total_hours:
        # Drop Rumination severely
        rumination[illness_start_index:illness_end_index] = np.random.normal(mu_rum - 20, 3, 48)
        # Drop Activity
        activity[illness_start_index:illness_end_index] = np.random.normal(mu_act - 150, 30, 48)
        # Temp drops early, then rises (Fever phase is simulated for later detection)
        temp_drop_index = illness_start_index + 12
        temperature[illness_start_index:temp_drop_index] = np.random.normal(mu_temp - 1.0, 0.1, 12)
        # We assume the simple MVP only catches the early drop, not the later fever.

    # --- Simulated Estrus Event (Positive Anomaly) ---
    # Estrus starts 5 hours into Day 5 (index 101) and lasts 18 hours
    estrus_start_index = (4 * 24) + 5
    estrus_end_index = estrus_start_index + 18
    
    if estrus_end_index < total_hours:
        # Spike Activity significantly (for Z-score > +2.0)
        activity[estrus_start_index:estrus_end_index] = np.random.normal(mu_act + 180, 20, 18)
        # Drop Rumination slightly
        rumination[estrus_start_index:estrus_end_index] = np.random.normal(mu_rum - 8, 2, 18)


    # Create DataFrame
    data = pd.DataFrame({
        'timestamp': timestamps,
        'cow_id': cow_id,
        'rumination_index': rumination.clip(0, 100),
        'total_activity': activity.clip(0, 1000),
        'neck_temp': temperature
    })
    
    return data

# --- Main Execution ---

NUM_DAYS = 10 
START_DATE = '2025-01-01'
df_cow1 = generate_cow_data('Cow_001', START_DATE, NUM_DAYS)

output_filename = 'synthetic_cow_data.csv'
df_cow1.to_csv(output_filename, index=False)

print(f"Successfully generated {NUM_DAYS} days of data for Cow_001.")
print(f"Data saved to {output_filename}")
print(df_cow1.head())


