class CompetitiveAnalyzer:
    def __init__(self, stock_metrics, sector_avg):
        self.stock = stock_metrics
        self.sector = sector_avg

    def analyze(self):
        advantages = []
        score = 0

        # 1. PER Advantage
        stock_per = self.stock.get("per", 999)
        sector_per = self.sector.get("avg_per", 20)
        if stock_per < sector_per * 0.7:
            advantages.append(f"업종 평균({sector_per}) 대비 낮은 PER({stock_per})로 밸류에이션 매력 존재")
            score += 40
        
        # 2. ROE Advantage
        stock_roe = self.stock.get("roe", 0)
        sector_roe = self.sector.get("avg_roe", 10)
        if stock_roe > sector_roe * 1.5:
            advantages.append(f"업종 평균({sector_roe}%)을 압도하는 ROE({stock_roe}%)로 높은 자본 효율성 보유")
            score += 40
        
        # 3. Growth Edge
        if self.stock.get("is_market_leader", False):
            advantages.append("해당 업종 내 시장 점유율 및 기술력 우위 (아키텍처적 강점)")
            score += 20

        rating = "강함" if score >= 60 else "보통" if score >= 30 else "약함"

        return {
            "advantages": advantages,
            "edge_count": len(advantages),
            "score": score,
            "rating": rating
        }
