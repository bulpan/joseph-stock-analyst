class StabilityAnalyzer:
    def __init__(self, financial_data):
        self.data = financial_data
        # Expecting data format:
        # {
        #   "debt_ratio": float,
        #   "fcf_history": [float, float, float, float]  # Last 4 quarters
        # }

    def analyze(self):
        debt_ratio = self.data.get("debt_ratio", 999)
        fcf_history = self.data.get("fcf_history", [])
        
        score = 0
        reasons = []

        # 1. Debt Ratio Evaluation (Max 50)
        if debt_ratio < 50:
            score += 50
            reasons.append(f"부채비율({debt_ratio:.1f}%)이 매우 낮아 재무 구조가 극도로 탄탄합니다.")
        elif debt_ratio < 100:
            score += 40
            reasons.append(f"부채비율({debt_ratio:.1f}%)이 100% 미만으로 안정권입니다.")
        elif debt_ratio < 150:
            score += 20
            reasons.append(f"부채비율({debt_ratio:.1f}%)이 다소 높으나 관리 가능한 수준입니다.")
        else:
            reasons.append(f"부채비율({debt_ratio:.1f}%)이 높아 재무 리스크 관리가 필요합니다.")

        # 2. FCF Evaluation (Max 50)
        if not fcf_history:
            reasons.append("FCF 데이터가 부족하여 현금흐름 분석이 제한적입니다.")
        else:
            positive_fcf_count = sum(1 for x in fcf_history if x > 0)
            if positive_fcf_count == len(fcf_history):
                score += 50
                reasons.append("4분기 연속 플러스(+) FCF를 기록하여 '임금 생성 능력'이 우수합니다.")
            elif positive_fcf_count >= 2:
                score += 30
                reasons.append(f"최근 4분기 중 {positive_fcf_count}분기 동안 플러스 FCF를 기록했습니다.")
            else:
                reasons.append("현금 유출이 잦아 잉여현금흐름 개선이 필요합니다.")

        # Determine Level
        if score >= 80:
            level = "매우 안정 (Rock Solid)"
        elif score >= 50:
            level = "안정 (Green)"
        else:
            level = "주의 (Yellow/Red)"

        return {
            "score": score,
            "level": level,
            "reasons": reasons
        }
