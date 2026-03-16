# PasokPintar - Design System

---

## 1. Design Philosophy

### Core Principles

**"Clarity Over Complexity"**
UMKM bukan pengguna enterprise. Mereka butuh informasi yang langsung bisa ditindaklanjuti, bukan dashboard yang overwhelming. Setiap pixel harus membantu pengambilan keputusan.

**"Crafted, Not Generic"**
Hindari pola desain AI generik (gradient text warna-warni, ikon sparkles, estetika futuristik). Tapi "clean" bukan berarti "kosong" -- UI harus punya **karakter dan kehangatan**. PasokPintar adalah alat bisnis yang terasa hidup dan approachable: seperti toko yang tertata rapi tapi tetap ramah, bukan kantor steril tanpa kepribadian.

#### 1.1 Accessible Intelligence
- Data dan insight AI disajikan dalam bahasa yang mudah dipahami
- Tidak ada jargon teknis tanpa penjelasan
- Setiap rekomendasi AI disertai konteks "kenapa" dan "apa yang harus dilakukan"

#### 1.2 Progressive Disclosure
- Tampilkan informasi yang paling penting terlebih dahulu
- Detail teknis dan data mentah tersembunyi di level kedua
- User tidak perlu scroll panjang untuk mendapat value

#### 1.3 Trust Through Transparency
- Setiap prediksi AI menampilkan confidence level
- Sumber data selalu ditampilkan
- Histori akurasi prediksi bisa dilihat user

#### 1.4 Restrained but Expressive
- Satu warna brand (teal) dengan variasi tonal yang kaya, bukan palet pelangi
- Detail kecil yang memberi karakter: colored left-borders, icon containers, tinted backgrounds
- Whitespace dan tipografi yang baik menjadi fondasi, warna menjadi aksen yang purposeful
- Tidak perlu banyak warna untuk terlihat menarik -- depth datang dari elevation, spacing, dan kontras tonal

#### 1.5 Mobile-First, Touch-Friendly
- 87% pelaku UMKM mengakses internet via smartphone (APJII, 2024)
- Semua fitur utama bisa diakses dengan satu tangan
- Target touch area minimal 44x44px

---

## 2. Color Palette

### Design Rationale
Palette dibatasi secara disiplin: **satu warna brand + neutral + semantic**. Tidak ada warna dekoratif tanpa fungsi. Warna harus memperjelas informasi, bukan menambah kebisingan visual. Pendekatan ini terinspirasi oleh produk seperti Stripe, Linear, dan Wise -- clean, profesional, dan mengedepankan konten.

### Brand Color -- Teal Family (Full Spectrum)

```
Teal 50   #F0FDFA   Background section, subtle highlight area
Teal 100  #CCFBF1   Selected item background, tag background, hover states ringan
Teal 200  #99F6E4   Progress bar fill (light), border aksen
Teal 400  #2DD4BF   Badge, icon container background, secondary buttons
Teal 500  #14B8A6   Hover state untuk CTA
Teal 600  #0D9488   ★ Primary -- CTA, navigasi aktif, link, aksen utama
Teal 700  #0F766E   Hover CTA, heading aksen, teks di atas background terang
Teal 800  #115E59   Header gelap, sidebar aktif, strong emphasis
Teal 900  #134E4A   Dark mode aksen, footer background

Gunakan rentang penuh teal ini untuk memberi kedalaman visual tanpa
menambah warna baru. Variasi tonal dari satu hue = kohesif tapi tidak membosankan.
```

### Warm Accent -- Amber (Dual Purpose)

```
Amber 50   #FFFBEB   Background callout/tip
Amber 100  #FEF3C7   Highlighted badge background, "new" tag
Amber 400  #FBBF24   Star rating, featured badge
Amber 500  #F59E0B   Warning semantic + visual accent untuk elemen yang perlu perhatian
Amber 700  #B45309   Warning text

Amber digunakan untuk dua tujuan:
1. Semantic: warning, alert, harga naik
2. Accent: star rating, featured indicator, callout tips
Ini memberikan kehangatan tanpa menambah warna brand baru.
```

