# PasokPintar - Technical Architecture

---

## 1. System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐              │
│  │   Next.js    │  │   Mobile     │  │  WhatsApp    │              │
│  │   Web App    │  │   (PWA)      │  │  Bot (P2)    │              │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘              │
└─────────┼──────────────────┼──────────────────┼─────────────────────┘
          │                  │                  │
          └──────────────────┼──────────────────┘
                             │ HTTPS / WSS
                             v
┌─────────────────────────────────────────────────────────────────────┐
│                       API GATEWAY / BFF                              │
│  ┌──────────────────────────────────────────────────────────┐       │
│  │  Next.js API Routes / tRPC                               │       │
│  │  - Authentication (NextAuth.js)                          │       │
│  │  - Rate Limiting                                         │       │
│  │  - Request Validation (Zod)                              │       │
│  └──────────────────────────┬───────────────────────────────┘       │
└─────────────────────────────┼───────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          │                   │                   │
          v                   v                   v
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│   Core API   │   │  AI/ML API   │   │  Data API    │
│   (Next.js   │   │  (FastAPI    │   │  (FastAPI    │
│   Server)    │   │   Python)    │   │   Python)    │
│              │   │              │   │              │
│ - Supplier   │   │ - Price      │   │ - Scraper    │
│   CRUD       │   │   Forecast   │   │   Service    │
│ - User Mgmt  │   │ - Demand     │   │ - External   │
│ - Matching   │   │   Predict    │   │   API Proxy  │
│   Engine     │   │ - Credit     │   │ - Data       │
│ - Alerts     │   │   Scoring    │   │   Pipeline   │
│              │   │ - NLP/       │   │              │
│              │   │   Sentiment  │   │              │
└──────┬───────┘   └──────┬───────┘   └──────┬───────┘
       │                  │                   │
       └──────────────────┼───────────────────┘
                          │
          ┌───────────────┼───────────────┐
          │               │               │
          v               v               v
   ┌────────────┐  ┌────────────┐  ┌────────────┐
   │ PostgreSQL │  │   Redis    │  │  Pinecone  │
   │            │  │            │  │ (Vector DB)│
   │ - Users    │  │ - Cache    │  │            │
   │ - Supplier │  │ - Sessions │  │ - RAG      │
   │ - Products │  │ - Price    │  │   Embedds  │
   │ - Transact │  │   Cache    │  │ - Supplier │
   │ - Scores   │  │ - Rate     │  │   Semantic │
   │            │  │   Limit    │  │   Search   │
   └────────────┘  └────────────┘  └────────────┘
```

---

## 2. Tech Stack Detail

### Frontend
```
Framework:        Next.js 14+ (App Router)
Language:         TypeScript
Styling:          Tailwind CSS + shadcn/ui
State:            Zustand (lightweight) / TanStack Query (server state)
Charts:           Recharts
Maps:             Google Maps API
Forms:            React Hook Form + Zod validation
Icons:            Lucide React
Font:             Plus Jakarta Sans (Google Fonts)
Animation:        Framer Motion (selektif)
```

### Backend - Core API
```
Runtime:          Node.js (via Next.js API Routes)
ORM:              Prisma
Auth:             NextAuth.js (credential + Google OAuth)
Validation:       Zod
Type-safe API:    tRPC (opsional, jika pakai monorepo)
```

### Backend - AI/ML Service
```
Framework:        FastAPI (Python 3.11+)
ML Libraries:
  - Forecasting:  Prophet, statsmodels, scikit-learn
  - NLP:          transformers (HuggingFace), LangChain
  - Credit Score: XGBoost, LightGBM
  - Data:         pandas, numpy, polars
LLM:              Claude API / OpenAI API (untuk chatbot & insight generation)
Task Queue:       Celery + Redis (untuk long-running ML tasks)
```

### Backend - Data Pipeline
```
Scraping:         Python (httpx + BeautifulSoup / Playwright)
Scheduler:        APScheduler / Celery Beat
Data Validation:  Pydantic
ETL:              pandas / polars
```

### Database & Storage
```
Primary DB:       PostgreSQL 15+ (Supabase / Neon)
Cache:            Redis (Upstash)
Vector DB:        Pinecone (free tier) / pgvector
File Storage:     Supabase Storage / S3
```

### Infrastructure
```
Hosting FE:       Vercel (free tier)
Hosting BE:       Railway / Render / Fly.io
CI/CD:            GitHub Actions
Monitoring:       Vercel Analytics + Sentry (error tracking)
```

---

## 3. Data Model (Simplified)

```sql
-- Core Tables
User {
  id            UUID PK
  email         VARCHAR UNIQUE
  name          VARCHAR
  phone         VARCHAR
  role          ENUM('umkm', 'supplier', 'admin')
  created_at    TIMESTAMP
}

