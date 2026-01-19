
import pandas as pd

class MicrogridController:
    def __init__(self, net):
        self.net = net
        self.battery_state_soc = 0.5 # 50% initial charge
        self.battery_capacity_mwh = 5.0

    def step(self, hour, solar_input_mw, load_mw):
        """
        Time-step logic for 24h simulation.
        Decides battery action based on 'Net Load'.
        """
        # Calculate Net Load (Load - Solar)
        net_load = load_mw - solar_input_mw
        
        # Simple Logic:
        # If Solar > Load (Net Load < 0): Charge Battery
        # If Load > Solar (Net Load > 0): Discharge Battery
        
        battery_action_mw = 0.0 # (+) discharge, (-) charge
        
        if net_load < 0:
            # Surplus energy -> Charge
            # Capability to charge depends on Max Power & SOC
            potential_charge = abs(net_load)
            # Check SOC limit (can't charge if full)
            if self.battery_state_soc < 1.0:
                battery_action_mw = -1.0 * min(potential_charge, 2.0) # Max 2MW charge rate
                
        else:
            # Deficit energy -> Discharge
            if self.battery_state_soc > 0.1: # Min 10% SOC
                battery_action_mw = min(net_load, 2.0) # Max 2MW discharge
                
        # Apply to network
        # Storage in pandapower: p_mw > 0 is consuming (charging)?? 
        # Wait, standard convention:
        # Load: p > 0 consumes.
        # Gen: p > 0 generates.
        # Storage: p > 0 consumes (charging) usually in pp?
        # Let's verify documentation or standard. 
        # In Pandapower: p_mw > 0 = charging (load-like), p_mw < 0 = discharging (gen-like).
        
        # My logic above: battery_action_mw (+) was discharge.
        # So pp_value = -battery_action_mw
        
        battery_idx = self.net.storage.index[0]
        self.net.storage.at[battery_idx, "p_mw"] = -battery_action_mw  # Invert for PP convention
        
        # Update SOC (assuming 1 hour step for simplicity)
        # energy_change is positive if charging (battery_action_mw is negative)
        # battery_action_mw: (-) charging, (+) discharging
        # energy_change = -(-2) = 2 MWh added to battery
        energy_change = -battery_action_mw * 1 # MW * h
        self.battery_state_soc += (energy_change / self.battery_capacity_mwh)
        self.battery_state_soc = max(0.0, min(1.0, self.battery_state_soc))
        
        return self.battery_state_soc

def check_load_shedding(net, frequency):
    """
    Under-Frequency Load Shedding (UFLS) Logic.
    If frequency drops below thresholds, disconnect loads.
    """
    shed_log = []
    if frequency < 49.5:
         # Stage 1: Drop Residential
         net.load.at[1, "in_service"] = False
         shed_log.append("Stage 1 Shedding Triggered")
    if frequency < 49.0:
         # Stage 2: Drop Industrial
         net.load.at[0, "in_service"] = False
         shed_log.append("Stage 2 Shedding Triggered")
         
    return shed_log
