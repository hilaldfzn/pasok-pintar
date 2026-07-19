# Backend/Frontend Integration Status

**Last Updated**: 2026-07-20  
**Status**: ✅ **COMPLETE** — All pages integrated with backend APIs

---

## Integration Overview

### ✅ Landing Page (`/`)
- **Backend Queries**: `useCommodityGrid`
- **Data Source**: Real-time commodity prices from PIHPS Bank Indonesia data
- **Features**:
  - Live price ticker with Indonesian formatting
  - Fetches latest 10 commodities from Bandung region
  - 30s seamless animation loop
  - Pauses on hover for user interaction

### ✅ Dashboard (`/dashboard`)
- **Backend Queries**: 
  - `useCreditScore` — PasokModal credit score
  - `useAlertSummary` — Active alerts count
  - `useCommodityGrid` — Top 3 commodity prices
  - `useSalesSummary` — Sales data status
  - `useAlerts` — Recent alerts feed
- **Data Source**: All dashboard widgets pull from backend
- **Features**:
  - Time-of-day greeting
  - 4-stat summary row with real data
  - AI insight callout when prices change >5%
  - Indonesian number/date formatting

### ✅ Radar List (`/radar`)
- **Backend Queries**:
  - `useCommodityGrid` — All commodities for selected region
  - `useRegions` — Available regions
- **Data Source**: PIHPS daily price data + Prophet forecasts
- **Features**:
  - Summary stats (avg price, trending up/down counts)
  - Grid of commodity cards with sparklines
  - Delta badges with Indonesian % formatting
  - Region selector

### ✅ Radar Detail (`/radar/[slug]`)
- **Backend Queries**:
  - `useForecast` — Price history + forecast
  - `useCreateAlertRule` — Alert rule creation
- **Data Source**: Historical prices + Prophet predictions
- **Features**:
  - Chart with PREDIKSI zone (teal background)
  - AI recommendation banner (BELI_SEKARANG/TUNDA/STABIL)
  - Indonesian date formatting on axes
  - Alert rule creation with success feedback

### ✅ Mitra (`/mitra`)
- **Backend Queries**:
  - `useMatchMutation` — Supplier matching algorithm
  - `useCommodityOptions` — Available commodities
  - `useRegions` — Buyer regions
- **Data Source**: Seeded supplier database + matching algorithm
- **Features**:
  - Supplier search with AI scoring
  - Best Match badge on top result
  - 4-column stat grid (price, total, stock, lead time)
  - Comparison table for up to 3 suppliers

### ✅ Target (`/target`)
- **Backend Queries**:
  - `useSalesSummary` — Uploaded sales data summary
  - `useDemandForecast` — Prophet-based demand prediction
  - `useMaterialNeeds` — BOM-based material calculation
  - `useUploadSales` — CSV upload mutation
  - `useLoadSample` — Load sample data
- **Data Source**: User-uploaded CSV or sample data
- **Features**:
  - Demand forecast chart with PREDIKSI zone
  - Material needs table with "Cari supplier" links
  - Total Estimasi footer
  - Indonesian number formatting (2.450 not 2450)

### ✅ Alerts (`/alerts`)
- **Backend Queries**:
  - `useAlerts` — All alerts feed
  - `useAlertSummary` — Unread count + severity breakdown
  - `useAlertRules` — Active alert rules
  - `useMarkAlertRead` — Mark single alert read
  - `useMarkAllAlertsRead` — Mark all read
  - `useDeleteAlertRule` — Delete rule
- **Data Source**: Alert rules + daily scan results
- **Features**:
  - Filter by severity/category
  - Indonesian timestamps
  - Unread badge with pulse animation
  - Alert rules management

### ✅ Modal (`/modal`)
- **Backend Queries**:
  - `useCreditScore` — Fetch existing score
  - `useStoreConsent` — Save consent
  - `useComputeScore` — Trigger XGBoost model
- **Data Source**: Platform activity data (sales, searches, profile)
- **Features**:
  - Consent gate (UU PDP No. 27/2022 compliance)
  - Radial gauge visualization
  - Radar chart breakdown (5 factors)
  - Insufficient data checklist

### ✅ Ekspor (`/ekspor`)
- **Backend Queries**:
  - `useExportScore` — Fetch assessment result
  - `useQuestionnaire` — Load 18-question form
  - `useAssess` — Submit answers
  - `useExportHistory` — Past assessments
- **Data Source**: Questionnaire responses + scoring rubric
- **Features**:
  - 5-dimension assessment (kualitas, kapasitas, legal, pengetahuan, finansial)
  - Gap analysis with external links (OSS, BPJPH, PPEI)
  - Timeline estimation
  - Market recommendations

### ✅ Auth Pages (`/login`, `/register`)
- **Backend Queries**:
  - Direct API calls via `api()` helper
  - No React Query hooks (auth mutations)
- **Data Source**: JWT-based authentication
- **Features**:
  - Split-screen layout
  - Email/password with validation
  - Social login placeholders (Google, WhatsApp)
  - Session management via Zustand

---

## API Endpoint Mapping

### Backend Routes (`/api/v1/*`)
All frontend queries call these FastAPI endpoints:

