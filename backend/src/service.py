from src.data.krx_client import KrxClient
from src.data.dart_client import DartClient
from src.data.kis_client import KisClient
from src.data.macro_client import MacroClient
from src.analysis.stability_analyzer import StabilityAnalyzer
from src.analysis.bottleneck_analyzer import BottleneckAnalyzer
from src.analysis.competitive_analyzer import CompetitiveAnalyzer
from src.analysis.macro_impact_analyzer import MacroImpactAnalyzer
from src.analysis.theme_analyzer import ThemeImpactAnalyzer
from src.analysis.rating_engine import RatingEngine
from src.analysis.technical_analyzer import TechnicalAnalyzer 
from src.analysis.sentiment_analyzer import SentimentAnalyzer 
from src.analysis.valuation_analyzer import ValuationAnalyzer # NEW
import traceback

class StockAnalysisService:
    def __init__(self):
        self.krx = KrxClient()
        self.dart = DartClient()
        self.macro = MacroClient()
        self.macro_impact = MacroImpactAnalyzer()
        self.theme_impact = ThemeImpactAnalyzer()
        self.technical = None 
        self.sentiment = SentimentAnalyzer() # NEW
        try:
            self.kis = KisClient() # KIS API Client
        except Exception as e:
            print(f"[Warning] KIS Client Init Failed (Running in Offline/Fallback Mode): {e}")
            self.kis = None

    def get_macro_status(self):
        return self.macro.get_macro_indicators()

    def analyze(self, ticker: str):
        # 0. Validate Ticker
        from src.data.ticker_mapper import TickerMapper
        mapper = TickerMapper()
        if not mapper.is_valid_ticker(ticker):
            # Allow "005930" etc. even if mapper load fails? No, mapper should handle it.
            # But let's be lenient if mapper is empty (network error).
            # If mapper loaded stocks, and ticker is not there => Error.
            if mapper._stock_list_cache and len(mapper._stock_list_cache) > 0:
                return {"error": f"Invalid Ticker: {ticker}. 종목을 찾을 수 없습니다."}

        try:
            # 1. Fetch Basic Info (Hybrid: Use KIS for Real-time Price if available)
            try:
                if self.kis:
                    kis_price_data = self.kis.get_stock_price(ticker)
                    kis_investor_data = self.kis.get_investor_trend(ticker)
                    
                    # Transform KIS data to match internal format
                    current_price = int(kis_price_data.get('stck_prpr', 0))
                    per = float(kis_price_data.get('per', 0))
                    pbr = float(kis_price_data.get('pbr', 0))
                    
                    print(f"[KIS API] Successfully fetched real-time data for {ticker}")
                else:
                    raise Exception("KIS Client not initialized")
            except Exception as e:
                print(f"[KIS API] Warning: {e}, falling back to KRX")
                current_price = 0
                kis_investor_data = None
            
            # Fallback/Primary data from KRX (Scraping)
            info = self.krx.get_stock_info(ticker)
            market_metrics = self.krx.get_market_metrics(ticker) # Historical fundamnetals
            
            # Override with KIS real-time data if valid
            if current_price > 0:
                market_metrics['per'] = per
                market_metrics['pbr'] = pbr
                
            # 2. Fetch Financials (Stability)
            fin_indicators = self.dart.get_stability_metrics(ticker)
            financial_data = {
                "debt_ratio": fin_indicators.get("debt_ratio", 999),
                "fcf_history": fin_indicators.get("fcf_history", [0, 0, 0]),
                "financial_trend": fin_indicators.get("financial_trend", []), 
                "revenue_growth": 5.0 
            }
            
            # 3. Fetch Market Metrics (Competitive)
            sector_data = self.krx.get_sector_comparison(ticker)
            
            # 4. Fetch Investor Trend (Bottleneck)
            # Use existing KRX logic for complex trend analysis (5 days)
            investor_data = self.krx.get_investor_data(ticker)
            
            # 5. Macro Analysis
            macro_impact_res = self.macro_impact.analyze_impact(ticker)
            
            # 6. Theme Analysis
            theme_res = self.theme_impact.analyze_themes(ticker)

            # 7. Technical Analysis
            # Fetch 120 days of price history for MA60 and RSI
            price_df = self.krx.get_price_data(ticker, days=120)
            technical_res = TechnicalAnalyzer(price_df).analyze()

            # 8. Sentiment Analysis
            company_name = info.get("name", ticker)
            sentiment_res = self.sentiment.analyze(ticker, company_name)

            # 9. NEW: Valuation Analysis
            # Need current price and metrics
            # We have 'current_price' from KIS or defaults.
            # We have 'market_metrics' (PER/PBR) and 'sector_data'.
            
            # Ensure we have price
            if current_price == 0 and info.get("price"):
                # Try to get price from info if KIS failed 
                try:
                    current_price = int(str(info.get("price")).replace(",",""))
                except:
                    pass

            valuation_res = ValuationAnalyzer().analyze(
                ticker, 
                current_price, 
                market_metrics, 
                sector_data
            )

            # Combine into data object
            data = {
                "ticker": ticker,
                "company_name": info.get("name", "Unknown"),
                "financial_data": financial_data,
                "market_data": {
                    "foreign_continuous_sell": investor_data.get("foreign_continuous_sell", False),
                    "volume_dry_up": investor_data.get("volume_dry_up", False)
                },
                "stock_metrics": {
                    "per": market_metrics.get("per", 0),
                    "pbr": market_metrics.get("pbr", 0),
                    "roe": market_metrics.get("roe", 0),
                    "is_market_leader": True if ticker == "005930" else False
                },
                "sector_avg": {
                    "avg_per": sector_data.get("avg_per", 15.0),
                    "avg_roe": sector_data.get("avg_roe", 10.0)
                }
            }

            # Engines
            stability_res = StabilityAnalyzer(data["financial_data"]).analyze()
            bottleneck_res = BottleneckAnalyzer(data["financial_data"], data["market_data"]).analyze()
            competitive_res = CompetitiveAnalyzer(data["stock_metrics"], data["sector_avg"]).analyze()
            rating_res = RatingEngine().calculate(stability_res, bottleneck_res, competitive_res, technical_res)

            return {
                "ticker": ticker,
                "company_name": data["company_name"],
                "rating": rating_res["rating"],
                "total_score": (stability_res["score"] * 0.4 + (100 - 0) * 0.3 + competitive_res["score"] * 0.3), # Simplified score calc
                "stability": stability_res,
                "bottleneck": bottleneck_res,
                "competitive": competitive_res,
                "macro_analysis": macro_impact_res,
                "theme_analysis": theme_res,
                "technical_analysis": technical_res,
                "sentiment_analysis": sentiment_res,
                "valuation_analysis": valuation_res, # NEW
                "summary": {
                    "action": rating_res["action"],
                    "level": stability_res["level"]
                },
                "stock_metrics": data["stock_metrics"],
                "financial_data": data["financial_data"],
                "sector_avg": data["sector_avg"],
                "sector_avg": data["sector_avg"],
                "raw_data": data,
                "price": technical_res.get("price") # Expose price at top level for Frontend
            }

        except Exception as e:
            traceback.print_exc()
            return {"error": str(e)}

    def get_mock_data(self, ticker):
         return {
            "ticker": ticker,
            "company_name": "삼성전자 (Mock)",
            "rating": "Buy",
            "total_score": 85.0,
            "stability": {"score": 90, "level": "매우 안정"},
            "bottleneck": {"risk_level": "낮음"},
            "competitive": {"rating": "강함"},
            "macro_analysis": {"summary": "Neutral", "details": []},
            "theme_analysis": {"summary": "AI/Semi", "top_themes": []},
            "summary": {"action": "매수"},
        }
