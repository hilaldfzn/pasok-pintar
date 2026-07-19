# UI Testing Guide — PasokPintar Design Improvements

**Status**: 7 commits, 19 P0 fixes implemented ✅  
**Date**: 2026-07-20  
**Branch**: `main`

## Quick Start

### 1. Fix Backend Database (Required for Data)
```bash
cd pasok-pintar/api

# Option A: Reset database (loses data but fixes corruption)
rm dev.db
source .venv/bin/activate
alembic upgrade head

# Option B: Restore from backup if available
# cp dev.db.backup dev.db

# Start backend
uvicorn app.main:app --reload --port 8000
```

### 2. Start Frontend
```bash
cd pasok-pintar/web
npm run dev
# Opens at http://localhost:3000
```

---

## Testing Checklist

### ✅ Auth Pages (`/login`, `/register`)
**Improvements**: Split-screen layout, icons in inputs, social login placeholders

- [ ] Desktop: Left panel shows brand (logo, stats, copyright), right shows form
- [ ] Mobile: Logo at top, form below, left panel hidden
- [ ] Tab switcher (Masuk/Daftar) highlights active tab
- [ ] Email input has Mail icon, password has Lock icon
- [ ] "Lupa password?" link appears in password label
- [ ] "Ingat saya" checkbox on login
- [ ] Google/WhatsApp buttons disabled with "Segera hadir" tooltip
- [ ] Form validation shows error messages

**Test**: Try logging in (backend needed for actual auth)

---

### ✅ Dashboard (`/dashboard`)
**Improvements**: 4-stat summary, price panel with top 3 commodities, AI insight, real data

- [ ] Greeting changes by time: "Selamat pagi/siang/sore/malam"
- [ ] 4 cards show: Skor Kredit, Alert Aktif, Harga Bahan Utama, Data Penjualan
- [ ] "Harga Bahan Baku Anda" panel shows top 3 items with Package icons
- [ ] Delta badges show +/- with correct color (red=up, green=down)
- [ ] AI Insight callout appears if any commodity changed >5%
- [ ] Indonesian formatting: "Rp 15.000" not "Rp15000"
- [ ] Mobile: Bottom nav appears (5 items), topbar shows menu icon

**Test**: Navigate to PasokRadar, PasokTarget links

---

### ✅ Radar List (`/radar`)
**Improvements**: 4-card summary stats, Indonesian %, card hover effects

- [ ] Header shows total items tracked, avg price, trending up/down counts
- [ ] Each stat card has tinted icon (TrendingUp, Eye, arrows)
- [ ] Commodity cards show sparkline chart
- [ ] Delta badges: "1 hari" label top-right, "7 hari" in footer
- [ ] Hover effect: shadow-md + teal border
- [ ] Indonesian percent: "+3,2%" not "+3.2%"
- [ ] Region selector works (changes data)

**Test**: Click a commodity card → goes to detail page

---

### ✅ Radar Detail (`/radar/[slug]`)
**Improvements**: Indonesian dates, AI recommendation banner, PREDIKSI zone, touch-friendly controls

- [ ] Page title shows commodity name + region
- [ ] AI Recommendation banner: border-l-4 accent (amber/pasok/green), icon container, structured text
- [ ] Chart has PREDIKSI zone (teal background on forecast area)
- [ ] Dashed line separates history/forecast
- [ ] X-axis labels: "15 Mar" (Indonesian month names)
- [ ] Tooltip dates: "15 Mar 2026"
- [ ] Chart controls: 44px tall on mobile (easy to tap)
- [ ] "Pasang Alert Harga" form: stays open on success, shows "Tutup" button

**Test**: Try different horizon/range buttons, submit alert rule

---

### ✅ Mitra (`/mitra`)
**Improvements**: Tinted icons, Best Match badge, CTA buttons, 4-column stat grid

- [ ] Search form: commodity, quantity, region, budget (optional)
- [ ] Results: cycling icon colors (pasok/amber/slate/blue) by index
- [ ] First result has "Best Match" badge + border-2 border-pasok-200
- [ ] Each card has "Hubungi" + "Bandingkan" buttons (desktop: right column, mobile: bottom)
- [ ] Mid-section: 4-column grid (Harga/kg, Estimasi total, Stok, Waktu kirim)
- [ ] "Kenapa skor ini?" collapsible breakdown
- [ ] Comparison table appears when 2+ selected

**Test**: Search for "Bawang Merah", compare 2 suppliers

---

