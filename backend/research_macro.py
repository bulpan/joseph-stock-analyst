import FinanceDataReader as fdr
import pandas as pd
from datetime import datetime, timedelta

def verify():
    end = datetime.now()
    start = end - timedelta(days=180) # 6 Months
    
    s_date = start.strftime('%Y-%m-%d')
    e_date = end.strftime('%Y-%m-%d')
    
    print(f"Fetching data from {s_date}...")
    
    # 1. Macro Indicators
    # USD/KRW
    usd = fdr.DataReader('USD/KRW', s_date, e_date)['Close']
    
    # WTI Oil (CL=F)
    try:
        oil = fdr.DataReader('CL=F', s_date, e_date)['Close']
    except:
        print("Oil fetch failed, using dummy data for structure")
        oil = usd * 0
    
    # 2. Stocks
    # Samsung Electronics (005930) - Representative Exporter
    sam = fdr.DataReader('005930', s_date, e_date)['Close']
    
    # Korean Air (003490) - Representative Importer (High Oil/Dollar Negative)
    air = fdr.DataReader('003490', s_date, e_date)['Close']
    
    # S-Oil (010950) - Refining (Oil Correlation Positive?)
    soil = fdr.DataReader('010950', s_date, e_date)['Close']

    # 3. Merge & Clean
    df = pd.DataFrame({
        'USD': usd, 
        'Oil': oil, 
        'Samsung': sam, 
        'KoreanAir': air, 
        'S-Oil': soil
    }).dropna()
    
    print(f"Data Points: {len(df)}")
    
    # 4. Correlation Analysis
    print("\n[Correlation Analysis Results]")
    print(f"Samsung vs USD:   {df['Samsung'].corr(df['USD']):.2f} (Expected: +)")
    print(f"KoreanAir vs USD: {df['KoreanAir'].corr(df['USD']):.2f} (Expected: -)")
    print("-" * 30)
    print(f"S-Oil vs Oil:     {df['S-Oil'].corr(df['Oil']):.2f} (Expected: +)")
    print(f"KoreanAir vs Oil: {df['KoreanAir'].corr(df['Oil']):.2f} (Expected: -)")

if __name__ == "__main__":
    verify()
