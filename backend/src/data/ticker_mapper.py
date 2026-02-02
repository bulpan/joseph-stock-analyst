import FinanceDataReader as fdr
import pandas as pd
from datetime import datetime, timedelta

class TickerMapper:
    _instance = None
    _stock_list_cache = None
    _cache_time = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(TickerMapper, cls).__new__(cls)
        return cls._instance

    def _ensure_cache(self):
        """Fetch and cache stock list if expired or empty"""
        if self._stock_list_cache is None or \
           (self._cache_time and datetime.now() - self._cache_time > timedelta(hours=24)):
            try:
                print("[TickerMapper] Fetching full KRX stock listing...")
                # Fetch KOSPI and KOSDAQ
                df_krx = fdr.StockListing('KRX')
                
                # Standardize columns: data usually has 'Code', 'Name', 'Market'
                # Ensure we have these columns
                if 'Code' in df_krx.columns and 'Name' in df_krx.columns:
                    self._stock_list_cache = df_krx[['Code', 'Name', 'Market']].to_dict('records')
                    self._cache_time = datetime.now()
                    print(f"[TickerMapper] Loaded {len(self._stock_list_cache)} stocks.")
                else:
                    print("[TickerMapper] Error: Unexpected columns in FDR data.")
                    if self._stock_list_cache is None: self._stock_list_cache = []
            except Exception as e:
                print(f"[TickerMapper] Error fetching stock list: {e}")
                # Fallback to empty list if completely failed and no cache
                if self._stock_list_cache is None:
                    self._stock_list_cache = []

    def search_by_name(self, query: str):
        """
        Search for stocks by name or code.
        Returns top 10 matches.
        """
        self._ensure_cache()
        
        if not query:
            return []
            
        query = query.strip().upper()
        results = []
        
        # 1. Exact Match (Code or Name)
        # Prioritize exact matches
        for item in self._stock_list_cache:
            if item["Code"] == query or item["Name"] == query:
                results.append(item)
        
        # 2. Partial Match (Name starts with)
        count = 0
        for item in self._stock_list_cache:
            if count >= 15: break
            if item in results: continue
            
            if item["Name"].startswith(query) or item["Code"].startswith(query):
                results.append(item)
                count += 1

        # 3. Partial Match (Contains)
        if len(results) < 5:
            for item in self._stock_list_cache:
                if count >= 20: break
                if item in results: continue
                
                if query in item["Name"]:
                    results.append(item)
                    count += 1
                
        # Format for frontend: backend uses 'code'/'name' lowercase in some places, 
        # but let's stick to standard keys and let frontend handle or standardize here.
        # The previous code used lowercase keys. Let's return lowercase keys for compatibility.
        formatted_results = []
        for r in results[:10]:
            formatted_results.append({
                "code": r["Code"],
                "name": r["Name"],
                "market": r.get("Market", "KRX")
            })

        return formatted_results

    def is_valid_ticker(self, ticker: str) -> bool:
        """Check if a ticker exists in the KRX list"""
        self._ensure_cache()
        for item in self._stock_list_cache:
            if item["Code"] == ticker:
                return True
        return False
        
    def get_stock_name(self, ticker: str) -> str:
        """Get Name by Ticker"""
        self._ensure_cache()
        for item in self._stock_list_cache:
            if item["Code"] == ticker:
                return item["Name"]
        return ticker # Fallback to ticker itself

