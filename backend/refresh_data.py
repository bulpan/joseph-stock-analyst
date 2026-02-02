from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from models import AnalysisReport
from src.service import StockAnalysisService
import datetime
import sys
import os

# Tickers to refresh (Major Korean Stocks)
tickers = [
    "005930", # Samsung Electronics
    "000660", # SK Hynix
    "035420", # NAVER
    "035720", # Kakao
    "005380"  # Hyundai Motor
]

def refresh_data():
    db = SessionLocal()
    service = StockAnalysisService()
    
    print("Starting data refresh for major stocks...")
    
    for ticker in tickers:
        try:
            print(f"Analyzing {ticker}...")
            result = service.analyze(ticker)
            
            if "error" in result:
                print(f"Error analyzing {ticker}: {result['error']}")
                continue
                
            # Create DB Record
            report = AnalysisReport(
                ticker=ticker,
                company_name=result["company_name"],
                rating=result["rating"],
                total_score=result.get("total_score", 0),
                data=result
            )
            db.add(report)
            db.commit()
            print(f"Saved fresh report for {ticker} ({result['company_name']})")
            
            # Verify Price Data
            if "price" in result:
                print(f"  -> Price Info: {result['price']}")
            else:
                print(f"  -> WARNING: No price info found!")
            
        except Exception as e:
            print(f"Failed to refresh {ticker}: {e}")
            
    db.close()
    print("Refresh complete.")

if __name__ == "__main__":
    refresh_data()
