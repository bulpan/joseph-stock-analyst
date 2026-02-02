import requests
import pandas as pd
from src.config import config

class DartClient:
    def __init__(self):
        self.api_key = config.DART_API_KEY
        self.base_url = "https://opendart.fss.or.kr/api"
        self._corp_codes = {
            "005930": "00126380", # 삼성전자
            "000660": "00164779", # SK하이닉스
            "035720": "00258831", # 카카오
            "035420": "00266961", # NAVER
        }

    def get_financial_indicators(self, ticker, year='2024', reprt_code='11011'):
        corp_code = self._get_corp_code(ticker)
        if not corp_code: return []
        
        url = f"{self.base_url}/fnlttSinglAcnt.json"
        params = {"crtfc_key": self.api_key, "corp_code": corp_code, "bsns_year": year, "reprt_code": reprt_code}
        try:
            res = requests.get(url, params=params)
            data = res.json()
            if data.get('status') == '000':
                return data['list']
        except: pass
        return []

    def _get_corp_code(self, ticker):
        if ticker in self._corp_codes: return self._corp_codes[ticker]
        try:
            import dart_fss as dart
            dart.set_api_key(api_key=self.api_key)
            corp = dart.get_corp_list().find_by_stock_code(ticker)
            if corp:
                self._corp_codes[ticker] = corp.corp_code
                return corp.corp_code
        except: pass
        return ""

    def get_stability_metrics(self, ticker):
        from datetime import datetime
        current_year = datetime.now().year
        
        # Smart Backfill: Try to find latest 3 years of data
        # Start from current_year - 1 (e.g., 2025) and go back
        target_years_count = 3
        collected_data = []
        
        # Check up to 5 years back to find 3 valid reports
        check_years = [str(current_year - i) for i in range(1, 6)] 
        
        for y in check_years:
            if len(collected_data) >= target_years_count: break
            
            accounts = self.get_financial_indicators(ticker, y)
            if not accounts: continue # No report for this year, skip
            
            data_point = {"year": y, "total_debt": 0, "total_equity": 0, "net_income": 0}
            
            for item in accounts:
                nm = item['account_nm']
                try:
                    amt_str = item['thstrm_amount'].replace(',', '') if item['thstrm_amount'] else '0'
                    amt = int(float(amt_str))
                except:
                    amt = 0
                
                if '부채총계' in nm: data_point['total_debt'] = amt
                elif '자본총계' in nm: data_point['total_equity'] = amt
                elif '당기순이익' in nm: data_point['net_income'] = amt
            
            collected_data.append(data_point)
            
        # If we failed to find any data (rare), fallback to empty
        if not collected_data:
             return {"debt_ratio": 999, "fcf_history": [], "financial_trend": []}

        # Calculate Debt Ratio from latest available year (first in collected_data)
        latest = collected_data[0]
        results = {"total_debt": latest['total_debt'], "total_equity": latest['total_equity']}
        
        if results['total_equity'] > 0:
            results['debt_ratio'] = (results['total_debt'] / results['total_equity']) * 100
        else:
            results['debt_ratio'] = 999
            
        # Sort chronologically for the chart [Oldest -> Newest]
        # collected_data is [Newest -> Oldest], so reverse it
        chronological_data = sorted(collected_data, key=lambda x: x['year'])
        
        # Legacy support: just values
        results['fcf_history'] = [d['net_income'] for d in chronological_data]
        
        # New support: Structured data for detailed chart labels
        results['financial_trend'] = [
            {"year": d['year'], "net_income": d['net_income']} for d in chronological_data
        ]
        
        return results
        
        if results['total_equity'] > 0:
            results['debt_ratio'] = (results['total_debt'] / results['total_equity']) * 100
        else:
            results['debt_ratio'] = 999
            
        return results
