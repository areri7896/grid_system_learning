
import pandapower as pp
import numpy as np

def run_economic_dispatch(net):
    """
    Simple Economic Dispatch ignoring network constraints (Copper Plate).
    For true grid-aware optimization, we use OPF below.
    """
    # This acts as a fallback or pre-calc
    pass

def run_optimal_power_flow(net):
    """
    Runs AC Optimal Power Flow.
    Objective: Minimize generation cost.
    Constraints: Voltage limits, Line loading limits.
    """
    # Set limits for OPF if not set
    # Voltage limits (Relaxed for demo stability)
    net.bus["min_vm_pu"] = 0.90
    net.bus["max_vm_pu"] = 1.10
    
    # Ensure controllable flags are set
    net.sgen["controllable"] = True
    if not net.storage.empty:
        net.storage["controllable"] = True
        
    # Line loading limit
    net.line["max_loading_percent"] = 100.0
    
    # Generator Limits (Required for OPF)
    # Solar: Min 0, Max = current P_mw (or Nominal if simplified)
    net.sgen["min_p_mw"] = 0.0
    net.sgen["max_p_mw"] = net.sgen["p_mw"]
    net.sgen["min_q_mvar"] = -net.sgen["sn_mva"]
    net.sgen["max_q_mvar"] = net.sgen["sn_mva"]
    
    # Ext Grid Limits
    net.ext_grid["min_p_mw"] = -1000.0
    net.ext_grid["max_p_mw"] = 1000.0
    net.ext_grid["min_q_mvar"] = -1000.0
    net.ext_grid["max_q_mvar"] = 1000.0
    
    # Storage Limits
    # p < 0 is generation (discharging), p > 0 is load (charging)
    if not net.storage.empty:
        net.storage["min_p_mw"] = -2.0 # Max discharge
        net.storage["max_p_mw"] = 2.0  # Max charge
        net.storage["min_q_mvar"] = -1.0
        net.storage["max_q_mvar"] = 1.0
    
    # Cost definition
    # Create simple linear costs if not present
    # Solar has near zero marginal cost, grid has high cost
    if net.poly_cost.empty:
        # Ext Grid Cost (Market Price) ~ $50/MWh
        # element_type, et, element, cp0_eur, cp1_eur_per_mw, cp2_eur_per_mw2
        pp.create_poly_cost(net, element=net.ext_grid.index[0], et="ext_grid", cp1_eur_per_mw=50)
        
        # Solar Cost ~ $0/MWh (Renewable priority)
        for idx in net.sgen.index:
            pp.create_poly_cost(net, element=idx, et="sgen", cp1_eur_per_mw=0)
            
    try:
        pp.runopp(net)
        return True, net.res_sgen, net.res_ext_grid
    except pp.OPFNotConverged:
        return False, None, None

def run_solar_curtailment(net, curtailment_factor=0.5):
    """
    Manually curtail solar if needed (Logic for load shedding/shifting scenarios).
    """
    net.sgen["scaling"] = curtailment_factor
