from datetime import datetime

class ReportGenerator:
    def generate(self, data, stability, bottlenecks, competitive, rating):
        company_name = data.get("company_name", "Unknown")
        ticker = data.get("ticker", "000000")
        date_str = datetime.now().strftime("%Y-%m-%d")

        # Formatting sub-lists
        bottleneck_list = "\n".join([f"- [{b['type']}] {b['issue']} ({b['impact']})" for b in bottlenecks['bottlenecks']]) or "- 탐지된 주요 병목 리스크 없음"
        advantages_list = "\n".join([f"- {a}" for a in competitive['advantages']]) or "- 두드러지는 차별적 강점 미비"
        reasons_list = "\n".join([f"- {r}" for r in stability['reasons'][:3]]) # Take top 3 reasons

        markdown = f"""# 📊 퀀트 투자 분석 리포트
**종목:** {company_name} ({ticker})
**분석일:** {date_str}
**분석가:** 시니어 퀀트 (셉 팀장님 은퇴 자산 관리 전용)

---

## 1️⃣ [시스템 안정성] 런타임 체크
- **안정성 점수:** {stability['score']} / 100
- **안정성 등급:** {stability['level']}
- **핵심 진단:**
{reasons_list}

## 2️⃣ [병목 구간] 리스크 디버깅
- **리스크 레벨:** {bottlenecks['risk_level']} (점수: {bottlenecks['risk_score']})
- **탐지된 병목 요인:**
{bottleneck_list}

## 3️⃣ [비교 우위] 아키텍처 분석
- **경쟁력 평가:** {competitive['rating']} (점수: {competitive['score']})
- **주요 차별화 요소:**
{advantages_list}

---

## 4️⃣ [최종 배포 의견]
- **투자 등급:** **{rating['rating']}** (종합 점수: {rating['total_score']:.1f})
- **권고 액션:** {rating['action']}

### 🎯 한 줄 요약
"팀장님, 이 종목은 **{stability['level']} 수준의 안정성**과 **{competitive['rating']} 경쟁력**을 바탕으로 볼 때, 현재 **{rating['action']}**해야 하는 시점입니다."
"""
        return markdown

    def save_report(self, markdown, ticker, filepath=None):
        if not filepath:
            import os
            if not os.path.exists("reports"):
                os.makedirs("reports")
            filepath = f"reports/analysis_{ticker}_{datetime.now().strftime('%Y%m%d')}.md"
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(markdown)
        
        return filepath
