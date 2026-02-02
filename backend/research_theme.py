import FinanceDataReader as fdr
import pandas as pd
from datetime import datetime, timedelta

def verify_theme_dna():
    # Target: Samsung Electronics (005930)
    target_ticker = "005930"
    target_name = "Samsung Elec"
    
    # Theme Leaders (The "Standard" for each theme)
    themes = {
        "AI/Semi": "000660", # SK Hynix
        "Battery": "373220", # LG Energy Solution
        "Defense": "012450", # Hanwha Aerospace
        "Nuclear": "034020", # Doosan Enerbility
        "Bio": "207940"      # Samsung Biologics
    }
    
    end = datetime.now()
    start = end - timedelta(days=90) # Last 3 months (Trends change fast)
    s_date = start.strftime('%Y-%m-%d')
    e_date = end.strftime('%Y-%m-%d')
    
    print(f"Analyzing Theme DNA for {target_name} ({s_date} ~ {e_date})...")
    
    # 1. Fetch Target
    target = fdr.DataReader(target_ticker, s_date, e_date)['Close']
    target.name = "Target"
    
    results = {}
    
    # 2. Fetch Leaders & Correlate
    for theme, ticker in themes.items():
        try:
            leader = fdr.DataReader(ticker, s_date, e_date)['Close']
            
            # Merge
            df = pd.concat([target, leader], axis=1).dropna()
            df.columns = ["Target", "Leader"]
            
            # Correlation
            corr = df["Target"].corr(df["Leader"])
            results[theme] = corr
            print(f" - vs {theme} (Leader {ticker}): {corr:.2f}")
            
        except Exception as e:
            print(f"Error fetching {theme}: {e}")

    # 3. Find Dominant DNA
    sorted_themes = sorted(results.items(), key=lambda x: x[1], reverse=True)
    best_theme, best_score = sorted_themes[0]
    
    print("\n[Conclusion]")
    print(f"This stock is most sensitive to [{best_theme}] Theme (Corr: {best_score:.2f})")
    if best_score < 0.3:
        print("-> It seems independent of major themes.")

if __name__ == "__main__":
    verify_theme_dna()
