class BottleneckAnalyzer:
    def __init__(self, financial_data, market_data):
        self.fin_data = financial_data
        self.mkt_data = market_data

    def analyze(self):
        bottlenecks = []
        risk_score = 0

        # 1. Financial Bottlenecks
        rev_growth = self.fin_data.get("revenue_growth", 0)
        if rev_growth < 0:
            bottlenecks.append({"type": "재무", "issue": "매출 역성장", "impact": "성장 동력 부재"})
            risk_score += 30
        
        # 2. Market Bottlenecks (Supply/Demand)
        # Expecting market_data: {"foreign_net_buy": bool_or_int, "volume_trend": str}
        if self.mkt_data.get("foreign_continuous_sell", False):
            bottlenecks.append({"type": "수급", "issue": "외국인 지속 매도", "impact": "주가 상승 압력 저하"})
            risk_score += 30

        if self.mkt_data.get("volume_dry_up", False):
            bottlenecks.append({"type": "수급", "issue": "거래량 급감 (O 거래량)", "impact": "시장 소외 가능성"})
            risk_score += 20

        risk_level = "낮음"
        if risk_score >= 60: risk_level = "높음"
        elif risk_score >= 30: risk_level = "중간"

        return {
            "critical_issues": bottlenecks,
            "risk_score": risk_score,
            "risk_level": risk_level
        }
