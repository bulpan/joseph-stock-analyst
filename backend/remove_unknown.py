from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import AnalysisReport

def remove_unknown():
    db = SessionLocal()
    try:
        # potential "Unknown" variations
        targets = ["Unknown", "Unknown Ticker"]
        
        # 1. Delete by Company Name
        deleted_count = 0
        reports = db.query(AnalysisReport).filter(AnalysisReport.company_name.in_(targets)).all()
        for r in reports:
            db.delete(r)
            deleted_count += 1
            print(f"Deleted Report: ID={r.id}, Ticker={r.ticker}, Name={r.company_name}")
            
        # 2. Delete by Ticker (if any)
        reports_ticker = db.query(AnalysisReport).filter(AnalysisReport.ticker.in_(targets)).all()
        for r in reports_ticker:
            db.delete(r)
            deleted_count += 1
            print(f"Deleted Report: ID={r.id}, Ticker={r.ticker}, Name={r.company_name}")

        db.commit()
        if deleted_count == 0:
            print("No 'Unknown' reports found.")
        else:
            print(f"Successfully deleted {deleted_count} 'Unknown' reports.")
            
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    remove_unknown()
