import pandas as pd
import numpy as np
from core.physics_engine import HeliosPhysics

# 1. SETUP
physics = HeliosPhysics()
print("\n🔍 HELIOS PHYSICS VALIDATION PROTOCOL")
print("=======================================")

# 2. DEFINE TEST CASE (Standard Cruising)
SPEED_KMH = 60
SUN_WM2 = 800
GRAD_PCT = 2.0  # 2% Uphill
TEMP_C = 35

print(f"INPUTS: Speed={SPEED_KMH}km/h | Sun={SUN_WM2}W/m² | Grad={GRAD_PCT}% | Temp={TEMP_C}°C")
print("-" * 40)

# 3. MANUAL CALCULATION (The "Senior's Math" by hand)
# Constants
MASS = 300
G = 9.81
RHO = 1.225
CD = 0.2
AREA = 1.1
BASE_CRR = 0.015

# Conversions
v_ms = SPEED_KMH / 3.6
theta = np.arctan(GRAD_PCT / 100)

# Forces
f_drag = 0.5 * RHO * CD * AREA * (v_ms**2)
crr_corrected = BASE_CRR * (1 + 0.01 * (TEMP_C - 25))
f_rr = crr_corrected * MASS * G * np.cos(theta)
f_grad = MASS * G * np.sin(theta)
f_total = f_drag + f_rr + f_grad

# Motor Power
# Senior's map for 60km/h is exactly 0.90 efficiency
eff_motor = 0.90 
eff_ctrl = 0.97
expected_motor_power = (f_total * v_ms) / (eff_motor * eff_ctrl)

# Solar Power
# Senior's Area = 3.51, Efficiency = 0.18
expected_solar = SUN_WM2 * 3.51 * 0.18
temp_loss = 1 - 0.004 * (TEMP_C - 25) # 0.04 loss
expected_solar_net = expected_solar * temp_loss

expected_net_load = expected_motor_power - expected_solar_net

# 4. APP CALCULATION (Your Code)
actual_net_load = physics.calculate_net_power(SPEED_KMH, SUN_WM2, GRAD_PCT, TEMP_C)

# 5. COMPARISON
print(f"MANUAL CALC (Watts):   {expected_net_load:.4f} W")
print(f"HELIOS APP (Watts):    {actual_net_load:.4f} W")
diff = abs(expected_net_load - actual_net_load)

print("-" * 40)
if diff < 0.1:
    print("✅ STATUS: PASSED (Accuracy > 99.9%)")
    print("   The Digital Twin is synchronized with the Physics Model.")
else:
    print(f"❌ STATUS: FAILED (Diff: {diff} W)")