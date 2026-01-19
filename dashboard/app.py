
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
import os

# Add parent directory to path to import grid_engine
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from grid_engine.model import create_network
from grid_engine.simulation import run_power_flow, check_limits
from grid_engine.optimization import run_optimal_power_flow
from grid_engine.control import MicrogridController
from grid_engine.forecasting import get_solar_forecast

# Page Config
st.set_page_config(page_title="Smart Grid Ops Center", layout="wide", page_icon="⚡")

# Custom CSS for "Premium" look
st.markdown("""
<style>
    .stApp { background-color: #0e1117; color: white; }
    .metric-card { background-color: #1f2937; padding: 20px; border-radius: 10px; border: 1px solid #374151; }
    h1, h2, h3 { color: #60a5fa; }
</style>
""", unsafe_allow_html=True)

st.title("⚡ Smart Grid Operations Center")

# Sidebar Controls
st.sidebar.header("Control Panel")
sim_mode = st.sidebar.selectbox("Simulation Mode", ["Snapshot", "24h Forecast Simulation"])

# Initialize Grid (Session State)
if 'net' not in st.session_state:
    st.session_state.net = create_network()
    st.session_state.controller = MicrogridController(st.session_state.net)

net = st.session_state.net
controller = st.session_state.controller

if sim_mode == "Snapshot":
    st.sidebar.subheader("Live Conditions")
    solar_scaling = st.sidebar.slider("Global Solar Scaling", 0.0, 1.2, 1.0)
    load_scaling = st.sidebar.slider("Global Load Scaling", 0.5, 2.0, 1.0)
    
    # Apply Scalings
    net.sgen["scaling"] = solar_scaling
    net.load["scaling"] = load_scaling
    
    # Run Flow
    if st.sidebar.button("Run Power Flow"):
        success = run_power_flow(net)
        if success:
            st.success("Power Flow Converged")
        else:
            st.error("Power Flow Diverged")
            
    if st.sidebar.button("Run OPF (Economic Dispatch)"):
        with st.spinner("Optimizing..."):
            success, gen_res, ext_res = run_optimal_power_flow(net)
            if success:
                st.success("Optimization Successful")
            else:
                st.error("OPF Failed")

    # Dashboard Grid
    col1, col2, col3 = st.columns(3)
    
    # Key Metrics
    total_load = net.res_load.p_mw.sum() if not net.res_load.empty else 0
    total_gen = net.res_sgen.p_mw.sum() + net.res_ext_grid.p_mw.sum() if not net.res_sgen.empty else 0
    loss = total_gen - total_load
    
    col1.metric("Total Load", f"{total_load:.2f} MW")
    col2.metric("Total Generation", f"{total_gen:.2f} MW")
    col3.metric("Grid Losses", f"{loss:.3f} MW")
    
    # Detailed Views
    st.markdown("---")
    tab1, tab2, tab3 = st.tabs(["Voltage Profile", "Asset Loading", "Battery Status"])
    
    with tab1:
        st.subheader("Bus Voltage Profile")
        if not net.res_bus.empty:
            df_bus = net.res_bus.reset_index()
            fig = px.bar(df_bus, x="index", y="vm_pu", 
                         title="Bus Voltages (p.u.)",
                         labels={"index": "Bus ID", "vm_pu": "Voltage (pu)"})
            # Add limits
            fig.add_hrect(y0=0.95, y1=1.05, line_width=0, fillcolor="green", opacity=0.1)
            st.plotly_chart(fig, use_container_width=True)
            
    with tab2:
        st.subheader("Line & Transformer Loading")
        if not net.res_line.empty:
            df_line = net.res_line.reset_index()
            fig_line = px.bar(df_line, x="index", y="loading_percent", 
                              title="Line Loading (%)",
                              color="loading_percent",
                              color_continuous_scale=["green", "yellow", "red"])
            st.plotly_chart(fig_line, use_container_width=True)

    with tab3:
        st.subheader("Storage Systems")
        st.write(net.storage)
        st.metric("Battery SOC", f"{controller.battery_state_soc*100:.1f}%")

elif sim_mode == "24h Forecast Simulation":
    st.subheader("Day-Ahead Solar Forecasting & Dispatch")
    
    if st.button("Fetch Forecast"):
        forecast_df = get_solar_forecast()
        st.session_state.forecast = forecast_df
        
    if "forecast" in st.session_state:
        df = st.session_state.forecast
        st.line_chart(df.set_index("date")["GHI"])
        st.info("Simulation of dispatch logic over 24h is ready. (See `control.py` for logic)")

st.sidebar.markdown("---")
st.sidebar.caption("System: Python 3.10 | Pandapower 2.14 | FastAPI")
