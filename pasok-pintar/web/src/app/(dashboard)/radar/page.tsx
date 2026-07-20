"use client";

import { ArrowDownRight, ArrowUpRight, Eye, Minus, TrendingUp } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { Line, LineChart, ResponsiveContainer, YAxis } from "recharts";

import { Card, cn } from "@/components/ui/primitives";
import { formatPercent, formatRupiah } from "@/lib/format";
import {
  type CommodityCard,
  useCommodityGrid,
  useRegions,
} from "@/lib/queries/radar";
import { useAuthStore } from "@/stores/auth";

function DeltaBadge({ pct, label }: { pct: number | null; label?: string }) {
  if (pct === null)
    return (
      <span className="inline-flex flex-col items-end gap-0.5">
        {label && <span className="text-[11px] text-slate-500">{label}</span>}
        <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2 py-0.5 text-xs font-semibold text-slate-500">
          <Minus className="h-3 w-3" aria-hidden /> -
        </span>
      </span>
    );
  const up = pct > 0;
  const flat = Math.abs(pct) < 0.05;
  return (
    <span className="inline-flex flex-col items-end gap-0.5">
      {label && <span className="text-[11px] text-slate-500">{label}</span>}
      <span
        className={cn(
          "inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-semibold",
          flat
            ? "bg-slate-100 text-slate-600"
            : up
              ? "bg-red-50 text-red-700"
              : "bg-emerald-50 text-emerald-700",
        )}
      >
        {flat ? (
          <Minus className="h-3 w-3" aria-hidden />
        ) : up ? (
          <ArrowUpRight className="h-3 w-3" aria-hidden />
        ) : (
          <ArrowDownRight className="h-3 w-3" aria-hidden />
        )}
        {formatPercent(pct)}
      </span>
    </span>
  );
}

function CommodityGridCard({ card, region }: { card: CommodityCard; region: string }) {
  return (
    <Link href={`/radar/${card.slug}?region=${encodeURIComponent(region)}`}>
      <Card className="h-full transition-shadow hover:shadow-md hover:border-pasok-200">
        <div className="flex items-start justify-between gap-2">
          <div>
            <h3 className="text-sm font-semibold text-slate-800">{card.name}</h3>
            <p className="text-xs text-slate-400">{card.category}</p>
          </div>
          <DeltaBadge pct={card.delta_1d_pct} label="1 hari" />
        </div>
        <p className="mt-3 font-mono text-lg font-bold text-slate-900">
          {formatRupiah(card.latest_price)}
          <span className="ml-1 text-xs font-normal text-slate-400">/{card.unit}</span>
        </p>
        <div className="mt-2 h-10" aria-hidden>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={card.sparkline}>
              <YAxis hide domain={["dataMin", "dataMax"]} />
              <Line
                type="monotone"
                dataKey="price"
                stroke="#0d9488"
                strokeWidth={1.5}
                dot={false}
                isAnimationActive={false}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <div className="mt-2 flex items-center justify-between">
          <span className="text-xs text-slate-400">7 hari</span>
          <DeltaBadge pct={card.delta_7d_pct} />
        </div>
      </Card>
    </Link>
  );
}