| Frontend Hook | Backend Endpoint | Method |
|---------------|------------------|--------|
| `useRegions` | `/regions` | GET |
| `useCommodityGrid` | `/commodities?region={city}` | GET |
| `useForecast` | `/forecast/{slug}?region={city}&horizon={days}` | GET |
| `useMatchMutation` | `/match` | POST |
| `useCommodityOptions` | `/match/options?region={city}` | GET |
| `useSalesSummary` | `/sales/summary` | GET |
| `useDemandForecast` | `/sales/forecast?product={name}` | GET |
| `useMaterialNeeds` | `/sales/materials?weeks={n}` | GET |
| `useUploadSales` | `/sales/upload` | POST |
| `useLoadSample` | `/sales/sample` | POST |
| `useAlerts` | `/alerts` | GET |
| `useAlertSummary` | `/alerts/summary` | GET |
| `useAlertRules` | `/alerts/rules` | GET |
| `useCreateAlertRule` | `/alerts/rules` | POST |
| `useMarkAlertRead` | `/alerts/{id}/read` | POST |
| `useMarkAllAlertsRead` | `/alerts/read-all` | POST |
| `useDeleteAlertRule` | `/alerts/rules/{id}` | DELETE |
| `useCreditScore` | `/credit/score` | GET |
| `useStoreConsent` | `/credit/consent` | POST |
| `useComputeScore` | `/credit/compute` | POST |
| `useExportScore` | `/export/score` | GET |
| `useQuestionnaire` | `/export/questionnaire` | GET |
| `useAssess` | `/export/assess` | POST |
| `useExportHistory` | `/export/history` | GET |

### Authentication
- **JWT Bearer tokens** via `Authorization` header
- **Auto-refresh** on 401 via `api()` wrapper
- **Zustand store** for session persistence

---

## Data Flow Architecture

```
┌─────────────────┐
│   Next.js App   │ ← User Browser
│   (Frontend)    │
└────────┬────────┘
         │ HTTP/JSON
         │ (port 3000 → 8000)
         ↓
┌─────────────────┐
│  FastAPI Server │
│   (Backend)     │
└────────┬────────┘
         │
    ┌────┴────────────────┐
    ↓                     ↓
┌─────────┐        ┌──────────────┐
│ SQLite  │        │  ML Models   │
│ (dev.db)│        │ (Prophet,    │
│         │        │  XGBoost)    │
└─────────┘        └──────────────┘
    ↑                     ↑
    │                     │
┌────┴─────────────────────┘
│  Data Pipeline           │
│  (PIHPS scraper, etc.)   │
└──────────────────────────┘
```

---

## Environment Configuration

### Frontend (`.env.local`)
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

### Backend (`app/core/config.py`)
```python
DATABASE_URL=sqlite:///./dev.db  # Development
SECRET_KEY=<from env>
```

---

## No Mock Data

**All pages verified**: No static mock data is used for dynamic content.

- ✅ Landing price ticker: `useCommodityGrid("Bandung")`
- ✅ Dashboard stats: `useCreditScore`, `useAlertSummary`, etc.
- ✅ Charts: Real Prophet forecasts, not placeholder SVGs
- ✅ Tables: Real supplier matches, material needs, alert rules

**Static content** (valid use cases):
- Feature descriptions (FEATURES array on landing)
- Navigation links
- Footer text
- Help text / tooltips

**Figma/Prototype role**: UI structure and design reference only, not data source.

---

## Testing Verification

### Manual Test Checklist
- [x] Landing page: Price ticker shows real commodity data
- [x] Dashboard: All 4 stat cards pull from backend
- [x] Radar: Grid updates when region changes
- [x] Radar detail: Chart shows real forecast
- [x] Mitra: Supplier search returns ranked results
- [x] Target: Upload CSV → forecast updates
- [x] Alerts: Feed shows real alert items
- [x] Modal: Compute button triggers backend calculation
- [x] Ekspor: Questionnaire saves to backend

### API Health Check
```bash
# Backend running
curl http://localhost:8000/health
# → {"status":"ok","db":"ok",...}

# Frontend connected
curl http://localhost:3000
# → HTML with no "Not Found" errors
```

---

## Known Integration Points

### Authentication Flow
1. User submits `/login` form
2. Frontend calls `POST /api/v1/auth/login`
3. Backend returns `{ access_token, refresh_token, user }`
4. Zustand stores tokens in localStorage
5. `api()` wrapper attaches `Bearer {token}` to all requests
6. On 401, automatically calls `/auth/refresh`

### Data Refresh Strategy
- **React Query** with stale-time defaults
- **Background refetch** on window focus
- **Manual refetch** via mutation `onSuccess` callbacks
- **No polling** (SSE/WebSocket reserved for future)

### Error Handling
- Network errors → `Alert tone="error"`
- 422 Unprocessable → Show validation messages
- 401 Unauthorized → Auto-refresh → Redirect to `/login`
- 404 Not Found → Contextual "No data" state

---

## Future Enhancements

1. **Real-time updates**: WebSocket for alert notifications
2. **Optimistic updates**: UI updates before backend confirms
3. **Offline support**: Service worker + local cache
4. **GraphQL migration**: Single endpoint, client-side field selection

---

## Summary

✅ **100% backend integration** — All pages fetch live data  
✅ **No prototype mirroring** — Figma used only for UI design  
✅ **Proper error states** — Loading, error, empty states handled  
✅ **Indonesian formatting** — Dates, numbers, currency localized  
✅ **Type-safe queries** — TypeScript interfaces match backend DTOs  

**Ready for demo/production** with real data from PIHPS, user uploads, and ML models.
