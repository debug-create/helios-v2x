import streamlit as st
import pandas as pd
import time
import requests
from core.physics_engine import HeliosPhysics
from agents.strategy_agent import HeliosCopilot
from blockchain.energy_ledger import EnergyLedger

# --- PAGE CONFIG ---
st.set_page_config(page_title="HELIOS // V2X GRID", page_icon="⚡", layout="wide")

# --- CYBERPUNK STYLING ---
st.markdown("""
<style>
    /* Dark Theme & Neon Accents */
    .stApp {
        background: linear-gradient(to bottom right, #050505, #0a0a1a);
        color: #e0e0e0;
    }
    .stMetric {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid #333;
        padding: 15px;
        border-radius: 8px;
    }
    div[data-testid="stMetricValue"] {
        font-family: 'Courier New', monospace;
        font-size: 28px !important;
    }
    /* Button Styling */
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# --- INIT STATE ---
if 'ledger' not in st.session_state: st.session_state.ledger = EnergyLedger()
if 'physics' not in st.session_state: st.session_state.physics = HeliosPhysics()
if 'ai' not in st.session_state: st.session_state.ai = HeliosCopilot()
if 'auto_trade' not in st.session_state: st.session_state.auto_trade = False

# --- HELPER: LIVE WEATHER ---
def get_live_weather():
    # Panjim, Goa Coordinates
    url = "https://api.open-meteo.com/v1/forecast?latitude=15.49&longitude=73.82&current=temperature_2m,direct_normal_irradiance&timezone=auto"
    try:
        r = requests.get(url, timeout=2).json()
        current = r['current']
        # OpenMeteo can return None at night for solar, fix to 0
        sun_val = current.get('direct_normal_irradiance', 0)
        if sun_val is None: sun_val = 0
        return current['temperature_2m'], sun_val
    except:
        return 30, 800 # Fallback default

# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.title("⚡ HELIOS V2X")
    st.caption("Decentralized Solar Grid Swarm")
    
    st.markdown("---")
    st.subheader("📡 Sensor Input")
    
    data_mode = st.radio("Data Source", ["Simulation Mode", "Live (Goa Sensor)"], index=0)
    
    if data_mode == "Live (Goa Sensor)":
        live_temp, live_sun = get_live_weather()
        st.success(f"📍 CONNECTED: Panjim Station")
        st.metric("Live Temp", f"{live_temp}°C")
        st.metric("Live Solar", f"{live_sun} W/m²")
        
        # Lock sliders to live data
        sun_intensity = live_sun
        temp = live_temp
    else:
        sun_intensity = st.slider("Global Sun (W/m²)", 0, 1200, 950)
        temp = st.slider("Ambient Temp (°C)", 10, 45, 30)

    st.markdown("---")
    st.subheader("🤖 Swarm Strategy")
    if st.button("ACTIVATE AUTO-BALANCE", type="primary"):
        st.session_state.auto_trade = True

# --- MAIN DASHBOARD ---
st.markdown("## 🌐 SWARM STATUS: ACTIVE")

col1, col2 = st.columns(2)

# === CAR A (PROVIDER) ===
with col1:
    st.markdown("### 🚗 Node A (Stationary)")
    st.caption("Status: Parked / Generating")
    
    # Physics: 0 speed (Parked)
    power_a = st.session_state.physics.calculate_net_power(0, sun_intensity, 0, temp)
    surplus_power = abs(power_a) if power_a < 0 else 0
    
    c1, c2 = st.columns(2)
    c1.metric("Net Output", f"+{int(surplus_power)} W", delta="Feeding Grid")
    c2.metric("Battery", "98%", delta="Full")
    
    st.info(f"💰 Wallet: {st.session_state.ledger.wallets['Car_A (Provider)']} SUN")

# === CAR B (CONSUMER) ===
with col2:
    st.markdown("### 🚙 Node B (Mobile)")
    st.caption("Status: High Load / Uphill")
    
    # Physics: 65km/h, 5% Grade
    speed_b = 65
    grad_b = 5 
    power_b = st.session_state.physics.calculate_net_power(speed_b, sun_intensity, grad_b, temp)
    
    c1, c2 = st.columns(2)
    c1.metric("Power Draw", f"{int(power_b)} W", delta="-High Load", delta_color="inverse")
    c2.metric("Battery", "12%", delta="-Critical", delta_color="inverse")
    
    st.warning(f"💰 Wallet: {st.session_state.ledger.wallets['Car_B (Consumer)']} SUN")

# --- AI & TRADING LOGIC ---
st.markdown("---")

# 1. Check Trigger
if st.session_state.auto_trade:
    st.markdown("### ⚡ SWARM INTELLIGENCE AGENT")
    
    # Executing Logic
    if power_b > 500: # Only trade if B actually needs it
        with st.spinner("🤖 AI Negotiating Smart Contract..."):
            time.sleep(1) # Fake processing delay for dramatic effect
            
            # Execute Trade in Ledger
            trade_kw = 0.5
            success, msg = st.session_state.ledger.execute_trade(
                "Car_A (Provider)", "Car_B (Consumer)", trade_kw
            )
            
            if success:
                # Call Groq for Strategy
                strategy_msg = st.session_state.ai.get_voice_command(
                    speed_b, sun_intensity, grad_b, power_b
                )
                
                # Display Success UI
                st.success(f"✅ CONTRACT EXECUTED: {msg}")
                st.markdown(f"""
                <div style="background-color: rgba(0, 255, 128, 0.1); border-left: 5px solid #00ff80; padding: 15px; border-radius: 5px;">
                    <strong>🤖 HELIOS STRATEGY:</strong><br>
                    <span style="font-size: 1.2em; font-family: monospace;">"{strategy_msg}"</span>
                </div>
                """, unsafe_allow_html=True)
                
            else:
                st.error(f"❌ TRADE FAILED: {msg}")
    
    st.session_state.auto_trade = False # Reset trigger

# 2. Show Ledger History
st.subheader("🔗 Blockchain Ledger (Live)")
df_ledger = st.session_state.ledger.get_ledger()

if not df_ledger.empty:
    st.dataframe(
        df_ledger, 
        use_container_width=True,
        column_config={
            "Timestamp": "Time",
            "Seller": "From Node",
            "Buyer": "To Node",
            "Status": st.column_config.TextColumn("State", help="Contract Status")
        }
    )
else:
    st.markdown("*Listening for Swarm Transactions...*")