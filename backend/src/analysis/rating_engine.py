class RatingEngine:
    def calculate(self, stability_res, bottleneck_res, competitive_res, technical_res=None):
        """
        Final score aggregation:
        - Stability: 40%
        - Risk (Bottleneck): 30% (inverted)
        - Competitive Edge: 30%
        
        Comprehensive Action Logic:
        Combines Total Score (Fundamentals) + Technical Signal (Timing)
        """
        stability_score = stability_res.get("score", 0)
        risk_score = bottleneck_res.get("risk_score", 0)
        edge_score = competitive_res.get("score", 0)

        # Invert risk score (0 risk = 100 points, 100 risk = 0 points)
        inverted_risk_score = max(0, 100 - risk_score)

        total_score = (
            stability_score * 0.4 +
            inverted_risk_score * 0.3 +
            edge_score * 0.3
        )

        # Default Rating (Fundamental Only)
        rating = "Hold (보유)"
        action = "관망"
        
        if total_score >= 85:
            rating = "Strong Buy (강력 매수)"
        elif total_score >= 70:
            rating = "Buy (매수)"
        elif total_score >= 50:
            rating = "Hold (보유)"
        else:
            rating = "Sell (매도/주의)"

        # --- Comprehensive Logic (Fundamental + Technical) ---
        rsi = technical_res.get("rsi", 50) if technical_res else 50
        
        # 1. Fantastic: High Score + Low RSI (Oversold)
        if total_score >= 75 and rsi <= 40:
             comprehensive_action = "지금이 아니면 놓칩니다! 강력 매수 (Strong Buy)"
             
        # 2. Good but Hot: High Score + High RSI (Overbought)
        elif total_score >= 70 and rsi >= 70:
             comprehensive_action = "우량주지만 과열 상태, 조정 시 담으세요 (Wait & Buy)"
             
        # 3. Good: High Score + Neutral RSI
        elif total_score >= 70:
             comprehensive_action = "믿고 모아가는 우량주 (Buy)"
             
        # 4. Ambiguous: Medium Score
        elif total_score >= 50:
             comprehensive_action = "아직은 애매합니다. 추세를 확인하세요 (Hold)"
             
        # 5. Bad: Low Score (regardless of technicals)
        else:
             comprehensive_action = "리스크가 높습니다. 매수 추천하지 않음 (Avoid)"

        return {
            "total_score": total_score,
            "rating": rating, # Legacy support
            "action": comprehensive_action # New Main Header text
        }