### Neutral Colors

```
Slate 900 (Text Primary)
- HEX: #0F172A        Teks utama, heading

Slate 700 (Text Secondary)
- HEX: #334155        Teks pendukung, label

Slate 500 (Text Tertiary)
- HEX: #64748B        Placeholder, caption, disabled

Slate 200 (Border)
- HEX: #E2E8F0        Divider, border card

Slate 50 (Background)
- HEX: #F8FAFC        Background utama

White
- HEX: #FFFFFF        Background card, modal
```

### Semantic Colors

```
Success     #10B981    (Emerald 500)   Harga turun, stok aman, score baik
Warning     #F59E0B    (Amber 500)     Harga naik moderat, stok menipis
Danger      #EF4444    (Red 500)       Supply disruption, harga ekstrem, urgent
Info        #3B82F6    (Blue 500)      Tips, informasi umum

Setiap semantic color juga memiliki light variant untuk background:
Success bg  #ECFDF5    (Emerald 50)
Warning bg  #FFFBEB    (Amber 50)
Danger bg   #FEF2F2    (Red 50)
Info bg     #EFF6FF    (Blue 50)

Kombinasi colored background + colored border-left + colored icon
membuat status cards terasa informatif dan hidup, bukan sekadar teks flat.
```

### Gradient Policy

```
Yang DILARANG:
- Gradient multi-hue (teal → blue, teal → purple, dll.) -- ini ciri khas AI-generic
- Gradient text di mana pun
- Rainbow gradient pada chart, progress bar, atau gauge

Yang DIPERBOLEHKAN (sparingly):
- Subtle monochromatic teal gradient untuk hero section atau CTA besar:
  linear-gradient(135deg, #0F766E 0%, #0D9488 100%)  -- teal dark → teal
- Ambient background gradient yang nyaris tak terlihat:
  linear-gradient(180deg, #F8FAFC 0%, #F0FDFA 100%)  -- slate-50 → teal-50
- Gradient overlay pada gambar/foto untuk readability teks di atasnya

Prinsip: gradient harus monokromatik (satu hue family) dan subtle.
Jika user harus "memperhatikan" untuk melihat gradientnya, itu benar.
Jika gradient langsung menarik mata, itu terlalu kuat.

Cara utama memberi depth:
- Shadow (elevation) untuk hierarki card dan modal
- Border subtle (Slate 200) + border-left berwarna untuk card aksen
- Background layering: Slate 50 (page) → White (card) → Teal 50 (highlighted card)
- Tinted icon containers: ikon di dalam rounded box berwarna soft (teal-50, amber-50)
```

---

## 3. Typography

### Font Stack

```
Primary Font (Headings & UI):
  font-family: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;

  Alasan pemilihan:
  - Plus Jakarta Sans: Font modern buatan desainer Indonesia (Gumpita Rahayu)
  - Geometric sans-serif yang clean dan professional
  - Mendukung karakter Latin lengkap
  - Open source (Google Fonts)

Monospace (Data & Angka):
  font-family: 'JetBrains Mono', 'Fira Code', 'Courier New', monospace;

  Alasan: Angka harga dan data harus mudah dibaca dan aligned
```

### Type Scale

```
Display       36px / 2.25rem    800 (ExtraBold)   Line-height: 1.1    Hero, judul halaman utama
H1            30px / 1.875rem   700 (Bold)        Line-height: 1.2    Judul halaman
H2            24px / 1.5rem     700 (Bold)        Line-height: 1.3    Section heading
H3            20px / 1.25rem    600 (SemiBold)     Line-height: 1.4    Card title, sub-section
H4            16px / 1rem       600 (SemiBold)     Line-height: 1.4    Label utama
Body Large    18px / 1.125rem   400 (Regular)     Line-height: 1.6    Lead paragraph
Body          16px / 1rem       400 (Regular)     Line-height: 1.6    Teks utama
Body Small    14px / 0.875rem   400 (Regular)     Line-height: 1.5    Teks pendukung
Caption       12px / 0.75rem    500 (Medium)      Line-height: 1.4    Label, timestamp
Overline      11px / 0.6875rem  600 (SemiBold)     Line-height: 1.3    Badge, tag (UPPERCASE)
```

