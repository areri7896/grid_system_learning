
from fastapi import APIRouter, HTTPException
from grid_engine.model import create_network, get_net_json
from grid_engine.simulation import run_power_flow, check_limits
from grid_engine.forecasting import get_solar_forecast
import pandas as pd

router = APIRouter()

# Initialize a global grid state for this demo
# In production, this might be a database or a persistent singleton
net = create_network()
run_power_flow(net)

@router.get("/grid/status")
def get_grid_status():
    """
    Returns critical grid metrics:
    - Bus Voltages
    - Line Loadings
    - Total Generation vs Load
    """
    # Re-run flow to ensure latest state
    converged = run_power_flow(net)
    
    if not converged:
        raise HTTPException(status_code=500, detail="Power Flow Diverged! Grid unstable.")

    # Extract simplified metrics for frontend
    status = {
        "buses": net.res_bus[["vm_pu", "va_degree"]].to_dict(orient="index"),
        "lines": net.res_line[["loading_percent"]].to_dict(orient="index"),
        "generation_total_mw": net.res_sgen["p_mw"].sum() + net.res_ext_grid["p_mw"].sum(),
        "load_total_mw": net.res_load["p_mw"].sum(),
        "alerts": check_limits(net)
    }
    return status

@router.get("/grid/topology")
def get_topology():
    """Returns the full pandapower network as JSON for visualization."""
    return get_net_json(net)

@router.get("/forecast/solar")
def get_forecast():
    """Returns solar irradiance forecast."""
    df = get_solar_forecast()
    return df.to_dict(orient="records")

@router.post("/control/dispatch")
def dispatch_gen(gen_id: int, p_mw: float):
    """
    Manual dispatch command for a generator.
    """
    if gen_id not in net.sgen.index:
        raise HTTPException(status_code=404, detail="Generator not found")
    
    # Update setpoint
    net.sgen.at[gen_id, "p_mw"] = p_mw
    
    # Run flow to validate
    run_power_flow(net)
    
    return {"status": "success", "new_p_mw": p_mw}
