# PasokPintar — Design System

Source of truth: `docs/02-DESIGN_SYSTEM.md` (full rationale), `prototype/*.html` (reference implementations), Figma `z86fVXRVh7Jhe1SPvHHBCe`. App tokens live in `pasok-pintar/web/src/app/globals.css` (Tailwind v4 `@theme`) and shared primitives in `pasok-pintar/web/src/components/ui/primitives.tsx`.

## Theme

Light mode only (MVP). Page background Slate 50 `#F8FAFC`; cards White; text Slate 900. Depth via background layering (Slate 50 page → White card → Teal 50/Amber 50 highlighted area), subtle borders (Slate 200), and the elevation shadows below — not heavy gradients.

## Color

- **Brand (teal, full spectrum)** — Tailwind alias `pasok-*`: 50 `#F0FDFA`, 100 `#CCFBF1`, 200 `#99F6E4`, 300 `#5EEAD4`, 400 `#2DD4BF`, 500 `#14B8A6`, **600 `#0D9488` (primary — CTA, active nav, links)**, 700 `#0F766E` (hover), 800 `#115E59`, 900 `#134E4A`.
- **Warm accent (amber)** — dual purpose: semantic warning AND visual accent (star rating, featured, callout tips). 50 `#FFFBEB`, 100 `#FEF3C7`, 400 `#FBBF24`, 500 `#F59E0B`, 700 `#B45309`.
- **Neutrals (slate)** — text 900/700/500, border 200, bg 50.
- **Semantic** — Success Emerald 500 `#10B981` (bg Emerald 50), Warning Amber 500 (bg Amber 50), Danger Red 500 `#EF4444` (bg Red 50), Info Blue 500 `#3B82F6` (bg Blue 50).
- **Data-driven color**: positive numbers `text-emerald-600`, negative `text-red-500`, neutral `text-slate-500`.
- **Gradient policy**: monochromatic teal only, subtle (e.g. `linear-gradient(135deg,#0F766E,#0D9488)` for hero/CTA; `linear-gradient(180deg,#F8FAFC,#F0FDFA)` ambient). NO multi-hue gradients, NO gradient text, NO rainbow charts.

## Typography

- **Plus Jakarta Sans** for headings + UI + body (`--font-jakarta`); **JetBrains Mono** for prices/numbers (`--font-jetbrains`).
- Fixed rem scale: Display 36/800, H1 30/700, H2 24/700, H3 20/600, H4 16/600, Body 16/400 (lh 1.6), Small 14/400, Caption 12/500, Overline 11/600 uppercase (badges only, not section eyebrows).
- Prices mono: Large 28/700, Medium 20/600, Small 14/500. Indonesian formats: `Rp 1.250.000`, `+12,5%`, `15 Mar 2026`, `14:30 WIB`.

## Components

- **Card**: white, `rounded-xl`, border Slate 200, `shadow-sm`, p-6. Hover (when interactive): `shadow-md` + border teal-200.
- **Signature patterns** (project-sanctioned, use purposefully): tinted icon containers (icon inside rounded teal-50/amber-50 box); colored left-border callout cards (3px — teal=info, amber=warning, emerald=success, red=urgent) in the Notion-callout spirit — for callouts/alerts only, not on every card; pill badges (`bg-teal-100 text-teal-700`).
- **Buttons**: primary `bg-pasok-600 → hover 700`, secondary white + teal border, ghost slate. All states: hover/focus-visible/disabled/loading.
- **Forms**: labeled inputs, `rounded-lg`, border Slate 300, focus outline pasok-600, error red + `role="alert"`.
- **Icons**: Lucide only, stroke 1.5–2px, concrete-function icons (charts, package, truck); NEVER Sparkles/Brain/Wand.
- Skeleton loading states (not center spinners); empty states that teach.

## Spacing & Radius

8px base scale (4/8/12/16/24/32/48/64). Radius: badge 6, input/button 8, card 12, modal 16, hero 20, pill full. Elevation: shadow-sm cards, shadow-md hover/dropdown, shadow-lg modal, shadow-xl toast.

## Motion

150–300ms, ease-out entry / ease-in exit. Purposeful only: number count-up (300ms), gauge fill (350ms ease-out), chart line draw (500ms), staggered card entrance (50–100ms delay — existing `.fade-up` utilities), skeleton shimmer, card hover lift. Every animation must have a `prefers-reduced-motion` fallback. NO confetti, particles, glowing/pulsing borders, gradient shimmer.

## Data Visualization (Recharts)

Series order: 1 Teal 600, 2 Slate 500, 3 Amber 500, 4 Teal 400, 5 Navy `#1E3A5F`, 6 Slate 400. Y-axis from 0. Forecast: dashed line + confidence band (teal @10% opacity). Gauges: solid color segments, no gradient. Tooltips: value + date + % change.

## Layout

Mobile-first; breakpoints 768 (tablet) / 1024 (laptop) / 1280 (desktop). Dashboard shell: fixed 256px sidebar (desktop), white bg, right border; main content on Slate 50. Touch targets ≥44px. Every AI prediction shows confidence level + data source.