### Angka & Harga (Monospace)

```
Price Large   28px / 1.75rem    700 (Bold)        Harga utama di card
Price Medium  20px / 1.25rem    600 (SemiBold)     Harga dalam tabel
Price Small   14px / 0.875rem   500 (Medium)      Harga secondary
```

---

## 4. Iconography

### Icon System

```
Library Utama: Lucide Icons (https://lucide.dev)
Alasan:
  - Open source, konsisten, dan modern
  - Stroke-based (1.5px - 2px) -- clean dan ringan
  - 1000+ icons yang mencakup kebutuhan supply chain
  - Tree-shakeable untuk performa optimal
  - Komunitas aktif, sering update

Ukuran Standar:
  - 16px: Inline dengan teks, badge
  - 20px: Navigasi, button icon
  - 24px: Card header, list item
  - 32px: Feature highlight
  - 48px: Empty state, onboarding
```

### Icon Mapping per Fitur

```
Supply Chain & Bahan Baku:
  Package           -> Bahan baku / produk
  Truck             -> Pengiriman / logistik
  Warehouse         -> Stok / gudang
  MapPin            -> Lokasi supplier
  Link              -> Rantai pasok
  ShoppingCart       -> Pembelian bahan baku
  Scale             -> Kualitas / standar

Analitik & Data:
  TrendingUp        -> Harga naik / tren positif
  TrendingDown      -> Harga turun / tren negatif
  BarChart3         -> Dashboard / statistik
  LineChart         -> Time series / forecasting
  Target            -> Prediksi / akurasi
  Activity          -> Tren / pergerakan data

  Catatan: Hindari ikon "Sparkles", "Brain", "Wand" dan sejenisnya
  yang terlalu identik dengan branding AI generik. Gunakan ikon yang
  merepresentasikan fungsi konkret (chart, target, trend), bukan konsep abstrak.

Keuangan & Credit:
  CreditCard        -> Pembiayaan
  BadgeCheck        -> Verifikasi / credit score
  Wallet            -> Keuangan UMKM
  PiggyBank         -> Tabungan / efisiensi biaya
  CircleDollarSign  -> Harga / pricing

Alert & Status:
  AlertTriangle     -> Warning / risiko supply
  Bell              -> Notifikasi
  ShieldCheck       -> Aman / terverifikasi
  Clock             -> Waktu / deadline
  CircleCheck       -> Completed / success

Navigasi:
  LayoutDashboard   -> Dashboard
  Search            -> Pencarian
  Settings          -> Pengaturan
  User              -> Profil
  HelpCircle        -> Bantuan
```

### Custom Illustrations Style
- Style: **Flat illustration** dengan sentuhan isometrik ringan
- Warna: teal spectrum (teal-200 sampai teal-800) + amber accent untuk warmth + slate untuk shadow/depth
- Digunakan untuk: empty states, onboarding, error pages, hero section landing page
- Referensi style: unDraw.co atau Storyset.com dengan kustomisasi warna brand
- Subject matter: aktivitas bisnis konkret -- orang berjualan di pasar, gudang dengan barang, truk pengiriman, orang melihat chart di laptop. Hindari imagery "robot", "otak digital", atau "jaringan neural".

---

## 5. Component Design Tokens

### Spacing Scale (8px base)

