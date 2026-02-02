from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import get_db, Base, engine
from models import AnalysisReport
from pydantic import BaseModel
from typing import List, Optional
import sys
import os

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Stock Analysis API")

# CORS Setup
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalysisRequest(BaseModel):
    ticker: str

@app.get("/")
def read_root():
    return {"message": "Stock Analysis API is running 🚀"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

from src.service import StockAnalysisService
from src.data.ticker_mapper import TickerMapper

@app.get("/api/search")
def search_stocks(q: str):
    mapper = TickerMapper()
    return mapper.search_by_name(q)

# We will add analysis endpoints here
@app.get("/api/analyze/{ticker}")
def analyze_stock(ticker: str, force_refresh: bool = False, db: Session = Depends(get_db)):
    # Check if we have a recent report from today
    from datetime import datetime, timedelta
    today = datetime.now().date()
    existing = db.query(AnalysisReport).filter(AnalysisReport.ticker == ticker).order_by(AnalysisReport.created_at.desc()).first()
    
    if not force_refresh and existing and existing.created_at.date() == today:
        print(f"Using cached report for {ticker}")
        return existing.data

    service = StockAnalysisService()
    result = service.analyze(ticker)
    
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])

    # Save to DB
    report = AnalysisReport(
        ticker=ticker,
        company_name=result["company_name"],
        rating=result["rating"],
        total_score=result.get("total_score", 0),
        data=result
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    
    return result

@app.get("/api/reports")
def list_reports(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    # Get all reports, then filter in Python for simplicity (since volume is low)
    # For production with millions of rows, use a proper SQL subquery.
    all_reports = db.query(AnalysisReport).order_by(AnalysisReport.created_at.desc()).all()
    
    unique_reports = {}
    for r in all_reports:
        if r.ticker not in unique_reports:
            unique_reports[r.ticker] = r
    
    # Return as list, sorted by created_at (most recent first)
    unique_list = list(unique_reports.values())
    
    # Pagination
    return unique_list[skip : skip + limit]

@app.get("/api/macro")
def get_macro_data():
    service = StockAnalysisService()
    return service.get_macro_status()
