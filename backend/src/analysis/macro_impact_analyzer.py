import FinanceDataReader as fdr
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

class MacroImpactAnalyzer:
    def __init__(self):
        pass

    def analyze_impact(self, ticker: str):
        """
        Analyze the impact of macro factors (USD, Oil, Rate) on the stock
        based on historical correlation (Beta).
        """
        try:
            # 1. Define Period (Last 180 days)
            end = datetime.now()
            start = end - timedelta(days=180)
            
            s_date = start.strftime('%Y-%m-%d')
            e_date = end.strftime('%Y-%m-%d')
            
            # 2. Fetch Data (Batch or Sequential)
            # Stock
            stock_data = fdr.DataReader(ticker, s_date, e_date)['Close']
            if stock_data.empty: return {"error": "No Stock Data"}
            
            # Macro Indicators
            usd = fdr.DataReader('USD/KRW', s_date, e_date)['Close']
            try: oil = fdr.DataReader('CL=F', s_date, e_date)['Close']
            except: oil = pd.Series([0]*len(usd), index=usd.index) # Fallback
            
            try: us10y = fdr.DataReader('US10YT', s_date, e_date)['Close'] 
            except: 
                try: us10y = fdr.DataReader('DGS10', s_date, e_date, data_source='fred')['DGS10']
                except: us10y = pd.Series([0]*len(usd), index=usd.index)
            
            # 3. Merge & Align index
            # Forward fill to handle different trading days
            df = pd.DataFrame({
                'Stock': stock_data,
                'USD': usd,
                'Oil': oil,
                'Rate': us10y
            }).sort_index().fillna(method='ffill').dropna()
            
            if len(df) < 30: return {"error": "Insufficient Data"}

            # 4. Calculate Correlation
            # Use nan_to_num to handle constant data resulting in NaN
            corr_usd = float(np.nan_to_num(df['Stock'].corr(df['USD'])))
            corr_oil = float(np.nan_to_num(df['Stock'].corr(df['Oil'])))
            corr_rate = float(np.nan_to_num(df['Stock'].corr(df['Rate'])))
            
            # 5. Determine Current State vs Moving Average (Trend)
            # If current USD is higher than 120-day MA -> "High USD Env"
            # Using 6-month data, so maybe 60-day MA implies recent trend
            current_usd = df['USD'].iloc[-1]
            ma_usd = df['USD'].rolling(60).mean().iloc[-1]
            usd_trend = "High" if current_usd > ma_usd else "Low"
            
            current_oil = df['Oil'].iloc[-1]
            ma_oil = df['Oil'].rolling(60).mean().iloc[-1]
            oil_trend = "High" if current_oil > ma_oil else "Low"

            current_rate = df['Rate'].iloc[-1]
            ma_rate = df['Rate'].rolling(60).mean().iloc[-1]
            rate_trend = "High" if current_rate > ma_rate else "Low"
            
            print(f"[Macro Analysis] {ticker} Correlations: USD={corr_usd:.2f}, Oil={corr_oil:.2f}, Rate={corr_rate:.2f}")

            # 6. Interpret Impact
            results = []
            
            # Helper logic
            def get_impact(name, corr, trend, val):
                # Thresholds (Lowered to 0.15 to capture moderate sensitivity)
                threshold = 0.15
                if abs(corr) < threshold: return None 
                
                impact_type = "Neutral"
                score = 0
                
                # Positive Correlation: Like moves with Like
                if corr > threshold:
                    if trend == "High": 
                        impact_type = "Good" # Correlation +, Trend High (Value is up) => Stock up
                        score = 10
                        msg = f"{name} 상승 시 주가 상승 경향 (상관도 {corr:.2f}). 현재 {name} 높음."
                    else:
                        impact_type = "Bad" # Correlation +, Trend Low (Value is down) => Stock down
                        score = -10
                        msg = f"{name} 상승 시 주가 상승 경향 (상관도 {corr:.2f}). 허나 현재 {name} 낮음."
                
                # Negative Correlation: Moves Opposite
                elif corr < -threshold:
                    if trend == "High":
                        impact_type = "Bad" # Correlation -, Trend High => Stock down
                        score = -10
                        msg = f"{name} 상승 시 주가 하락 경향 (상관도 {corr:.2f}). 현재 {name} 높음(악재)."
                    else:
                        impact_type = "Good" # Correlation -, Trend Low => Stock up
                        score = 10
                        msg = f"{name} 상승 시 주가 하락 경향 (상관도 {corr:.2f}). 현재 {name} 낮음(호재)."
                        
                return {
                    "factor": name,
                    "correlation": round(corr, 2),
                    "trend_compared_to_avg": trend,
                    "current_value": round(val, 2),
                    "impact": impact_type,
                    "score_contribution": score,
                    "message": msg
                }

            # Gather Analysis
            usd_res = get_impact("Exchange Rate", corr_usd, usd_trend, current_usd)
            if usd_res: results.append(usd_res)
            
            oil_res = get_impact("Oil Price", corr_oil, oil_trend, current_oil)
            if oil_res: results.append(oil_res)
            
            rate_res = get_impact("Interest Rate", corr_rate, rate_trend, current_rate)
            if rate_res: results.append(rate_res)
            
            # Summary
            final_impact = "Neutral"
            total_score = sum(r['score_contribution'] for r in results)
            
            if total_score > 5: final_impact = "Positive (Tailwind)"
            elif total_score < -5: final_impact = "Negative (Headwind)"
            
            return {
                "summary": final_impact,
                "details": results,
                "correlations": {
                    "usd": round(corr_usd, 2),
                    "oil": round(corr_oil, 2),
                    "rate": round(corr_rate, 2)
                }
            }
            
        except Exception as e:
            print(f"Macro Impact Analysis Failed: {e}")
            return {"error": str(e)}
