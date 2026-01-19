
import pandapower as pp
import pandapower.networks as nw

def create_network():
    """
    Creates a sample 14-bus CIGRE network or a custom solar-heavy grid.
    For this specific task, we'll build a custom simple grid to demonstrate capabilities clearly:
    - 1 Slack Bus (External Grid connection)
    - Medium Voltage Distribution Ring
    - Solar PV Generation attached to load buses
    - Battery Storage Systems
    """
    net = pp.create_empty_network()

    # Create Buses
    # High Voltage (HV) - External Grid Connection
    bus_hv = pp.create_bus(net, vn_kv=110, name="HV Bus", geodata=(0, 10))

    # Medium Voltage (MV) - Distribution Side
    bus_mv_1 = pp.create_bus(net, vn_kv=20, name="MV Main", geodata=(0, 8))
    bus_mv_2 = pp.create_bus(net, vn_kv=20, name="Solar Field 1", geodata=(-3, 6))
    bus_mv_3 = pp.create_bus(net, vn_kv=20, name="Industrial Load", geodata=(3, 6))
    bus_mv_4 = pp.create_bus(net, vn_kv=20, name="Solar Field 2", geodata=(-2, 4))
    bus_mv_5 = pp.create_bus(net, vn_kv=20, name="Residential Load", geodata=(2, 4))

    # Create External Grid Connection (Swing Bus)
    # s_sc_max_mva needed for short circuit analysis
    pp.create_ext_grid(net, bus=bus_hv, vm_pu=1.00, name="Grid Connection", s_sc_max_mva=1000, rx_max=0.1)

    # Create Transformer HV-MV
    pp.create_transformer(net, hv_bus=bus_hv, lv_bus=bus_mv_1, std_type="25 MVA 110/20 kV", name="Main Trafo")

    # Create Lines (Cables) using explicit parameters (approx NA2XS2Y 1x240)
    # R: 0.12, X: 0.11, C: 300, I_max: 0.4 kA
    line_conf = {"r_ohm_per_km": 0.12, "x_ohm_per_km": 0.11, "c_nf_per_km": 300, "max_i_ka": 0.4}
    
    pp.create_line_from_parameters(net, from_bus=bus_mv_1, to_bus=bus_mv_2, length_km=2.0, name="Line 1-2", **line_conf)
    pp.create_line_from_parameters(net, from_bus=bus_mv_1, to_bus=bus_mv_3, length_km=2.5, name="Line 1-3", **line_conf)
    pp.create_line_from_parameters(net, from_bus=bus_mv_2, to_bus=bus_mv_4, length_km=1.5, name="Line 2-4", **line_conf)
    pp.create_line_from_parameters(net, from_bus=bus_mv_3, to_bus=bus_mv_5, length_km=1.2, name="Line 3-5", **line_conf)
    # Loop connection for reliability
    pp.create_line_from_parameters(net, from_bus=bus_mv_4, to_bus=bus_mv_5, length_km=3.0, name="Line 4-5", **line_conf)

    # Create Loads (Static for now, will be updated by time series)
    pp.create_load(net, bus=bus_mv_3, p_mw=5.0, q_mvar=1.2, name="Factory Load", scaling=1.0)
    pp.create_load(net, bus=bus_mv_5, p_mw=2.5, q_mvar=0.6, name="Residential Load", scaling=1.0)

    # Create Static Generators (Solar PV)
    # p_mw here is capacity/nominal power
    # k is ratio of nominal to short circuit current (typ 1.2 for inverters)
    pp.create_sgen(net, bus=bus_mv_2, p_mw=3.0, q_mvar=0.0, sn_mva=3.5, name="PV Farm 1", type="PV", scaling=1.0, controllable=True, k=1.2)
    pp.create_sgen(net, bus=bus_mv_4, p_mw=2.0, q_mvar=0.0, sn_mva=2.5, name="PV Farm 2", type="PV", scaling=1.0, controllable=True, k=1.2)

    # Create Storage (Battery)
    # p_mw negative = charging, positive = discharging
    pp.create_storage(net, bus=bus_mv_1, p_mw=0.0, max_e_mwh=5.0, name="Main ESS", controllable=True)

    return net

def get_net_json(net):
    return pp.to_json(net, return_string=True)