```
space-0     0px
space-1     4px       Padding ikon kecil
space-2     8px       Gap antar elemen inline
space-3     12px      Padding badge, gap list
space-4     16px      Padding card internal
space-5     20px      Gap antar section kecil
space-6     24px      Padding card utama
space-8     32px      Gap antar section
space-10    40px      Padding halaman mobile
space-12    48px      Gap antar section besar
space-16    64px      Padding halaman desktop
```

### Border Radius

```
radius-sm    6px      Badge, tag, small button
radius-md    8px      Input field, button
radius-lg    12px     Card, dropdown
radius-xl    16px     Modal, bottom sheet
radius-2xl   20px     Hero card, featured section
radius-full  9999px   Avatar, circular badge, pill button
```

### Shadows (Elevation)

```
shadow-sm     0 1px 2px rgba(15, 23, 42, 0.05)
              Card biasa, input focus

shadow-md     0 4px 6px -1px rgba(15, 23, 42, 0.07),
              0 2px 4px -2px rgba(15, 23, 42, 0.05)
              Card hover, dropdown

shadow-lg     0 10px 15px -3px rgba(15, 23, 42, 0.08),
              0 4px 6px -4px rgba(15, 23, 42, 0.04)
              Modal, floating action

shadow-xl     0 20px 25px -5px rgba(15, 23, 42, 0.10),
              0 8px 10px -6px rgba(15, 23, 42, 0.05)
              Overlay, toast notification
```

### Visual Personality Patterns

Pola-pola ini memberi karakter pada UI tanpa menambah warna baru:

```
1. Tinted Icon Containers
   Ikon di dalam rounded box dengan background berwarna soft.
   Contoh: ikon Package di dalam box teal-50, ikon AlertTriangle di dalam box amber-50
   → Memberikan visual anchor dan membantu scanning

2. Colored Left-Border Cards
   Card putih biasa + border-left 3px berwarna sesuai konteks.
   - Teal: info/rekomendasi dari sistem
   - Amber: warning/perhatian
   - Emerald: success/positif
   - Red: urgent/danger
   → Seperti callout block di Notion, informatif tanpa berlebihan

3. Background Layering (3 levels)
   Page (Slate 50) → Card (White) → Highlighted area (Teal 50/Amber 50)
   → Menciptakan depth tanpa shadow berlebihan

4. Badge & Tag dengan Character
   - Rounded-full pills dengan background tinted + teks berwarna
   - Contoh: bg-teal-100 + text-teal-700 untuk "Terverifikasi"
   - Contoh: bg-amber-100 + text-amber-700 untuk "Harga Naik"

5. Data-Driven Color
   Angka positif: text emerald-600
   Angka negatif: text red-500
   Angka netral: text slate-500
   → Angka langsung "bicara" melalui warna tanpa badge tambahan

6. Hover & Interactive States
   Card: hover → shadow-md + border-teal-200 (subtle teal tint on border)
   Button primary: hover → teal-700 (darken)
   List item: hover → bg-teal-50 (tinted row)
   → Setiap elemen interaktif harus memberi feedback visual
```

---

## 6. UI Theme & Mode

