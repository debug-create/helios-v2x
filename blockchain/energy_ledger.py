import time
import pandas as pd

class EnergyLedger:
    def __init__(self):
        # Initial balances (Token Name: SUNcoin)
        self.wallets = {
            "Car_A (Provider)": 100.0,
            "Car_B (Consumer)": 50.0
        }
        self.transactions = []

    def execute_trade(self, seller, buyer, energy_kw, rate=0.5):
        """
        Simulates a peer-to-peer energy trade.
        """
        cost = energy_kw * rate
        
        if self.wallets[buyer] >= cost:
            # Transfer Tokens
            self.wallets[buyer] -= cost
            self.wallets[seller] += cost
            
            # Record Transaction
            tx = {
                "Timestamp": time.strftime("%H:%M:%S"),
                "Seller": seller,
                "Buyer": buyer,
                "Energy_kW": round(energy_kw, 2),
                "Cost_SUN": round(cost, 2),
                "Status": "CONFIRMED ✅"
            }
            self.transactions.append(tx)
            return True, f"Trade Successful: {energy_kw}kW for {cost} SUN"
        else:
            return False, "❌ Transaction Failed: Insufficient Funds"

    def get_ledger(self):
        return pd.DataFrame(self.transactions)