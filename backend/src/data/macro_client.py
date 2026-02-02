import FinanceDataReader as fdr
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

class MacroClient:
    def __init__(self):
        self._cache = None
        self._last_fetch_time = None
        self._cache_duration = timedelta(hours=1)

    def get_macro_indicators(self):
        """
        Fetch key macro indicators with 1-hour caching:
        1. USD/KRW (Exchange Rate)
        2. WTI Oil Price
        3. US 10Y Treasury Yield
        """
        # Check Cache
        if self._cache and self._last_fetch_time:
            if datetime.now() - self._last_fetch_time < self._cache_duration:
                return self._cache

        results = {
            "usd_krw": {"value": 0, "change": 0, "status": "Stable"},
            "wti_oil": {"value": 0, "change": 0, "status": "Stable"},
            "us_treasury_10y": {"value": 0, "change": 0, "status": "Stable"}
        }

        try:
            # 1. USD/KRW
            # Code: 'USD/KRW'
            df = fdr.DataReader('USD/KRW', (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'))
            if not df.empty:
                latest = df.iloc[-1]
                prev = df.iloc[-2] if len(df) > 1 else latest
                
                val = float(np.nan_to_num(latest['Close']))
                change = float(np.nan_to_num(latest['Close'] - prev['Close']))
                
                status = "Stable"
                if val > 1350: status = "High (Export Benefit)"
                elif val < 1150: status = "Low (Import Benefit)"
                
                results["usd_krw"] = {"value": val, "change": change, "status": status}

            # 2. WTI Crude Oil
            # Code: 'CL=F' (Future) or similar. FDR often maps 'CL' to WTI.
            # Let's try 'CL=F' which is standard Yahoo ticker often used by FDR
            df = fdr.DataReader('CL=F', (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'))
            if not df.empty:
                latest = df.iloc[-1]
                prev = df.iloc[-2] if len(df) > 1 else latest
                
                val = float(np.nan_to_num(latest['Close']))
                change = float(np.nan_to_num(latest['Close'] - prev['Close']))
                
                status = "Stable"
                if val > 90: status = "High (Inflation Risk)"
                elif val < 60: status = "Low (Recession Risk)"
                
                results["wti_oil"] = {"value": val, "change": change, "status": status}
                
            # 3. US 10Y Treasury
            # Code: 'US10YT' or 'US10Y' depending on source. FDR supports FRED symbols usually.
            # 'US10YT' or 'DGS10' (FRED)
            # Let's try 'US10YT' which is common alias or 'DGS10'
            try:
                 df = fdr.DataReader('US10YT', (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'))
            except:
                 # Fallback to FRED code if available or skip
                 pass

            if not df.empty:
                latest = df.iloc[-1]
                prev = df.iloc[-2] if len(df) > 1 else latest
                
                val = float(np.nan_to_num(latest['Close']))
                change = float(np.nan_to_num(latest['Close'] - prev['Close']))
                
                status = "Stable"
                if val > 4.5: status = "High (Equity Pressure)"
                elif val < 2.0: status = "Low (Liquidity)"
                
                results["us_treasury_10y"] = {"value": val, "change": change, "status": status}

            # Update Cache
            self._cache = results
            self._last_fetch_time = datetime.now()
            print(f"Macro Data Updated at {self._last_fetch_time}")

        except Exception as e:
            print(f"Macro Data Error: {e}")
            # Use cached data if available even if expired on error
            if self._cache:
                return self._cache
        
        return results
