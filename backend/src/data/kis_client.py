import requests
import json
import os
from src.config import config

class KisClient:
    _token_cache = None

    def __init__(self):
        self.base_url = "https://openapi.koreainvestment.com:9443" # Real trading URL
        self.app_key = config.KIS_APP_KEY
        self.app_secret = config.KIS_APP_SECRET
        
        if KisClient._token_cache:
            self.token = KisClient._token_cache
        else:
            self.token = self._get_access_token()
            KisClient._token_cache = self.token

    def _get_access_token(self):
        """Fetch access token from KIS API"""
        url = f"{self.base_url}/oauth2/tokenP"
        headers = {"content-type": "application/json"}
        payload = {
            "grant_type": "client_credentials",
            "appkey": self.app_key,
            "appsecret": self.app_secret
        }
        res = requests.post(url, headers=headers, data=json.dumps(payload))
        if res.status_code == 200:
            return res.json()["access_token"]
        else:
            # If we hit the rate limit, we might receive an error.
            # But since we are inside __init__, raising here will be caught by Service.
            raise Exception(f"Failed to get KIS access token: {res.text}")

    def get_stock_price(self, ticker):
        """Get current price and day change info"""
        url = f"{self.base_url}/uapi/domestic-stock/v1/quotations/inquire-price"
        headers = {
            "Content-Type": "application/json",
            "authorization": f"Bearer {self.token}",
            "appkey": self.app_key,
            "appsecret": self.app_secret,
            "tr_id": "FHKST01010100"
        }
        params = {
            "fid_cond_mrkt_div_code": "J", # J for JST (Domestic)
            "fid_input_iscd": ticker
        }
        res = requests.get(url, headers=headers, params=params)
        if res.status_code == 200:
            return res.json()["output"]
        else:
            raise Exception(f"Failed to fetch stock price for {ticker}: {res.text}")

    def get_investor_trend(self, ticker):
        """Get investor trend (foreign/institution net buy)"""
        url = f"{self.base_url}/uapi/domestic-stock/v1/quotations/inquire-investor"
        headers = {
            "Content-Type": "application/json",
            "authorization": f"Bearer {self.token}",
            "appkey": self.app_key,
            "appsecret": self.app_secret,
            "tr_id": "FHKST01010900"
        }
        params = {
            "fid_cond_mrkt_div_code": "J",
            "fid_input_iscd": ticker
        }
        res = requests.get(url, headers=headers, params=params)
        if res.status_code == 200:
            return res.json()["output"]
        else:
            raise Exception(f"Failed to fetch investor trend for {ticker}: {res.text}")

if __name__ == "__main__":
    # Test
    try:
        client = KisClient()
        print("KIS Token acquired successfully.")
        # price = client.get_stock_price("005930")
        # print(f"Samsung Price: {price['stck_prpr']}")
    except Exception as e:
        print(f"KIS Client Error: {e}")
