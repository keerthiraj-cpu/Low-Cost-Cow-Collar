import pandas as pd
import numpy as np

# --- Configuration: Z-SCORE FUSION THRESHOLDS ---
RUM_ZSCORE_ILLNESS = -1.5 
ACT_ZSCORE_ILLNESS = -1.0
TEMP_DROP_THRESHOLD_C = 1.0 
ACT_ZSCORE_ESTRUS = 2.0
RUM_ZSCORE_ESTRUS = -0.5
BASELINE_WINDOW = 7 * 24 # 168 hours

def detect_anomalies(df):
    """Calculates 7-day rolling Z-scores and applies the fusion logic."""
    
    # 1. Calculate the 7-Day Rolling Baseline (Mean and Standard Deviation)
    rolling_stats = df.groupby('cow_id')[['rumination_index', 'total_activity', 'neck_temp']].rolling(
        window=BASELINE_WINDOW, 
        min_periods=BASELINE_WINDOW 
    )
    
    # Calculate Rolling Mean and Standard Deviation (std)
    df['rum_mean'] = rolling_stats['rumination_index'].mean().reset_index(level=0, drop=True)
    df['rum_std'] = rolling_stats['rumination_index'].std().reset_index(level=0, drop=True)
    df['act_mean'] = rolling_stats['total_activity'].mean().reset_index(level=0, drop=True)
    df['act_std'] = rolling_stats['total_activity'].std().reset_index(level=0, drop=True)
    df['temp_mean'] = rolling_stats['neck_temp'].mean().reset_index(level=0, drop=True)
    
    # 2. Calculate Z-Scores
    df['rum_zscore'] = (df['rumination_index'] - df['rum_mean']) / df['rum_std']
    df['act_zscore'] = (df['total_activity'] - df['act_mean']) / df['act_std']
    
    # --- 3. Apply Illness Fusion Rule (ALL THREE must be true) ---
    is_rum_low_ill = (df['rum_zscore'] < RUM_ZSCORE_ILLNESS)
    is_act_low_ill = (df['act_zscore'] < ACT_ZSCORE_ILLNESS)
    is_temp_low_ill = (df['neck_temp'] < df['temp_mean'] - TEMP_DROP_THRESHOLD_C)
    
    df['ILLNESS_ALERT'] = np.where(
        is_rum_low_ill & is_act_low_ill & is_temp_low_ill, 
        'WARNING: Early Illness Detected', 
        'OK'
    )
    
    # --- 4. Apply Estrus Fusion Rule and Find Peak ---
    is_act_high_estrus = (df['act_zscore'] > ACT_ZSCORE_ESTRUS)
    is_rum_low_estrus = (df['rum_zscore'] < RUM_ZSCORE_ESTRUS)
    
    df['in_estrus_window'] = is_act_high_estrus & is_rum_low_estrus
    df['window_group'] = (df['in_estrus_window'] != df['in_estrus_window'].shift(1)).cumsum()
    
    def get_peak_estrus_hour(group):
        if group['in_estrus_window'].all():
            peak_row = group['act_zscore'].idxmax()
            group.loc[peak_row, 'ESTRUS_ALERT'] = 'PEAK ESTRUS HOUR'
        return group

    df['ESTRUS_ALERT'] = np.where(df['in_estrus_window'], 'Estrus Detected', 'OK')
    df = df.groupby('window_group', dropna=False).apply(get_peak_estrus_hour)
    
    # 5. Cleanup 
    df.dropna(subset=['rum_mean'], inplace=True)
    df.drop(columns=['window_group', 'in_estrus_window'], inplace=True)
    
    return df

# --- Main Execution ---
if __name__ == "__main__":
    try:
        data_file = 'synthetic_cow_data.csv'
        df = pd.read_csv(data_file)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        df_processed = detect_anomalies(df.copy())
        
        alerts = df_processed[(df_processed['ILLNESS_ALERT'] != 'OK') | (df_processed['ESTRUS_ALERT'] != 'OK')]
        
        if not alerts.empty:
            print("\n--- Detected Alerts (Z-SCORE MODEL) ---")
            print(alerts[['timestamp', 'rum_zscore', 'act_zscore', 'ILLNESS_ALERT', 'ESTRUS_ALERT']].head(10))
            print("\nAnalysis Complete. Saving 'processed_cow_data.csv'")
            
        df_processed.to_csv('processed_cow_data.csv', index=False)
        
    except FileNotFoundError:
        print(f"Error: The file '{data_file}' was not found. Please run data_generator.py first.")
