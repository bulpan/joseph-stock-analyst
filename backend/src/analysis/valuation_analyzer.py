import pandas as pd
import numpy as np

class ValuationAnalyzer:
    def __init__(self):
        pass

    def analyze(self, ticker, current_price, stock_metrics, sector_avg):
        """
        Calculate Fair Value based on PER and PBR multiples relative to Sector Average.
        
        Logic:
        1. Target Price (PER) = EPS * Sector Avg PER
        2. Target Price (PBR) = BPS * Sector Avg PBR
        3. Weighted Average (60% PER, 40% PBR)
        4. Apply Safety Margin (10% discount)
        """
        try:
            # 1. Extract Metrics
            try:
                per = float(stock_metrics.get('per', 0))
                pbr = float(stock_metrics.get('pbr', 0))
                # If PER/PBR are 0 or invalid, we can't calculate roughly.
                # Need EPS and BPS. 
                # EPS = Price / PER
                # BPS = Price / PBR
                if per > 0:
                    eps = current_price / per
                else:
                    eps = 0
                
                if pbr > 0:
                    bps = current_price / pbr
                else:
                    bps = 0

            except:
                return self._get_fallback_result(current_price, "Metric Parse Error")

            avg_per = float(sector_avg.get('avg_per', 15.0))
            avg_pbr = float(sector_avg.get('avg_roe', 1.0)) # Wait, avg_roe is not PBR. Need avg_pbr.
            # Assuming sector_avg might have avg_pbr, if not use default.
            # In service.py: "avg_per": sector_data.get("avg_per", 15.0), "avg_roe": ...
            # Need to ensure service.py passes PBR or we use a heuristic.
            
            # Let's enforce reasonable defaults if sector data is missing
            target_per = max(5, min(avg_per, 50)) # Cap extreme sector PER
            # Estimate target PBR roughly from ROE? PBR = ROE * PER is a rough identity but...
            # Let's assume a default Target PBR of 1.2 if missing.
            target_pbr = sector_avg.get('avg_pbr', 1.2)

            # 2. Calculate Targets
            target_price_per = eps * target_per
            target_price_pbr = bps * target_pbr
            
            # Handle cases where earnings are negative (EPS < 0)
            if eps <= 0:
                # Rely solely on PBR
                fair_value = target_price_pbr
                method = "PBR Only (Negative Earnings)"
            elif bps <= 0:
                 # Rare, but rely on PER
                fair_value = target_price_per
                method = "PER Only"
            else:
                # Weighted Average (Earnings are more important)
                fair_value = (target_price_per * 0.6) + (target_price_pbr * 0.4)
                method = "PER(60%) + PBR(40%)"

            # 3. Apply Safety Margin (10%)
            fair_value = fair_value * 0.9
            
            # 4. Upside Potential
            if current_price > 0:
                upside = ((fair_value - current_price) / current_price) * 100
            else:
                upside = 0

            # 5. Status
            if upside > 20: 
                status = "Undervalued (저평가)"
                color = "green"
            elif upside < -20: 
                status = "Overvalued (고평가)"
                color = "red"
            else: 
                status = "Fairly Valued (적정)"
                color = "gray"

            return {
                "current_price": int(current_price),
                "fair_value": int(fair_value),
                "upside": round(upside, 1),
                "status": status,
                "color": color,
                "details": {
                    "eps": int(eps),
                    "bps": int(bps),
                    "target_per": round(target_per, 1),
                    "target_pbr": round(target_pbr, 2),
                    "method": method
                }
            }

        except Exception as e:
            print(f"[Valuation] Error: {e}")
            return self._get_fallback_result(current_price, str(e))

    def _get_fallback_result(self, current_price, reason):
        return {
            "current_price": current_price,
            "fair_value": 0,
            "upside": 0,
            "status": "Unknown",
            "color": "gray",
            "details": {"error": reason}
        }
