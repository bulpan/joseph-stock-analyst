from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.sql import func
from database import Base

class AnalysisReport(Base):
    __tablename__ = "analysis_reports"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String, index=True)
    company_name = Column(String)
    rating = Column(String)
    total_score = Column(Float)
    
    # Store full analysis result as JSON
    data = Column(JSON)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
