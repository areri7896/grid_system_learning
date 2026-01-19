
import pandapower as pp
import pandapower.shortcircuit as sc

def run_power_flow(net):
    """
    Runs Newton-Raphson power flow.
    Returns True if converged, False otherwise.
    """
    try:
        # runpp handles basic power flow
        pp.runpp(net, algorithm='nr', enforce_q_lims=True)
        return True
    except pp.LoadflowNotConverged:
        return False

def run_short_circuit(net):
    """
    Runs short circuit analysis (Max/Min).
    Calculates ikss (initial symmetrical short-circuit current).
    """
    # Max short circuit currents (useful for switchgear rating)
    # ip = peak short circuit current
    # ith = thermal equivalent short circuit current
    sc.calc_sc(net, case="max", ip=True, ith=True, branch_results=True)
    return net.res_bus_sc

def check_limits(net):
    """
    Checks for limit violations after power flow.
    Returns dict of violations.
    """
    violations = {
        "voltage_high": [],
        "voltage_low": [],
        "line_overload": [],
        "trafo_overload": []
    }
    
    # Check bus voltages (typical limits 0.95 - 1.05 pu)
    # Filter for buses that have results
    for idx, row in net.res_bus.iterrows():
        if row['vm_pu'] > 1.05:
            violations["voltage_high"].append(idx)
        if row['vm_pu'] < 0.95:
            violations["voltage_low"].append(idx)
            
    # Check lines (loading percent > 100)
    for idx, row in net.res_line.iterrows():
        if row['loading_percent'] > 100:
            violations["line_overload"].append(idx)
            
    # Check trafos
    for idx, row in net.res_trafo.iterrows():
        if row['loading_percent'] > 100:
            violations["trafo_overload"].append(idx)
            
    return violations
