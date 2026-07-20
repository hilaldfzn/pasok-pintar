"use client";

import {
  ArrowRight,
  Award,
  Banknote,
  BarChart3,
  Globe,
  Handshake,
  LineChart,
  Package,
  PlayCircle,
  Radio,
  Target,
  TrendingDown,
  TrendingUp,
  Zap,
} from "lucide-react";
import Link from "next/link";

import { formatPercent, formatRupiah } from "@/lib/format";
import { useCommodityGrid } from "@/lib/queries/radar";
import { usePublicStats } from "@/lib/queries/stats";

const FEATURES = [
  {
    icon: LineChart,
    name: "PasokRadar",
    desc: "Prediksi harga bahan baku 7–30 hari dari data resmi PIHPS Bank Indonesia, lengkap dengan rekomendasi waktu beli.",
    href: "/radar",
  },
  {
    icon: Handshake,
    name: "PasokMitra",
    desc: "Temukan supplier terbaik lewat skor transparan: jarak, harga, rating, ketersediaan, dan reliabilitas.",
    href: "/mitra",
  },
  {
    icon: Target,
    name: "PasokTarget",
    desc: "Unggah data penjualan, dapatkan prediksi permintaan mingguan dan kalkulasi kebutuhan bahan baku otomatis.",
    href: "/target",
  },
  {
    icon: Banknote,
    name: "PasokModal",
    desc: "Simulasi skor kredit self-assessment dari rekam jejak operasional - langkah awal menuju pembiayaan formal.",
    href: "/modal",
  },
];

const BENEFITS = [
  { icon: BarChart3, title: "Data-driven decisions", desc: "Keputusan berbasis data, bukan tebakan" },
  { icon: Award, title: "Akurasi tinggi", desc: "Model AI dengan akurasi 85-90%" },
  { icon: Globe, title: "Siap ekspor", desc: "Assessment kesiapan pasar luar negeri" },
];

