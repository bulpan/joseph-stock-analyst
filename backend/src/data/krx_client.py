from pykrx import stock
import pandas as pd
from datetime import datetime, timedelta
import time

class KrxClient:
    def get_stock_info(self, ticker):
        """Get company name"""
        try:
            name = stock.get_market_ticker_name(ticker)
            if isinstance(name, pd.DataFrame):
                # Rare edge case where pykrx returns DF for some instruments
                if name.empty: return {"name": "Unknown"}
                name = str(name.iloc[0, 0])
            return {"name": str(name)}
        except:
            return {"name": "Unknown"}

    def _get_latest_business_day(self):
        """Find the most recent date with market data"""
        target_date = datetime.now()
        for _ in range(7):
            date_str = target_date.strftime("%Y%m%d")
            try:
                df = stock.get_market_ohlcv_by_date(date_str, date_str, "KOSPI")
                if not df.empty: return date_str
            except: pass
            target_date -= timedelta(days=1)
        return datetime.now().strftime("%Y%m%d")

    def get_price_data(self, ticker, days=120):
        try:
            end_date = self._get_latest_business_day()
            start_date = (datetime.strptime(end_date, "%Y%m%d") - timedelta(days=days*2)).strftime("%Y%m%d")
            df = stock.get_market_ohlcv_by_date(start_date, end_date, ticker)
            return df.tail(days)
        except:
            return pd.DataFrame()

    def get_investor_data(self, ticker, days=20):
        end_date = self._get_latest_business_day()
        start_date = (datetime.strptime(end_date, "%Y%m%d") - timedelta(days=days*2)).strftime("%Y%m%d")
        
        continuous_sell = False
        volume_dry_up = False
        
        try:
            # Try official name
            # Note: This function might not exist for some versions of pykrx or behave differently for ETFs
            if hasattr(stock, 'get_market_net_purchase_of_equities_by_ticker'):
                df = stock.get_market_net_purchase_of_equities_by_ticker(start_date, end_date, ticker)
                if not df.empty:
                    foreign_sell_count = (df['외국인'] < 0).sum()
                    continuous_sell = foreign_sell_count > (len(df) * 0.7)
                    avg_vol = df['거래량'].mean() if '거래량' in df.columns else 0
                    latest_vol = df['거래량'].iloc[-1] if '거래량' in df.columns else 0
                    volume_dry_up = latest_vol < (avg_vol * 0.5)
        except Exception as e:
            # Log only if crucial
            # print(f"Krx Investor Data Error: {e}") 
            pass

        return {
            "foreign_continuous_sell": continuous_sell,
            "volume_dry_up": volume_dry_up,
            "raw_data": {}
        }

    def get_market_metrics(self, ticker):
        date = self._get_latest_business_day()
        try:
            df = stock.get_market_fundamental(date, date, ticker)
            if not df.empty and 'PER' in df.columns:
                per = float(df['PER'].iloc[-1])
                pbr = float(df['PBR'].iloc[-1])
                return {"per": per, "pbr": pbr, "roe": (pbr / per * 100) if per > 0 else 0}
        except Exception as e:
            # print(f"Krx Metrics Error (Fundamental): {e}") # Suppress known noise
            pass

        try:
            # Fallback to general fundamental view
            df = stock.get_market_fundamental_by_ticker(date, market="ALL")
            if ticker in df.index:
                row = df.loc[ticker]
                per = float(row.get('PER', 0))
                pbr = float(row.get('PBR', 0))
                return {"per": per, "pbr": pbr, "roe": (pbr / per * 100) if per > 0 else 0}
        except Exception as e:
            print(f"Krx Metrics Error (ALL): {e}")
            
        return {"per": 10.0, "pbr": 1.0, "roe": 10.0} # Sensible defaults if all fail

    def get_sector_comparison(self, ticker):
        return {"avg_per": 15.0, "avg_roe": 10.0, "sector_name": "KOSPI General"}
