import streamlit as st
import pandas as pd
import plotly.express as px

# --- Configuration ---
DATA_FILE = 'processed_cow_data.csv'
BASELINE_DAYS = 7
# Define the Z-Score thresholds for visualization reference
ILLNESS_RUM_ZSCORE = -1.5
ESTRUS_ACT_ZSCORE = 2.0

# --- Custom Functions for Visualization ---

def plot_zscore_chart(df_cow, data_col, zscore_col, mean_col, std_col, title, threshold_pos=None, threshold_neg=None):
    """Generates a time-series chart with baseline and Z-Score threshold lines."""
    
    fig = px.line(df_cow, x='timestamp', y=data_col, 
                  title=title, template="plotly_white", line_shape='spline')
    
    # 1. Add Rolling Mean (The Cow's Personalized Baseline)
    fig.add_scatter(x=df_cow['timestamp'], y=df_cow[mean_col], mode='lines', 
                    name=f'{BASELINE_DAYS}-Day Mean (Baseline)', 
                    line=dict(dash='dash', color='gray', width=1.5))

    # 2. Add Z-Score Thresholds for Alerts
    if threshold_neg is not None:
        lower_bound = df_cow[mean_col] + (df_cow[std_col] * threshold_neg)
        fig.add_scatter(x=df_cow['timestamp'], y=lower_bound, mode='lines', 
                        name=f'Alert Threshold ({threshold_neg}σ)', 
                        line=dict(color='red', dash='dot'), opacity=0.7)

    if threshold_pos is not None:
        upper_bound = df_cow[mean_col] + (df_cow[std_col] * threshold_pos)
        fig.add_scatter(x=df_cow['timestamp'], y=upper_bound, mode='lines', 
                        name=f'Alert Threshold (+{threshold_pos}σ)', 
                        line=dict(color='green', dash='dot'), opacity=0.7)

    fig.update_layout(xaxis_title="Time", yaxis_title=data_col.replace('_', ' ').title(), 
                      hovermode="x unified", height=450)
    
    st.plotly_chart(fig, use_container_width=True)


# --- Streamlit Application ---

st.set_page_config(layout="wide", page_title="Low-Cost Dairy Farm Anomaly Detector")

@st.cache_data
def load_data():
    """Loads and preprocesses data."""
    try:
        df = pd.read_csv(DATA_FILE)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        # Filter out the first 7 days where the baseline is undefined
        df = df.dropna(subset=['rum_mean'])
        return df
    except FileNotFoundError:
        st.error(f"Error: Could not find {DATA_FILE}. Please run anomaly_detector.py first.")
        return pd.DataFrame()

df_full = load_data()
if df_full.empty:
    st.stop()

st.title("🐮 Low-Cost Cow Collar: Fusion Logic Dashboard")
st.subheader("Transparent, Personalized Anomaly Detection (Illness & Estrus)")

# --- Sidebar for Cow Selection ---
st.sidebar.header("Configuration")
selected_cow = st.sidebar.selectbox("Select Cow ID:", df_full['cow_id'].unique())
df_cow = df_full[df_full['cow_id'] == selected_cow].copy()

# --- Main Alert Status Panel (Actionable Cards) ---
st.markdown("---")
current_row = df_cow.iloc[-1] # Focus on the most recent data point

col1, col2 = st.columns(2)

# ILLNESS ALERT CARD
if current_row['ILLNESS_ALERT'] != 'OK':
    col1.error(f"🔴 **ILLNESS WARNING**", icon="🚨")
    col1.metric("Current Status", current_row['ILLNESS_ALERT'])
    col1.markdown(f"**Advice:** Isolate cow immediately. **Rumination is below {abs(current_row['rum_zscore']):.2f}σ**.")
else:
    col1.success(f"✅ **Illness Status: OK**", icon="😊")
    col1.metric("Current Status", "Within Personalized Baseline")
    
# ESTRUS ALERT CARD
if current_row['ESTRUS_ALERT'] == 'PEAK ESTRUS HOUR':
    col2.warning(f"🟢 **PEAK ESTRUS HOUR**", icon="🔥")
    col2.metric("Current Status", current_row['ESTRUS_ALERT'])
    col2.markdown(f"**Advice:** **Optimal time for AI is NOW.** Activity is at its historical peak.")
elif current_row['ESTRUS_ALERT'] == 'Estrus Detected':
    col2.info(f"🟡 **Estrus Window Open**", icon="🌡️")
    col2.metric("Current Status", current_row['ESTRUS_ALERT'])
    col2.markdown("**Advice:** Prepare for AI. Peak hour expected soon.")
else:
    col2.success(f"✅ **Estrus Status: OK**", icon="😴")
    col2.metric("Current Status", "Not in Heat")

st.markdown("---")

# --- Visualization Section ---
st.header(f"Time-Series Proof: {selected_cow}")

# Chart 1: Rumination Index (R)
plot_zscore_chart(df_cow, 'rumination_index', 'rum_zscore', 'rum_mean', 'rum_std', 
                  "Rumination Index (R) vs. Personalized Baseline", 
                  threshold_neg=ILLNESS_RUM_ZSCORE, threshold_pos=None)

# Chart 2: Total Activity (A)
plot_zscore_chart(df_cow, 'total_activity', 'act_zscore', 'act_mean', 'act_std', 
                  "Total Activity (A) vs. Personalized Baseline", 
                  threshold_neg=-1.0, # Illness confirmation threshold
                  threshold_pos=ESTRUS_ACT_ZSCORE)  # Estrus Threshold

st.subheader("Last 24 Hours of Data and Z-Scores")
st.dataframe(df_cow.sort_values('timestamp', ascending=False).head(24), use_container_width=True)