UmkmProfile {
  id            UUID PK
  user_id       UUID FK -> User
  business_name VARCHAR
  category      VARCHAR          -- "Makanan Olahan", "Kerajinan", dll.
  location      POINT            -- lat/lng
  city          VARCHAR
  province      VARCHAR
  employee_count INT
  annual_revenue DECIMAL
  established_year INT
}

SupplierProfile {
  id            UUID PK
  user_id       UUID FK -> User
  company_name  VARCHAR
  commodities   VARCHAR[]         -- bahan baku yang dijual
  location      POINT
  city          VARCHAR
  province      VARCHAR
  rating        DECIMAL(3,2)
  verified      BOOLEAN
}

-- Bahan Baku & Pricing
Commodity {
  id            UUID PK
  name          VARCHAR           -- "Minyak Goreng Curah"
  category      VARCHAR           -- "Minyak & Lemak"
  unit          VARCHAR           -- "kg", "liter", "ton"
  hs_code       VARCHAR           -- untuk ekspor
}

PriceData {
  id            UUID PK
  commodity_id  UUID FK -> Commodity
  price         DECIMAL
  location      VARCHAR           -- kota/provinsi
  source        VARCHAR           -- "PIHPS", "scraping", "supplier"
  recorded_at   TIMESTAMP
}

PricePrediction {
  id            UUID PK
  commodity_id  UUID FK -> Commodity
  location      VARCHAR
  predicted_price DECIMAL
  confidence    DECIMAL(3,2)
  prediction_date DATE            -- tanggal yang diprediksi
  model_version VARCHAR
  created_at    TIMESTAMP
}

-- Matching & Transactions
SupplierCommodity {
  id            UUID PK
  supplier_id   UUID FK -> SupplierProfile
  commodity_id  UUID FK -> Commodity
  price         DECIMAL
  min_order     DECIMAL
  stock_available DECIMAL
  updated_at    TIMESTAMP
}

MatchRequest {
  id            UUID PK
  umkm_id       UUID FK -> UmkmProfile
  commodity_id  UUID FK -> Commodity
  quantity      DECIMAL
  max_budget    DECIMAL
  needed_by     DATE
  status        ENUM('open', 'matched', 'completed')
  created_at    TIMESTAMP
}

-- Credit Scoring
CreditScore {
  id            UUID PK
  umkm_id       UUID FK -> UmkmProfile
  overall_score INT              -- 0-1000
  revenue_stability DECIMAL
  growth_score  DECIMAL
  supply_reliability DECIMAL
  digital_presence DECIMAL
  social_proof  DECIMAL
  calculated_at TIMESTAMP
  model_version VARCHAR
}

-- Demand Forecasting
SalesData {
  id            UUID PK
  umkm_id       UUID FK -> UmkmProfile
  product_name  VARCHAR
  quantity_sold INT
  revenue       DECIMAL
  sale_date     DATE
}

DemandForecast {
  id            UUID PK
  umkm_id       UUID FK -> UmkmProfile
  product_name  VARCHAR
  predicted_demand INT
  confidence    DECIMAL(3,2)
  forecast_date DATE
  created_at    TIMESTAMP
}

-- Alerts
SupplyAlert {
  id            UUID PK
  commodity_id  UUID FK -> Commodity
  alert_type    ENUM('price_spike', 'shortage', 'weather', 'policy')
  severity      ENUM('high', 'medium', 'low')
  title         VARCHAR
  description   TEXT
  affected_area VARCHAR
  source        VARCHAR
  created_at    TIMESTAMP
  expires_at    TIMESTAMP
}
```

---

## 4. API Endpoints (Key Routes)

```
# Supplier Matching
POST   /api/match/search          Search & rank suppliers
GET    /api/match/results/:id     Get match results
GET    /api/suppliers/:id         Supplier detail + reviews

# Price Intelligence
GET    /api/prices/:commodity     Current price + history
GET    /api/prices/:commodity/forecast  Price prediction
POST   /api/prices/alerts         Create price alert
GET    /api/prices/alerts         List user's alerts

