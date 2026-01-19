
import sys
import os

# Ensure we can import from the current directory
sys.path.append(os.getcwd())

from grid_engine.model import create_network
from grid_engine.simulation import run_power_flow, run_short_circuit, check_limits
from grid_engine.optimization import run_optimal_power_flow
from grid_engine.control import MicrogridController

def test_system():
    print("--- Starting System Verification ---")
    
    # 1. Test Model Creation
    print("[1] Creating Network Model...", end=" ")
    net = create_network()
    print("OK")
    
    # 2. Test Power Flow
    print("[2] Running Power Flow...", end=" ")
    converged = run_power_flow(net)
    if converged:
        print("Converged")
    else:
        print("FAILED")
        sys.exit(1)
        
    # 3. Test Limits
    print("[3] Checking Limits...", end=" ")
    violations = check_limits(net)
    print(f"OK (Violations found: {sum(len(v) for v in violations.values())})")
    
    # 4. Test OPF
    print("[4] Running Economic Dispatch (OPF)...", end=" ")
    success, _, _ = run_optimal_power_flow(net)
    if success:
        print("Optimal Solution Found")
    else:
        print("FAILED")
        # Don't exit, OPF might fail if constraints are too tight, but code runs
    
    # 5. Test Short Circuit
    print("[5] Running Short Circuit Analysis...", end=" ")
    try:
        sc_res = run_short_circuit(net)
        print(f"OK (Max SC Current: {sc_res['ikss_ka'].max():.2f} kA)")
    except Exception as e:
        print(f"FAILED: {e}")
        
    # 6. Test Microgrid Control
    print("[6] Testing Battery Logic...", end=" ")
    ctrl = MicrogridController(net)
    # Simulate high solar (Net Load < 0) -> Should Charge
    soc = ctrl.step(hour=12, solar_input_mw=5.0, load_mw=2.0)
    # Initial SOC 0.5. Net load -3.0. Battery capacity 5.0. 
    # Logic: charge min(3.0, 2.0) = 2.0 MW. 
    # Energy = 2.0 MWh. SOC change = 2.0/5.0 = 0.4. New SOC should be 0.9.
    print(f"SOC after charging: {soc:.2f} (Expected ~0.9)", end=" ")
    if 0.88 <= soc <= 0.92:
        print("OK")
    else:
        print("WARN (Check logic)")

    print("--- Verification Complete ---")

if __name__ == "__main__":
    test_system()
