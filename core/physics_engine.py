import numpy as np

class HeliosPhysics:
    def __init__(self):
        # SENIOR'S PATENTED CONSTANTS
        self.MASS = 300
        self.G = 9.81
        self.RHO_AIR = 1.225
        self.AREA = 1.1
        self.CD = 0.2
        self.BASE_CRR = 0.015
        self.SOLAR_EFF = 0.18
        self.SOLAR_AREA = 3.51 

    def get_motor_efficiency(self, speed_kmh):
        # Piecewise linear interpolation (The "Secret Sauce")
        if speed_kmh <= 10: return 0.44
        if speed_kmh >= 60: return 0.90
        return 0.44 + (speed_kmh - 10) * (0.46 / 50)

    def calculate_net_power(self, speed_kmh, sun_wm2, grad_pct, temp_c, wind_speed_mps=0):
        # 1. Kinematics
        v_car_ms = speed_kmh / 3.6
        
        # Effective air speed = Car Speed + Headwind
        v_air_ms = v_car_ms + wind_speed_mps 
        
        theta = np.arctan(grad_pct / 100)
        
        # 2. Resistive Forces
        # Temperature affects Rolling Resistance (Senior's Formula)
        # Hotter = Higher Resistance (Soft tires)
        crr = self.BASE_CRR * (1 + 0.01 * (temp_c - 25))
        
        f_rr = crr * self.MASS * self.G * np.cos(theta)
        f_grad = self.MASS * self.G * np.sin(theta)
        
        # Drag uses relative air speed (Car + Wind)
        f_drag = 0.5 * self.RHO_AIR * self.CD * self.AREA * (v_air_ms ** 2)
        
        f_total = f_rr + f_grad + f_drag
        
        # 3. Motor Power
        eff_motor = self.get_motor_efficiency(speed_kmh)
        if speed_kmh > 0:
            p_motor = (f_total * v_car_ms) / (eff_motor * 0.97)
        else:
            p_motor = 0
            
        # 4. Solar Input (Temperature affects Efficiency)
        # Hotter = Less Power (Silicon degradation)
        p_solar = sun_wm2 * self.SOLAR_AREA * self.SOLAR_EFF
        p_solar *= (1 - 0.004 * max(0, abs(temp_c - 25)))
        
        return p_motor - p_solar