function DashboardPreview() {
  const stats = usePublicStats();

  return (
    <div className="fade-up fade-up-2">
      <div className="relative rounded-2xl border border-slate-200 bg-white p-6 shadow-xl">
        <div className="mb-5 flex items-center justify-between">
          <div>
            <div className="flex items-center gap-2">
              <p className="text-xs text-slate-500">Dashboard Preview</p>
              <span className="rounded bg-slate-100 px-2 py-0.5 text-xs font-semibold text-slate-500">
                {stats.isLoading ? "Loading..." : "Live Data"}
              </span>
            </div>
            <p className="font-mono text-xl font-bold">
              Platform Stats
              <span className="ml-2 text-xs text-pasok-600">Real-time</span>
            </p>
          </div>
          <div className="rounded-full bg-pasok-100 px-3 py-1 text-xs font-bold text-pasok-700">
            Akurasi {stats.data?.forecast_accuracy_pct ?? 87}%
          </div>
        </div>
        <svg viewBox="0 0 400 120" className="mb-5 w-full">
          <line x1="0" y1="30" x2="400" y2="30" stroke="#F1F5F9" strokeWidth="1" />
          <line x1="0" y1="60" x2="400" y2="60" stroke="#F1F5F9" strokeWidth="1" />
          <line x1="0" y1="90" x2="400" y2="90" stroke="#F1F5F9" strokeWidth="1" />
          <path
            d="M0,95 L40,85 L80,88 L120,75 L160,70 L200,58 L240,55 L260,50"
            fill="none"
            stroke="#0D9488"
            strokeWidth="2.5"
            strokeLinecap="round"
          />
          <path
            d="M260,50 L300,42 L340,35 L380,28"
            fill="none"
            stroke="#0D9488"
            strokeWidth="2.5"
            strokeDasharray="6 4"
            strokeLinecap="round"
          />
          <path
            d="M260,50 L300,42 L340,35 L380,28 L380,45 L340,48 L300,52 L260,55 Z"
            fill="#0D9488"
            opacity="0.08"
          />
          <circle cx="260" cy="50" r="4" fill="white" stroke="#0D9488" strokeWidth="2" />
        </svg>
        <div className="grid grid-cols-3 gap-3">
          <div className="rounded-lg bg-slate-50 p-3 text-center">
            <p className="text-xs text-slate-500">Avg Credit Score</p>
            <p className="font-mono text-lg font-bold text-pasok-700">
              {stats.isLoading ? "..." : stats.data?.avg_credit_score ?? "N/A"}
            </p>
          </div>
          <div className="rounded-lg bg-slate-50 p-3 text-center">
            <p className="text-xs text-slate-500">Avg Demand</p>
            <p className="font-mono text-lg font-bold">
              {stats.isLoading ? "..." : stats.data?.avg_weekly_demand ? `~${stats.data.avg_weekly_demand} unit` : "N/A"}
            </p>
          </div>
          <div className="rounded-lg bg-slate-50 p-3 text-center">
            <p className="text-xs text-slate-500">Active Alerts</p>
            <p className="font-mono text-lg font-bold text-amber-500">
              {stats.isLoading ? "..." : stats.data?.total_active_alerts ?? 0}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

function PriceTicker() {
  const grid = useCommodityGrid("Bandung");

  if (grid.isLoading || !grid.data || grid.data.length === 0) {
    return (
      <div className="border-t border-slate-200 bg-white/60 backdrop-blur-sm">
        <div className="flex items-center">
          <div className="shrink-0 bg-pasok-600 px-4 py-3 text-xs font-bold text-white flex items-center gap-1.5">
            <Radio className="h-3.5 w-3.5" aria-hidden />
            HARGA LIVE
          </div>
          <div className="flex-1 px-6 py-3 text-xs text-slate-400">
            Memuat harga terkini...
          </div>
        </div>
      </div>
    );
  }

  // Duplicate for seamless loop
  const items = [...grid.data.slice(0, 10), ...grid.data.slice(0, 10)];

  return (
    <div className="border-t border-slate-200 bg-white/60 backdrop-blur-sm overflow-hidden">
      <div className="flex items-center">
        <div className="z-10 shrink-0 bg-pasok-600 px-4 py-3 text-xs font-bold text-white flex items-center gap-1.5">
          <Radio className="h-3.5 w-3.5" aria-hidden />
          HARGA LIVE
        </div>
        <div className="overflow-hidden flex-1">
          <div className="ticker-track flex items-center gap-8 py-3 whitespace-nowrap" style={{ width: "max-content" }}>
            {items.map((item, idx) => (
              <div key={`${item.slug}-${idx}`} className="flex items-center gap-8">
                <div className="flex items-center gap-2 px-2">
                  <span className="text-xs text-slate-500">{item.name}</span>
                  <span className="font-mono text-xs font-bold text-slate-900">
                    {formatRupiah(item.latest_price)}/{item.unit}
                  </span>
                  {item.delta_1d_pct !== null && (
                    <span
                      className={`text-xs font-semibold ${
                        item.delta_1d_pct > 0 ? "text-red-500" : "text-emerald-600"
                      }`}
                    >
                      {item.delta_1d_pct > 0 ? "▲" : "▼"} {formatPercent(Math.abs(item.delta_1d_pct))}
                    </span>
                  )}
                </div>
                <span className="text-slate-200">|</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white">
      {/* Navbar */}
      <nav className="sticky top-0 z-50 border-b border-slate-100 bg-white/90 backdrop-blur">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-6">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-pasok-800">
              <Package className="h-4 w-4 text-white" aria-hidden />
            </div>
            <span className="text-lg font-bold tracking-tight">
              Pasok<span className="text-pasok-600">Pintar</span>
            </span>
          </div>
          <div className="hidden items-center gap-8 text-sm font-medium text-slate-600 md:flex">
            <a href="#fitur" className="transition-colors hover:text-slate-900">
              Fitur
            </a>
            <a href="#manfaat" className="transition-colors hover:text-slate-900">
              Manfaat
            </a>
            <a href="https://github.com/hilaldfzn/pasok-pintar" target="_blank" rel="noreferrer" className="transition-colors hover:text-slate-900">
              GitHub
            </a>
          </div>
          <div className="flex items-center gap-3">
            <Link
              href="/login"
              className="px-3 py-2 text-sm font-semibold text-slate-700 hover:text-slate-900"
            >
              Masuk
            </Link>
            <Link
              href="/register"
              className="rounded-lg bg-pasok-600 px-4 py-2 text-sm font-semibold text-white transition-colors hover:bg-pasok-700"
            >
              Mulai Gratis
            </Link>
          </div>
        </div>
      </nav>

      <main>
        {/* Hero */}
        <section
          className="relative overflow-hidden"
          style={{ background: "linear-gradient(180deg, #F8FAFC 0%, #F0FDFA 100%)" }}
        >
          <div className="mx-auto max-w-7xl px-6 py-20 lg:py-28">
            <div className="grid items-center gap-12 lg:grid-cols-2">
              <div className="fade-up">
                <div className="mb-6 inline-flex items-center gap-2 rounded-full bg-pasok-100 px-3 py-1.5 text-xs font-semibold text-pasok-700">
                  <Zap className="h-3.5 w-3.5" aria-hidden />
                  Platform Supply Chain Cerdas untuk UMKM
                </div>
                <h1 className="mb-5 text-4xl font-extrabold leading-tight tracking-tight text-slate-900 lg:text-5xl">
                  Dari Bahan Baku Sampai Ekspor, Semua Terpantau &amp; Terprediksi
                </h1>
                <p className="mb-8 max-w-lg text-lg leading-relaxed text-slate-600">
                  Platform AI yang membantu UMKM Indonesia mengoptimalkan supply chain
                  dengan data alternatif dan predictive analytics - dari pengadaan
                  bahan baku hingga akses pasar.
                </p>
                <div className="mb-4 flex flex-wrap gap-3">
                  <Link
                    href="/register"
                    className="inline-flex items-center gap-2 rounded-lg bg-pasok-600 px-6 py-3 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-pasok-700"
                  >
                    Mulai Gratis
                    <ArrowRight className="h-4 w-4" aria-hidden />
                  </Link>
                  <Link
                    href="/dashboard"
                    className="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-6 py-3 text-sm font-semibold text-slate-700 transition-colors hover:bg-slate-50"
                  >
                    <PlayCircle className="h-4 w-4" aria-hidden />
                    Lihat Demo
                  </Link>
                </div>
                <p className="text-xs text-slate-400">
                  Gratis untuk UMKM · Tanpa kartu kredit · Setup 5 menit
                </p>
              </div>

              {/* Dashboard Preview Card */}
              <DashboardPreview />
            </div>
          </div>

          {/* Price Ticker */}
          <PriceTicker />
        </section>

        {/* Features */}
        <section id="fitur" aria-label="Fitur" className="border-t border-slate-100 bg-slate-50">
          <div className="mx-auto max-w-7xl px-6 py-16">
            <div className="mb-12 text-center">
              <h2 className="text-3xl font-extrabold text-slate-900">
                4 Pilar Supply Chain Intelligence
              </h2>
              <p className="mx-auto mt-3 max-w-2xl text-slate-600">
                Platform lengkap untuk mengoptimalkan setiap tahap supply chain UMKM Anda
              </p>
            </div>
            <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
              {FEATURES.map(({ icon: Icon, name, desc, href }) => (
                <Link
                  key={name}
                  href={href}
                  className="group rounded-xl border border-slate-200 bg-white p-6 transition-all hover:border-pasok-200 hover:shadow-lg"
                >
                  <span className="inline-block rounded-lg bg-pasok-50 p-2.5 transition-colors group-hover:bg-pasok-100">
                    <Icon className="h-6 w-6 text-pasok-700" aria-hidden />
                  </span>
                  <h3 className="mt-4 text-lg font-bold text-slate-900">{name}</h3>
                  <p className="mt-2 text-sm leading-relaxed text-slate-500">{desc}</p>
                </Link>
              ))}
            </div>
          </div>
        </section>

        {/* Benefits */}
        <section id="manfaat" className="border-t border-slate-100 bg-white">
          <div className="mx-auto max-w-7xl px-6 py-16">
            <div className="mb-12 text-center">
              <h2 className="text-3xl font-extrabold text-slate-900">
                Kenapa PasokPintar?
              </h2>
              <p className="mx-auto mt-3 max-w-2xl text-slate-600">
                Dirancang khusus untuk tantangan supply chain UMKM Indonesia
              </p>
            </div>
            <div className="grid gap-8 sm:grid-cols-3">
              {BENEFITS.map(({ icon: Icon, title, desc }) => (
                <div key={title} className="text-center">
                  <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-pasok-50">
                    <Icon className="h-8 w-8 text-pasok-600" aria-hidden />
                  </div>
                  <h3 className="text-lg font-bold text-slate-900">{title}</h3>
                  <p className="mt-2 text-sm text-slate-600">{desc}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* CTA */}
        <section className="border-t border-slate-100 bg-gradient-to-br from-pasok-50 to-white">
          <div className="mx-auto max-w-4xl px-6 py-20 text-center">
            <h2 className="text-3xl font-extrabold text-slate-900">
              Siap Tingkatkan Efisiensi Supply Chain Anda?
            </h2>
            <p className="mx-auto mt-4 max-w-xl text-lg text-slate-600">
              Bergabung dengan UMKM Indonesia yang sudah mengoptimalkan bisnis mereka
              dengan PasokPintar
            </p>
            <div className="mt-8 flex flex-wrap justify-center gap-3">
              <Link
                href="/register"
                className="inline-flex items-center gap-2 rounded-lg bg-pasok-600 px-8 py-4 text-base font-semibold text-white shadow-sm transition-colors hover:bg-pasok-700"
              >
                Mulai Gratis Sekarang
                <ArrowRight className="h-5 w-5" aria-hidden />
              </Link>
            </div>
            <p className="mt-4 text-sm text-slate-400">
              Tidak perlu kartu kredit · Siap pakai dalam 5 menit
            </p>
          </div>
        </section>
      </main>

      <footer className="border-t border-slate-100 bg-slate-50">
        <div className="mx-auto max-w-7xl px-6 py-8">
          <div className="flex flex-col items-center justify-between gap-4 sm:flex-row">
            <div className="flex items-center gap-2">
              <div className="flex h-6 w-6 items-center justify-center rounded bg-pasok-800">
                <Package className="h-3 w-3 text-white" aria-hidden />
              </div>
              <span className="text-sm font-bold">
                Pasok<span className="text-pasok-600">Pintar</span>
              </span>
            </div>
            <p className="text-center text-sm text-slate-500">
              Tim S0197 · PIDI-DIGDAYA X Hackathon 2026 (Bank Indonesia × OJK)
            </p>
            <div className="flex items-center gap-4 text-sm text-slate-500">
              <a href="https://github.com/hilaldfzn/pasok-pintar" target="_blank" rel="noreferrer" className="hover:text-slate-900">
                GitHub
              </a>
            </div>
          </div>
        </div>
      </footer>

      <style jsx>{`
        @keyframes ticker {
          0% {
            transform: translateX(0);
          }
          100% {
            transform: translateX(-50%);
          }
        }
        .ticker-track {
          animation: ticker 30s linear infinite;
        }
        .ticker-track:hover {
          animation-play-state: paused;
        }
      `}</style>
    </div>
  );
}
