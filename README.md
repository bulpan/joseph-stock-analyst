# 조셉 종목 분석기 (Joseph Stock Analyst) 📈

AI 기반 한국 주식 종합 분석 시스템

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=flat&logo=docker&logoColor=white)](https://www.docker.com/)
[![Next.js](https://img.shields.io/badge/Next.js-black?style=flat&logo=next.js&logoColor=white)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=FastAPI&logoColor=white)](https://fastapi.tiangolo.com/)

## 🎯 주요 기능

### 📊 종합 분석 시스템
- **재무 안정성 분석**: DART 재무제표 기반 안정성 평가
- **기술적 분석**: RSI, MACD, 볼린저밴드 등 6개 지표 종합 분석
- **뉴스 감성 분석**: 실시간 뉴스 긍정/부정 분석
- **거시경제 영향 분석**: 환율, 유가, 금리와의 상관관계 분석
- **동적 테마 DNA 분석**: 계열사 및 동일 시총 종목과의 동행성 분석

### 🚀 핵심 특징
- **AI 기반 투자 조언**: 다차원 데이터를 종합한 매수/매도 권고
- **실시간 가격 정보**: KIS API 연동 실시간 시세
- **무한 스크롤**: 대시보드 분석 이력 무한 로딩
- **반응형 UI**: 모바일/태블릿/데스크탑 최적화

---

## 🏗️ 시스템 아키텍처

```
┌─────────────────────────────────────────────────────────┐
│                   Cloudflare Tunnel                      │
│              (https://photo.carrera74.com)               │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│                    Docker Stack                          │
├──────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌──────────────┐  ┌────────────────┐ │
│  │  Frontend   │  │   Backend    │  │   PostgreSQL   │ │
│  │  (Next.js)  │  │  (FastAPI)   │  │   (Database)   │ │
│  │   :3000     │  │    :8000     │  │     :5432      │ │
│  └──────┬──────┘  └──────┬───────┘  └────────┬───────┘ │
│         │                │                    │          │
│         └────────────────┴────────────────────┘          │
└──────────────────────────────────────────────────────────┘
                       │
          ┌────────────┴────────────┐
          │                         │
    ┌─────▼─────┐           ┌──────▼──────┐
    │  KRX API  │           │  DART API   │
    │ (시세/수급) │           │  (재무제표)  │
    └───────────┘           └─────────────┘
```

---

## 🛠️ 기술 스택

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy
- **Data Sources**:
  - FinanceDataReader (KRX 시세)
  - PyKrx (수급 데이터)
  - DART API (재무제표)
  - KIS API (실시간 시세)

### Frontend
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS (Vanilla CSS)
- **UI**: 반응형 디자인 (모바일 우선)

### Infrastructure
- **Containerization**: Docker + Docker Compose
- **Reverse Proxy**: Cloudflare Tunnel
- **Deployment**: Mac Mini (24/7 운영)

---

## 📦 설치 및 실행

### 사전 준비
```bash
# Docker Desktop 설치 필요
# https://www.docker.com/products/docker-desktop

# Git clone
git clone https://github.com/YOUR_USERNAME/STOCK.git
cd STOCK
```

### 환경 변수 설정
```bash
# .env 파일 생성
cat > .env << EOF
DATABASE_URL=postgresql://user:password@db:5432/stock_db
TUNNEL_TOKEN=your_cloudflare_tunnel_token
EOF
```

### 실행
```bash
# 전체 스택 빌드 및 실행
docker-compose up -d --build

# 로그 확인
docker-compose logs -f

# 접속
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### 종료
```bash
docker-compose down
```

---

## 📖 사용 방법

### 1. 종목 검색
대시보드 상단 검색창에서 종목명 또는 코드 검색
```
예: "삼성전자", "005930"
```

### 2. 분석 실행
- "분석" 버튼 클릭
- AI가 다차원 데이터 분석 (약 10-20초 소요)

### 3. 리포트 확인
- **종합 판단**: 매수/매도/관망 권고
- **매매 타이밍**: 기술적 지표 기반 진입/청산 시점
- **재무 안정성**: 부채비율, FCF 추이
- **테마 DNA**: 유사 종목과의 동행성
- **거시경제 영향**: USD, 유가, 금리 민감도

---

## 🎨 주요 화면

### 대시보드
- 최근 분석 종목 목록 (무한스크롤)
- 실시간 가격 및 등락률
- 종목 검색 및 즉시 분석

### 리포트 상세
- AI 투자 조언 (종합 판단)
- 매매 타이밍 (기술적 분석)
- 3개년 순이익 추이 차트
- 재무/리스크/경쟁력 스코어
- 테마 DNA 분석
- 뉴스 감성 분석
- 거시경제 영향 분석

---

## 🔧 개발 가이드

### 프로젝트 구조
```
STOCK/
├── backend/
│   ├── main.py              # FastAPI 엔트리포인트
│   ├── database.py          # DB 설정
│   ├── models.py            # SQLAlchemy 모델
│   └── src/
│       ├── data/            # 데이터 수집
│       │   ├── krx_client.py
│       │   ├── dart_client.py
│       │   └── kis_client.py
│       └── analysis/        # 분석 엔진
│           ├── technical_analyzer.py
│           ├── theme_analyzer.py
│           └── rating_engine.py
├── frontend/
│   ├── app/
│   │   ├── page.tsx         # 대시보드
│   │   ├── layout.tsx       # 루트 레이아웃
│   │   └── report/[ticker]/ # 리포트 상세
│   └── public/
└── docker-compose.yml
```

### 로컬 개발
```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

### 데이터베이스 마이그레이션
```bash
# 초기화
docker-compose exec backend python -c "from database import Base, engine; Base.metadata.create_all(bind=engine)"

# 데이터 갱신 (주요 종목)
docker-compose exec backend python refresh_data.py
```

---

## 🚀 배포 (24시간 서버 운영)

### Mac Mini 서버 설정
```bash
# 1. 절전 방지
sudo pmset -a sleep 0
sudo pmset -a disksleep 0
sudo pmset -a displaysleep 10

# 2. Docker 자동 시작
# System Preferences > Users & Groups > Login Items
# Docker Desktop 추가

# 3. Cloudflare Tunnel 설정
# docker-compose.yml에 tunnel 설정 포함
```

### 전력 소비
- Mac Mini M1/M2: 약 10-12W
- 월 전기세: 약 1,000~2,000원
- 연간 비용: AWS EC2 대비 약 23만원 절약

---

## 📊 분석 알고리즘 상세

### 기술적 분석 (Technical Analyzer)
```python
# 6개 지표 종합 점수 계산
- RSI (14일): 과매수/과매도 판단
- MACD: 추세 전환 시그널
- Bollinger Bands: 변동성 분석
- Stochastic (Slow %K/%D): 모멘텀 분석
- MFI (Money Flow Index): 자금 흐름
- MA (20/60일): 추세 방향

→ 신뢰도 점수 (5점 만점) + 매수/매도 조언
```

### 테마 DNA 분석 (Dynamic Peer Detection)
```python
# 1. 계열사 그룹핑
"현대차" → ["현대건설", "현대글로비스", "현대모비스"]

# 2. 시총 티어 매칭
Mega (>10조), Large (1~10조), Mid (0.3~1조), Small

# 3. 상관관계 계산 (90일)
correlation > 0.3 → 유의미한 동행성

→ 상위 3개 피어 종목 표시
```

---

## 🐛 트러블슈팅

### Docker 컨테이너가 시작되지 않을 때
```bash
docker-compose down
docker system prune -a
docker-compose up -d --build
```

### Frontend 빌드 에러
```bash
rm -rf frontend/.next
docker-compose up -d --build frontend
```

### 데이터베이스 연결 실패
```bash
docker-compose logs db
docker-compose restart db
```

---

## 📝 라이선스

MIT License - 자유롭게 사용, 수정, 배포 가능

---

## 👨‍💻 개발자

**Joseph (조셉)**
- AI 기반 주식 분석 시스템 개발
- 24시간 자동 운영 인프라 구축

---

## 🙏 기여

Pull Request 환영합니다!

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📮 문의

이슈 등록: [GitHub Issues](https://github.com/YOUR_USERNAME/STOCK/issues)

---

**Built with ❤️ by Joseph | Powered by AI & Docker**
