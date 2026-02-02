import argparse
import sys
from src.config import config
from src.data.krx_client import KrxClient
from src.data.dart_client import DartClient
from src.data.kis_client import KisClient
from src.analysis.stability_analyzer import StabilityAnalyzer
from src.analysis.bottleneck_analyzer import BottleneckAnalyzer
from src.analysis.competitive_analyzer import CompetitiveAnalyzer
from src.analysis.rating_engine import RatingEngine
from src.report.report_generator import ReportGenerator

def main():
    parser = argparse.ArgumentParser(description="셉 팀장님의 은퇴 자산을 위한 퀀트 투자 분석 도구")
    parser.add_argument("--ticker", required=True, help="분석할 종목 코드 (예: 005930)")
    parser.add_argument("--mock", action="store_true", help="데모용 모의 데이터 사용")
    parser.add_argument("--output", help="리포트 저장 경로 (기본값: reports/...)")
    
    args = parser.parse_args()
    ticker = args.ticker

    print(f"🚀 {ticker} 종목 분석을 시작합니다...")

    if args.mock:
        print("💡 모의 데이터 모드 진행 중")
        from analyze_stock import get_mock_data
        data = get_mock_data(ticker)
    else:
        try:
            print("🔍 실시간 데이터 수집 중...")
            krx = KrxClient()
            dart = DartClient()
            # KisClient is also available but krx is faster for most metrics in this setup
            
            # 1. Fetch Basic Info
            info = krx.get_stock_info(ticker)
            
            # 2. Fetch Financials (Stability)
            fin_indicators = dart.get_stability_metrics(ticker)
            financial_data = {
                "debt_ratio": fin_indicators.get("debt_ratio", 999),
                "fcf_history": fin_indicators.get("fcf_history", [0, 0, 0, 0]),
                "revenue_growth": 5.0 # Fallback growth
            }
            
            # 3. Fetch Market Metrics (Competitive)
            market_metrics = krx.get_market_metrics(ticker)
            sector_data = krx.get_sector_comparison(ticker)
            
            # 4. Fetch Investor Trend (Bottleneck)
            investor_data = krx.get_investor_data(ticker)
            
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
                    "roe": market_metrics.get("roe", 0),
                    "is_market_leader": True if ticker == "005930" else False
                },
                "sector_avg": {
                    "avg_per": sector_data.get("avg_per", 15.0),
                    "avg_roe": sector_data.get("avg_roe", 10.0)
                }
            }
        except Exception as e:
            import traceback
            print(f"⚠️ 데이터 수집 중 오류: {e}")
            traceback.print_exc()
            print("💡 모의 데이터로 전환하여 분석을 계속합니다.")
            from analyze_stock import get_mock_data
            data = get_mock_data(ticker)

    # 1. Stability Analysis
    stability_engine = StabilityAnalyzer(data["financial_data"])
    stability_res = stability_engine.analyze()

    # 2. Bottleneck Analysis
    bottleneck_engine = BottleneckAnalyzer(data["financial_data"], data["market_data"])
    bottleneck_res = bottleneck_engine.analyze()

    # 3. Competitive Analysis
    competitive_engine = CompetitiveAnalyzer(data["stock_metrics"], data["sector_avg"])
    competitive_res = competitive_engine.analyze()

    # 4. Final Rating
    rating_engine = RatingEngine()
    rating_res = rating_engine.calculate(stability_res, bottleneck_res, competitive_res)

    # 5. Report Generation
    reporter = ReportGenerator()
    markdown = reporter.generate(data, stability_res, bottleneck_res, competitive_res, rating_res)
    
    # Save Report
    report_path = reporter.save_report(markdown, ticker, args.output)

    print("-" * 50)
    print(f"✅ 분석 완료! ({data['company_name']})")
    print(f"📈 최종 등급: {rating_res['rating']}")
    print(f"📄 리포트 저장 위치: {report_path}")
    print("-" * 50)
    
    print("\n[한 줄 요약]")
    print(f"팀장님, 이 종목은 {stability_res['level']} 수준의 안정성과 {competitive_res['rating']} 경쟁력을 바탕으로 볼 때, 현재 {rating_res['action']}해야 하는 시점입니다.")

def get_mock_data(ticker):
    """Fallback data generator"""
    return {
        "ticker": ticker,
        "company_name": "삼성전자 (Mock Demo)",
        "financial_data": { "debt_ratio": 26.5, "fcf_history": [8500, 9200, -1200, 7800], "revenue_growth": 5.2 },
        "market_data": { "foreign_continuous_sell": False, "volume_dry_up": False },
        "stock_metrics": { "per": 12.5, "roe": 18.9, "is_market_leader": True },
        "sector_avg": { "avg_per": 15.2, "avg_roe": 12.5 }
    }

if __name__ == "__main__":
    main()