# Demand Forecasting
POST   /api/forecast/predict      Generate demand forecast
GET    /api/forecast/:umkm_id     Get latest forecast
POST   /api/forecast/sales        Submit sales data
GET    /api/forecast/materials    Calculate material needs

# Credit Score
POST   /api/credit/calculate      Calculate/refresh credit score
GET    /api/credit/:umkm_id       Get credit score + breakdown
GET    /api/credit/financing      Get matching financing options

# AI/ML Service (internal)
POST   /ml/price-forecast         Time series forecasting
POST   /ml/demand-predict         Demand prediction
POST   /ml/credit-score           Credit scoring
POST   /ml/sentiment              News sentiment analysis
POST   /ml/match-rank             Supplier ranking algorithm
```

---

## 5. AI/ML Pipeline Detail

```
┌──────────────────────────────────────────────────────────┐
│                    DATA COLLECTION                        │
│                                                          │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐       │
│  │  PIHPS  │ │ Weather │ │  News   │ │ Google  │       │
│  │  (BI)   │ │  API    │ │  API    │ │ Trends  │       │
│  └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘       │
│       └───────────┼───────────┼───────────┘             │
│                   v                                      │
│          ┌──────────────┐                                │
│          │  Data Lake   │  (PostgreSQL + timestamped)    │
│          └──────┬───────┘                                │
└─────────────────┼────────────────────────────────────────┘
                  │
                  v
┌──────────────────────────────────────────────────────────┐
│                   FEATURE ENGINEERING                     │
│                                                          │
│  Price Features:                                         │
│    - Moving averages (7, 14, 30 day)                    │
│    - Volatility (standard deviation)                     │
│    - Seasonal decomposition                              │
│    - Lag features (t-1, t-7, t-30)                      │
│                                                          │
│  External Features:                                      │
│    - Weather score (rainfall, temperature)               │
│    - News sentiment score (-1 to +1)                    │
│    - Event flags (Ramadhan, harvest season, etc.)        │
│    - Day of week, month, quarter                         │
│                                                          │
│  Credit Features:                                        │
│    - Transaction velocity                                │
│    - Revenue trend (slope)                               │
│    - Consistency score                                   │
│    - Digital footprint score                             │
└─────────────────┬────────────────────────────────────────┘
                  │
                  v
┌──────────────────────────────────────────────────────────┐
│                    MODEL TRAINING                         │
│                                                          │
│  Price Forecast:  Prophet + LSTM ensemble                │
│  Demand Predict:  Prophet + XGBoost                      │
│  Credit Score:    XGBoost classifier                     │
│  Sentiment:       DistilBERT fine-tuned (Indonesian)    │
│  Matching:        Weighted multi-criteria scoring        │
│                                                          │
│  Evaluation: MAPE, RMSE, MAE (time series)              │
│              AUC-ROC, Precision/Recall (classification)  │
└─────────────────┬────────────────────────────────────────┘
                  │
                  v
┌──────────────────────────────────────────────────────────┐
│                    MODEL SERVING                          │
│                                                          │
│  FastAPI endpoints with:                                 │
│    - Model versioning                                    │
│    - Prediction caching (Redis, TTL = 1 hour)           │
│    - Batch prediction (daily cron for price forecast)    │
│    - Real-time prediction (on-demand for matching)      │
│    - Confidence intervals                                │
│    - Fallback to simple heuristics if model fails       │
└──────────────────────────────────────────────────────────┘
```

---

## 6. Deployment Strategy (Hackathon)

```
Development:
  - Monorepo structure (pnpm workspaces)
  - Local development: Docker Compose
  - Hot reload: Next.js + Uvicorn

Staging/Production:
  - Frontend: Vercel (auto-deploy from main branch)
  - Backend API: Railway (Dockerfile)
  - ML Service: Railway (separate service)
  - Database: Supabase (PostgreSQL + Auth + Storage)
  - Redis: Upstash (serverless Redis)
  - Vector DB: Pinecone (free tier)

Estimated Cost (Hackathon):
  - Vercel: Free (hobby plan)
  - Railway: ~$5/month (starter)
  - Supabase: Free (up to 500MB)
  - Upstash: Free (up to 10K commands/day)
  - Pinecone: Free (up to 100K vectors)
  - External APIs: Free tiers sufficient
  ─────────────────────────
  Total: ~$5-10/month
```