### Light Mode (Default & Satu-satunya untuk MVP)
- Background utama: Slate 50 (#F8FAFC) -- atau subtle gradient ke Teal 50 (#F0FDFA)
- Card background: White (#FFFFFF)
- Text: Slate 900 (#0F172A)
- Aksen: Teal (#0D9488)
- Featured cards/sections boleh menggunakan Teal 50 background untuk emphasis

### Dark Mode (Opsional, tidak diprioritaskan)
- Jika diimplementasikan, gunakan prinsip yang sama: warna solid, tanpa gradient
- Background utama: Slate 900 (#0F172A)
- Card background: Slate 800 (#1E293B)
- Text: Slate 100 (#F1F5F9)
- Aksen: Teal 400 (#2DD4BF) -- lebih terang untuk kontras

### Responsive Breakpoints

```
Mobile S      320px     Smartphone kecil
Mobile M      375px     iPhone standard
Mobile L      425px     Smartphone besar
Tablet        768px     iPad, tablet
Laptop        1024px    Laptop kecil
Desktop       1280px    Desktop standard
Desktop L     1440px    Monitor besar
```

---

## 7. Motion & Animation

### Principles
- **Purposeful**: Animasi hanya untuk memberi feedback, bukan dekorasi
- **Quick**: Durasi 150-300ms, jangan buat user menunggu
- **Natural**: Ease-out untuk masuk, ease-in untuk keluar

### Tokens

```
duration-fast       150ms     Hover, focus, toggle
duration-normal     250ms     Page transition, modal open
duration-slow       350ms     Complex animation, chart render

easing-default      cubic-bezier(0.4, 0, 0.2, 1)     Standard
easing-in           cubic-bezier(0.4, 0, 1, 1)         Exit
easing-out          cubic-bezier(0, 0, 0.2, 1)         Enter
easing-bounce       cubic-bezier(0.34, 1.56, 0.64, 1)  Celebration/success
```

### Penggunaan Spesifik
- **Harga berubah**: Number counter animation (150ms) + warna flash hijau/merah
- **Chart loading**: Skeleton shimmer -> data fade-in (250ms)
- **Card hover**: Subtle lift shadow (150ms ease-out)
- **Page transition**: Fade + slight slide-up (250ms)
- **Success action**: Checkmark draw animation + subtle scale bounce
- **Score/gauge animation**: Animated fill dari 0 ke target value (350ms ease-out) -- memberi "reveal moment" yang satisfying
- **Number count-up**: Angka besar (harga, skor) count-up dari 0 saat pertama muncul (300ms)
- **Chart line draw**: Line chart menggambar dari kiri ke kanan saat load (500ms) -- membuat data terasa "hidup"
- **Staggered card entrance**: Cards muncul satu per satu dengan delay 50-100ms -- memberikan ritme visual
- **Hindari**: Confetti, particle effects, glowing/pulsing borders, gradient shimmer -- ini terasa "AI demo"

---

## 8. Data Visualization Style

### Chart Colors (berurutan, curated palette)

```
Series 1    #0D9488    Teal 600    Primary data -- selalu digunakan pertama
Series 2    #64748B    Slate 500   Secondary/comparison -- netral, tidak compete
Series 3    #F59E0B    Amber 500   Highlight -- menarik perhatian ke data penting
Series 4    #2DD4BF    Teal 400    Lighter primary -- untuk related/sub-data
Series 5    #1E3A5F    Navy 800    Distinct alternative -- ketika butuh hue berbeda yang tetap profesional
Series 6    #94A3B8    Slate 400   Baseline/average -- paling subtle

Prinsip:
- 3 warna pertama sudah cukup untuk 90% kebutuhan chart
- Navy (#1E3A5F) hadir sebagai alternatif ketika teal variants terlalu mirip
- Hindari violet, pink, dan warna-warna "dashboard AI" yang tidak punya
  alasan fungsional. Setiap warna di chart harus bisa dijustifikasi.
```

### Chart Guidelines
- Library: **Recharts** (React) atau **Chart.js**
- Selalu mulai Y-axis dari 0 (kecuali ada alasan kuat)
- Gunakan tooltip yang informatif (value + tanggal + perubahan %)
- Line chart untuk time series (harga, demand)
- Bar chart untuk perbandingan (antar supplier, antar produk)
- Gauge/radial untuk skor (credit score, readiness score) -- gunakan segmen warna solid, bukan gradient
- Heatmap untuk peta intensitas (geografis)
- Prediksi/forecast: dashed line (teal atau navy) + confidence band (teal/10% opacity). Boleh gunakan warna berbeda dari historis selama masih dalam palette.

### Number Formatting (Indonesia)
```
Mata uang:    Rp 1.250.000
Persentase:   +12,5%
Berat:        500 kg
Tanggal:      15 Mar 2026
Waktu:        14:30 WIB
```