export default function RadarPage() {
  const user = useAuthStore((s) => s.user);
  const regions = useRegions();
  const defaultRegion =
    regions.data?.some((r) => r.city === user?.city) && user?.city
      ? user.city
      : "Bandung";
  const [region, setRegion] = useState<string | null>(null);
  const selected = region ?? defaultRegion;
  const grid = useCommodityGrid(selected);

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <header className="fade-up flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">PasokRadar</h1>
          <p className="mt-1 text-sm text-slate-500">
            Harga pasar tradisional harian + prediksi AI ·{" "}
            <span className="font-medium">Sumber: PIHPS Bank Indonesia</span>
          </p>
        </div>
        <label className="flex items-center gap-2 text-sm text-slate-600">
          Wilayah
          <select
            value={selected}
            onChange={(e) => setRegion(e.target.value)}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:outline-2 focus:outline-pasok-600"
          >
            {(regions.data ?? []).map((r) => (
              <option key={r.city} value={r.city}>
                {r.city}
              </option>
            ))}
          </select>
        </label>
      </header>

      {/* Summary Stats Row */}
      {grid.data && grid.data.length > 0 && (
        <section
          aria-label="Ringkasan harga"
          className="grid grid-cols-2 gap-4 lg:grid-cols-4 fade-up fade-up-1"
        >
          {/* Avg Price */}
          <Card className="p-5">
            <div className="mb-3 flex items-center gap-3">
              <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-pasok-50">
                <TrendingUp className="h-5 w-5 text-pasok-600" aria-hidden />
              </span>
              <p className="text-xs text-slate-500">Rata-rata Harga</p>
            </div>
            <p className="font-mono text-2xl font-extrabold text-slate-900">
              {formatRupiah(
                Math.round(
                  grid.data.reduce((sum, c) => sum + c.latest_price, 0) / grid.data.length,
                ),
              )}
            </p>
            <p className="mt-1 text-xs text-slate-500">{grid.data.length} komoditas</p>
          </Card>

          {/* Items Tracked */}
          <Card className="p-5">
            <div className="mb-3 flex items-center gap-3">
              <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-amber-50">
                <Eye className="h-5 w-5 text-amber-600" aria-hidden />
              </span>
              <p className="text-xs text-slate-500">Item Dipantau</p>
            </div>
            <p className="font-mono text-2xl font-extrabold text-slate-900">{grid.data.length}</p>
            <p className="mt-1 text-xs text-slate-500">Wilayah {selected}</p>
          </Card>

          {/* Trending Up Count */}
          <Card className="p-5">
            <div className="mb-3 flex items-center gap-3">
              <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-red-50">
                <ArrowUpRight className="h-5 w-5 text-red-500" aria-hidden />
              </span>
              <p className="text-xs text-slate-500">Harga Naik (7h)</p>
            </div>
            <p className="font-mono text-2xl font-extrabold text-slate-900">
              {grid.data.filter((c) => (c.delta_7d_pct ?? 0) > 0).length}
            </p>
            <p className="mt-1 text-xs text-slate-500">
              {Math.round(
                (grid.data.filter((c) => (c.delta_7d_pct ?? 0) > 0).length / grid.data.length) *
                  100,
              )}
              % dari total
            </p>
          </Card>

          {/* Trending Down Count */}
          <Card className="p-5">
            <div className="mb-3 flex items-center gap-3">
              <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-50">
                <ArrowDownRight className="h-5 w-5 text-emerald-600" aria-hidden />
              </span>
              <p className="text-xs text-slate-500">Harga Turun (7h)</p>
            </div>
            <p className="font-mono text-2xl font-extrabold text-slate-900">
              {grid.data.filter((c) => (c.delta_7d_pct ?? 0) < 0).length}
            </p>
            <p className="mt-1 text-xs text-slate-500">
              {Math.round(
                (grid.data.filter((c) => (c.delta_7d_pct ?? 0) < 0).length / grid.data.length) *
                  100,
              )}
              % dari total
            </p>
          </Card>
        </section>
      )}

      {grid.isLoading && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, i) => (
            <Card key={i} className="h-40 animate-pulse bg-slate-100" />
          ))}
        </div>
      )}
      {grid.isError && (
        <Card className="border-red-200 bg-red-50 text-sm text-red-700">
          Gagal memuat data harga. Coba muat ulang halaman.
        </Card>
      )}
      {grid.data && grid.data.length === 0 && (
        <Card className="text-sm text-slate-500">
          Belum ada data harga untuk wilayah ini.
        </Card>
      )}
      {grid.data && grid.data.length > 0 && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {grid.data.map((card) => (
            <CommodityGridCard key={card.slug} card={card} region={selected} />
          ))}
        </div>
      )}
    </div>
  );
}
