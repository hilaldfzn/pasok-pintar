# PIHPS Endpoint Notes (live recon 2026-07-11)

PIHPS now lives at **`https://www.bi.go.id/hargapangan`** (the old `hargapangan.id` domain is unreachable). It is a DevExtreme/ASP.NET app whose table pages call public JSON endpoints — no auth, no cookies required.

## Endpoints (all GET, base `https://www.bi.go.id/hargapangan/WebSite/TabelHarga`)

| Endpoint                       | Params          | Returns                                                                                                        |
| ------------------------------ | --------------- | -------------------------------------------------------------------------------------------------------------- |
| `GetRefPriceType`            | —              | `{data:[{id:1,name:"Pasar Tradisional"},{2 Pasar Modern},{3 Pedagang Besar},{4 Produsen}]}`                  |
| `GetRefCommodityAndCategory` | —              | 10 categories (`cat_N`) + **21 commodities** (`com_1`…`com_21`), all `denomination:"kg"`        |
| `GetRefProvince`             | —              | 34 provinces`{id,name}` — Jawa: Banten 11, Jabar 12, DKI 13, Jateng 14, DIY 15, Jatim 16; Sumut 2, Sumsel 8 |
| `GetRefRegency`              | `province_id` | returned`{data:[]}` in recon — regency filter unused; use `showKota` instead                              |
| `GetGridDataKomoditas`       | see below       | price grid                                                                                                     |
| `GetChartKomoditas`          | (untested)      | chart series — alternative if grid changes                                                                    |

## GetGridDataKomoditas parameters (confirmed live)

```
price_type_id = 1                 # Pasar Tradisional (our source of truth)
comcat_id     = com_14            # commodity key (com_*) or category (cat_*)
province_id   = 12                # single province per request
regency_id    =                   # leave empty
showKota      = true              # expands level-2 city rows under the province
showPasar     = false
tipe_laporan  = 1                 # 1=Harian (4=Mingguan, 5=Bulanan, 6=Grafis)
start_date    = 2026-07-01        # ISO YYYY-MM-DD works (DD/MM/YYYY is MISREAD as MM/DD!)
end_date      = 2026-07-10
```

## Response shape

```json
{"data": [
  {"no":"I","name":"Semua Provinsi","level":0,"06/07/2026":"50,900", ...},
  {"no":"II","name":"Jawa Barat","level":1,"06/07/2026":"40,650", ...},
  {"name":"Kota Bandung","level":2,"06/07/2026":"50,150", ...}
]}
```

- Date columns are keyed **DD/MM/YYYY** (note: response keys differ from the ISO request format).
- Prices are strings with comma thousands separators (`"50,150"` → 50150).
- Missing values are `"-"`. Weekends/holidays are absent entirely.
- `level`: 0=national, 1=province, 2=kota/kabupaten (with `showKota=true`).
- History confirmed back to **June 2020** (older not probed).

## Region matching strategy

`regions.pihps_slug = "<province_id>|<row name>"`, e.g. `12|Kota Bandung`, `13|DKI Jakarta` (DKI uses its level-1 row). One request per (commodity × province) covers every target city in that province.

## Politeness & volume

- ≥1.5 s between requests, desktop UA, 3 retries with exponential backoff.
- Daily job: 21 commodities × 8 provinces = 168 requests (~5 min).
- Full backfill 2020→now in 180-day chunks: ~2,200 requests ≈ 1 hour. Run locally, then export the snapshot CSV (disaster recovery) — see `make backfill`.

## Maintenance

If the grid endpoint changes: try `GetChartKomoditas`, re-recon via DevTools on
`/hargapangan/TabelHarga/PasarTradisionalKomoditas`, or fall back to the admin CSV import
(`POST /api/v1/admin/import/prices`).
