import pandas as pd
from datetime import datetime, timedelta
import traceback
import re

class SentimentAnalyzer:
    def __init__(self):
        # Keywords for simple scoring
        self.positive_keywords = [
            "수주", "계약", "급등", "상승", "최고", "호재", "성장", "개선", "확대", 
            "영업이익", "흑자", "성공", "돌파", "기대", "유망", "매수", "목표가 상향", "서프라이즈"
        ]
        self.negative_keywords = [
            "하락", "급락", "손실", "적자", "우려", "둔화", "감소", "매도", "축소", 
            "불확실", "미달", "쇼크", "약세", "붕괴", "무산", "지연", "악재"
        ]

    def analyze(self, ticker, company_name=None):
        """
        Analyze news sentiment using Google News RSS.
        """
        try:
            import requests
            from bs4 import BeautifulSoup
            
            # Use company name if available, else ticker (but ticker alone is bad for news search)
            query = company_name if company_name else ticker
            url = f"https://news.google.com/rss/search?q={query}&hl=ko&gl=KR&ceid=KR:ko"
            
            try:
                res = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=5)
                soup = BeautifulSoup(res.content, 'xml')
                items = soup.find_all('item')
            except Exception as e:
                print(f"[Sentiment] RSS fetch failed: {e}")
                return self._get_fallback_result("Network Error")

            if not items:
                return self._get_fallback_result("No News Found")
            
            headlines = [item.title.text for item in items[:15]] # Get top 15
            
            # 2. Score Headlines
            recent_headlines = headlines[:10] 
            score = 0
            details = []
            
            pos_count = 0
            neg_count = 0

            for title in recent_headlines:
                p_match = any(k in title for k in self.positive_keywords)
                n_match = any(k in title for k in self.negative_keywords)
                
                s_type = "Neutral"
                if p_match: 
                    score += 10
                    pos_count += 1
                    s_type = "Positive"
                if n_match: 
                    score -= 10
                    neg_count += 1
                    s_type = "Negative"
                
                details.append({
                    "title": title,
                    "sentiment": s_type
                })

            # 3. Finalize
            # Base 50, range 0~100
            final_score = min(100, max(0, 50 + score)) 
            
            mood = "Neutral (중립)"
            if final_score >= 65: mood = "Optimistic (호재 우위)"
            elif final_score <= 35: mood = "Fearful (악재 우위)"

            summary = f"최근 뉴스 분석: 호재 {pos_count}건, 악재 {neg_count}건"

            return {
                "score": final_score,
                "mood": mood,
                "summary": summary,
                "headlines": details, 
                "error": None
            }

        except Exception as e:
            traceback.print_exc()
            return self._get_fallback_result(str(e))

    def _get_fallback_result(self, reason):
        return {
            "score": 50,
            "mood": "Neutral (정보 없음)",
            "summary": f"뉴스 데이터 분석 불가 ({reason})",
            "headlines": [],
            "error": reason
        }
