import pandas as pd
import numpy as np

class TechnicalAnalyzer:
    def __init__(self, price_df):
        self.df = price_df

    def analyze(self):
        """
        Calculate Technical Indicators:
        1. RSI (14-day)
        2. Moving Averages (20, 60)
        3. Golden Cross / Death Cross Check
        """
        if self.df is None or self.df.empty or len(self.df) < 60:
            return {
                "rsi": 50.0,
                "signal": "Neutral", 
                "trend": "Unknown",
                "risk_level": "N/A"
            }

        # Ensure we work on a copy and sorted by date
        df = self.df.sort_index().copy()

        # Rename Korean columns from pykrx if present
        rename_map = {
            '종가': 'Close',
            '시가': 'Open',
            '고가': 'High',
            '저가': 'Low',
            '거래량': 'Volume'
        }
        df = df.rename(columns=rename_map)
        
        # Check if 'Close' exists after rename
        if 'Close' not in df.columns:
            return {
                "rsi": 50.0,
                "signal": "Error (Missing Data)", 
                "trend": "Unknown",
                "risk_level": "N/A"
            }
        
        # --- 1. RSI Calculation (14-day) ---
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        current_rsi = df['RSI'].iloc[-1]
        
        # Handle NaN/Inf in RSI
        if np.isnan(current_rsi) or np.isinf(current_rsi): 
            current_rsi = 50.0

        # --- 2. Moving Averages (MA) ---
        df['MA20'] = df['Close'].rolling(window=20).mean()
        df['MA60'] = df['Close'].rolling(window=60).mean()
        
        current_ma20 = df['MA20'].iloc[-1]
        current_ma60 = df['MA60'].iloc[-1]

        # --- 3. MACD Calculation ---
        # MACD Line = 12-day EMA - 26-day EMA
        # Signal Line = 9-day EMA of MACD Line
        exp12 = df['Close'].ewm(span=12, adjust=False).mean()
        exp26 = df['Close'].ewm(span=26, adjust=False).mean()
        macd_line = exp12 - exp26
        signal_line = macd_line.ewm(span=9, adjust=False).mean()
        
        current_macd = macd_line.iloc[-1]
        current_signal = signal_line.iloc[-1]

        # --- 4. Bollinger Bands Calculation ---
        # Middle Band = 20-day SMA (already MA20)
        # Upper/Lower Band = MA20 +/- (2 * Std Dev)
        std_dev = df['Close'].rolling(window=20).std()
        upper_band = df['MA20'] + (std_dev * 2)
        lower_band = df['MA20'] - (std_dev * 2)

        current_upper = upper_band.iloc[-1]
        current_lower = lower_band.iloc[-1]
        current_price = df['Close'].iloc[-1]
        current_volume = df['Volume'].iloc[-1]

        # --- 6. Stochastic Oscillator (Slow) ---
        # Fast %K = ((Close - MinLow) / (MaxHigh - MinLow)) * 100
        # Slow %K = SMA(Fast %K, 3)
        # Slow %D = SMA(Slow %K, 3)
        low_min = df['Low'].rolling(window=14).min()
        high_max = df['High'].rolling(window=14).max()
        
        fast_k = ((df['Close'] - low_min) / (high_max - low_min)) * 100
        slow_k = fast_k.rolling(window=3).mean()
        slow_d = slow_k.rolling(window=3).mean()
        
        current_slow_k = slow_k.iloc[-1]
        current_slow_d = slow_d.iloc[-1]

        # --- 7. MFI (Money Flow Index) ---
        # Typical Price = (High + Low + Close) / 3
        # Money Flow = Typical Price * Volume
        # Positive Flow: Current TP > Previous TP
        # Negative Flow: Current TP < Previous TP
        # MFI = 100 - (100 / (1 + Money Ratio))
        tp = (df['High'] + df['Low'] + df['Close']) / 3
        rmf = tp * df['Volume']
        
        pos_flow = pd.Series(0.0, index=df.index)
        neg_flow = pd.Series(0.0, index=df.index)
        
        # Determine flows
        pos_flow[tp > tp.shift(1)] = rmf[tp > tp.shift(1)]
        neg_flow[tp < tp.shift(1)] = rmf[tp < tp.shift(1)]
        
        # 14-day Sum
        pos_mf = pos_flow.rolling(window=14).sum()
        neg_mf = neg_flow.rolling(window=14).sum()
        
        mfi = 100 - (100 / (1 + (pos_mf / neg_mf)))
        current_mfi = mfi.iloc[-1]
        if np.isnan(current_mfi): current_mfi = 50.0

        # --- 8. Comprehensive Signal & Confidence ---
        signal = "Neutral (중립)"
        action = "특별한 신호 없음, 관망"
        color = "gray" 
        
        # Scoring System (Total 5 Points Max)
        # +1 for Bullish, -1 for Bearish
        scores = {
            "rsi": 0, "macd": 0, "bollinger": 0, "stochastic": 0, "mfi": 0
        }
        
        # 1. RSI (Weight: 1.0)
        if current_rsi < 30: scores["rsi"] = 1
        elif current_rsi > 70: scores["rsi"] = -1
        
        # 2. MACD (Weight: 1.0)
        if current_macd > current_signal: scores["macd"] = 1
        else: scores["macd"] = -1

        # 3. Bollinger (Weight: 1.0) - Reversal Logic
        bb_status = "Normal"
        if current_price <= current_lower * 1.02: 
            scores["bollinger"] = 1
            bb_status = "Oversold (밴드 하단 터치)"
        elif current_price >= current_upper * 0.98: 
            scores["bollinger"] = -1
            bb_status = "Overbought (밴드 상단 터치)"

        # 4. Stochastic (Weight: 0.5) - Sensitive
        if current_slow_k < 20: scores["stochastic"] = 1
        elif current_slow_k > 80: scores["stochastic"] = -1
        
        # 5. MFI (Weight: 1.0) - Confirmation
        if current_mfi < 20: scores["mfi"] = 1
        elif current_mfi > 80: scores["mfi"] = -1
        
        # Calculate Total Score
        total_score = sum(scores.values())
        
        # Calculate Confidence (Agreement Count)
        # How many indicators agree with the directional signal?
        bull_count = sum(1 for v in scores.values() if v > 0)
        bear_count = sum(1 for v in scores.values() if v < 0)
        
        direction = "Bullish" if total_score > 0 else "Bearish" if total_score < 0 else "Neutral"
        confidence_score = bull_count if direction == "Bullish" else bear_count
        confidence_max = 5
        
        # --- Define Trend for Context ---
        trend = "상승 추세 (정배열)" if current_ma20 > current_ma60 else "하락 추세 (역배열)"

        # Final Verdict Logic
        if total_score >= 3:
            signal = "Strong Buy (강력 매수)"
            color = "green"
            if trend.startswith("상승"):
                action = f"상승장 속 {confidence_score}개 지표가 매수 신호를 보냅니다! 적극 매수 기회."
            else:
                action = f"하락장이나 기술적 바닥 징후가 뚜렷합니다 ({confidence_score}/5 지표). 단기 반등 기대."

        elif total_score >= 1:
            signal = "Buy (매수 우위)"
            color = "blue"
            if trend.startswith("상승"):
                action = "상승 추세 유지 중. 매수 관점 유효."
            else:
                action = "반등 시도가 감지되나 아직 추세는 하락입니다. 분할 매수."

        elif total_score <= -3:
            signal = "Strong Sell (강력 매도)"
            color = "red"
            if trend.startswith("상승"):
                action = f"상승 중이나 {confidence_score}개 지표가 과열을 경고합니다. 차익 실현 권장."
            else:
                action = "하락 가속화 경고! 절대 매수 금지, 현금 확보 필수."

        elif total_score <= -1:
            signal = "Sell (매도 우위)"
            color = "orange"
            action = "매도 압력이 우세합니다. 리스크 관리에 집중하세요."
        
        else:
            action = "뚜렷한 방향성이 없습니다. 관망하며 추세를 지켜보세요."

        return {
            "rsi": round(current_rsi, 1),
            "ma20": int(current_ma20) if not np.isnan(current_ma20) else 0,
            "ma60": int(current_ma60) if not np.isnan(current_ma60) else 0,
            "macd": {
                "macd": round(current_macd, 1),
                "signal": round(current_signal, 1),
                "status": "Bullish" if current_macd > current_signal else "Bearish"
            },
            "bollinger": {
                "upper": int(current_upper) if not np.isnan(current_upper) else 0,
                "lower": int(current_lower) if not np.isnan(current_lower) else 0,
                "status": bb_status
            },
            "stochastic": {
                "k": round(current_slow_k, 1) if not np.isnan(current_slow_k) else 50,
                "d": round(current_slow_d, 1) if not np.isnan(current_slow_d) else 50
            },
            "mfi": round(current_mfi, 1),
            "summary": {
                "score": total_score,
                "confidence": f"{confidence_score}/{confidence_max}",
                "scores": scores # Detailed Breakdown
            },
            "signal": signal,
            "action": action,
            "trend": trend,
            "color": color,
            "price": {
                "current": int(current_price),
                "change": int(df['Close'].diff().iloc[-1]) if len(df) > 1 else 0,
                "change_rate": round((df['Close'].pct_change().iloc[-1] * 100), 2) if len(df) > 1 else 0.0
            }
        }