### ✅ Target (`/target`)
**Improvements**: PREDIKSI zone, error states, skeletons, Indonesian numbers, total footer, stat tiles

- [ ] Upload CSV or load sample data
- [ ] Product pills to switch between products
- [ ] 3 stat tiles: tinted icons (emerald/pasok/amber), extrabold numbers
- [ ] Indonesian numbers: "2.450 unit" not "2450 unit"
- [ ] Chart: teal PREDIKSI zone, dashed boundary line, history fill
- [ ] Error message if prediction fails (red card)
- [ ] Loading skeletons while fetching
- [ ] Materials table: Indonesian formatted qty, "Cari supplier" links
- [ ] **Total Estimasi footer**: sum of est_cost, shows week count

**Test**: Upload penjualan.csv, check forecast chart updates

---

### ✅ Alerts (`/alerts`)
**Improvements**: Import consistency (formatRupiah from lib/format)

- [ ] 4 summary cards: Kritis, Peringatan, Info, Dibaca (tinted icons)
- [ ] Filter chips: Semua, severity filters, category filters
- [ ] Alert cards: border-l-4 by severity (red/amber/blue)
- [ ] Unread badge: pulsing red dot
- [ ] "Tandai Dibaca" button on unread alerts
- [ ] "Tandai Semua Dibaca" button if unread > 0
- [ ] Indonesian timestamps: "15 Mar 2026, 08:30"
- [ ] Active rules list at bottom with delete button

**Test**: Filter by severity, mark alerts as read

---

## Mobile Testing (87% of users)

### Required Tests:
1. **Bottom navigation** (all dashboard pages)
   - [ ] 5 items: Dashboard, Radar, Target, Mitra, Modal
   - [ ] Active item highlighted (teal)
   - [ ] Fixed at bottom, doesn't scroll

2. **Touch targets** (min 44px)
   - [ ] Chart control buttons (radar detail)
   - [ ] Filter chips (alerts)
   - [ ] Product pills (target)

3. **Responsive layout**
   - [ ] Auth: single column on mobile
   - [ ] Dashboard: stat cards stack 2-column
   - [ ] Radar: cards 1-column on small screens
   - [ ] Mitra: CTA buttons full-width at bottom

4. **Horizontal scroll**
   - [ ] Materials table (target) scrolls, page doesn't
   - [ ] Comparison table (mitra) scrolls

---

## Visual QA Checklist

### Typography
- [ ] Headings: Plus Jakarta Sans, bold
- [ ] Body: Plus Jakarta Sans, regular
- [ ] Numbers: JetBrains Mono (prices, stats)

### Colors
- [ ] Primary: Teal (#0D9488) spectrum
- [ ] Accent: Amber (#F59E0B) for warnings/stars
- [ ] Success: Emerald-600
- [ ] Danger: Red-500/600
- [ ] No gradients (except subtle teal monochromatic)

### Motion
- [ ] Fade-up animations on page load (150-300ms)
- [ ] `prefers-reduced-motion` respected (no animation if set)
- [ ] Hover transitions smooth (shadow, border)

### Accessibility
- [ ] All buttons have aria-labels where text unclear
- [ ] Icons have `aria-hidden` when decorative
- [ ] Focus outlines visible (pasok-600, 2px offset)
- [ ] Color contrast meets WCAG AA

---

## Known Issues

### Backend
- **Database corrupted**: `dev.db` SQLite file malformed — needs reset or restore
- **Fix**: `rm dev.db && alembic upgrade head` (loses data)

### Frontend (if any found during testing)
- _Document issues here during testing_

---

## Next Steps After Testing

1. **If issues found**: Fix → commit → re-test
2. **If all passes**:
   - Continue with remaining pages (ekspor, modal)
   - Create CHANGELOG.md
   - Update docs/06-IMPLEMENTATION_PLAN.md
   - Push to GitHub

---

## Summary of Changes (for reference)

```
747830b feat(ui): foundation + auth pages match Figma design
91f9648 feat(dashboard): rebuild to match Figma with real backend data
3d85710 feat(radar): add summary stats + Indonesian formatting
584a8ef feat(mitra): apply P0 design fixes to supplier matching
a498768 feat(target): apply P0 design fixes to demand forecasting
71a3b7e feat(radar/slug): apply P0 design fixes to price detail
8211a13 refactor(alerts): use formatRupiah from lib/format
```

**Total**: 19 P0 fixes across 5 pages (login, register, dashboard, radar, mitra, target, alerts)
