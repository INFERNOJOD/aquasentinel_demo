import streamlit as st
import time
import random

# ===================================================================
# 1. THE "AQUASENTINEL" CORE LOGIC (THE BRAIN)
# ===================================================================
# --- Your AquaSentinel Brain ---
GATE_STATUS = "CLOSED"
# LOWERED THRESHOLD FOR A FASTER DEMO
WATER_LEVEL_THRESHOLD = 60.0 # % 
FORECAST_THRESHOLD_MM = 20.0 # mm

def run_aquasentinel_logic(sensor_data):
    """This is your core AI logic."""
    global GATE_STATUS
    
    water_level = sensor_data["water_level_percent"]
    forecast = sensor_data["forecast_mm"]
    
    # --- Your Logic from Slide 5 ---
    if water_level > WATER_LEVEL_THRESHOLD and forecast > FORECAST_THRESHOLD_MM:
        GATE_STATUS = "OPEN"
    else:
        GATE_STATUS = "CLOSED"

    return GATE_STATUS

# ===================================================================
# 2. SESSION STATE (Initialize variables)
# ===================================================================
# --- Your Digital Drain ---
if 'water_level' not in st.session_state:
    st.session_state.water_level = 10.0  # % full
if 'water_level_history' not in st.session_state:
    st.session_state.water_level_history = [10.0] * 30 
if 'storm_counter' not in st.session_state:
    st.session_state.storm_counter = 0

# ===================================================================
# 3. THE "CENTRAL CONTROL" DASHBOARD (STREAMLIT APP)
# ===================================================================
st.set_page_config(layout="wide")
st.title("🌊 AquaSentinel - Live Simulation")

# --- Setup the dashboard areas
col1, col2 = st.columns(2)

with col1:
    st.subheader("🚨 System Status")
    gate_status_placeholder = st.empty()
    
    # --- THIS IS THE NEW BUTTON ---
    if st.button("🔴 SIMULATE MAJOR STORM"):
        st.session_state.storm_counter = 5 # Set storm to last for 5 'ticks'

with col2:
    st.subheader("🌦️ Live Data")
    forecast_placeholder = st.empty()
    level_placeholder = st.empty()

st.subheader("📊 Live Water Level (%)")
chart_placeholder = st.empty()

# ===================================================================
# 4. THE LIVE-UPDATING LOOP
# ===================================================================
while True:
    # 1. DETERMINE CURRENT ENVIRONMENT (IS IT RAINING?)
    is_raining = False
    current_forecast = 0
    if st.session_state.storm_counter > 0:
        is_raining = True
        current_forecast = 50
        st.session_state.storm_counter -= 1
    else:
        is_raining = False
        current_forecast = 5

    # 2. RUN THE "BRAIN" based on CURRENT water level
    sensor_data_for_logic = {
        "water_level_percent": st.session_state.water_level,
        "forecast_mm": current_forecast
    }
    gate_status = run_aquasentinel_logic(sensor_data_for_logic) # This returns "OPEN" or "CLOSED"

    # 3. CALCULATE THE *NEW* WATER LEVEL
    # a. Add water if it's raining
    if is_raining:
        st.session_state.water_level += random.uniform(10, 15) # Water rises fast

    # b. Drain water based on gate status
    if gate_status == "OPEN":
        # Gates are open, drain FAST (faster than the rain)
        st.session_state.water_level -= random.uniform(12, 18) 
    else:
        # Gates are closed, drain SLOWLY
        st.session_state.water_level -= random.uniform(1, 3) 

    # --- Keep values in a realistic range ---
    st.session_state.water_level = max(0, min(st.session_state.water_level, 100))

    # 4. UPDATE ALL DASHBOARD ELEMENTS
    with gate_status_placeholder.container():
        if gate_status == "OPEN":
            st.success("✅ Smart Gates: OPEN")
        else:
            st.error("🔒 Smart Gates: CLOSED")
            
    forecast_placeholder.metric("Rain Forecast", f"{current_forecast} mm")
    level_placeholder.metric("Water Level", f"{st.session_state.water_level:.2f} %") # Format the float

    # Update chart
    st.session_state.water_level_history.pop(0) 
    st.session_state.water_level_history.append(st.session_state.water_level)
    
    chart_placeholder.line_chart(st.session_state.water_level_history, use_container_width=True)
    
    time.sleep(1.2)