"use client";

import {
  AlertTriangle,
  BarChart3,
  Bell,
  Package,
  ShieldCheck,
  Target,
  TrendingDown,
  TrendingUp,
} from "lucide-react";
import Link from "next/link";

import { Badge, Card, Skeleton } from "@/components/ui/primitives";
import { formatPercent, formatRelative, formatRupiah } from "@/lib/format";
import { useCreditScore } from "@/lib/queries/modal";
import { type CommodityCard, useCommodityGrid, useRegions } from "@/lib/queries/radar";
import { type AlertItem, useAlerts, useAlertSummary } from "@/lib/queries/siaga";
import { useSalesSummary } from "@/lib/queries/target";
import { useAuthStore } from "@/stores/auth";

export default function DashboardPage() {
  const user = useAuthStore((s) => s.user);

  // Data queries
  const regions = useRegions();
  const defaultRegion =
    regions.data?.some((r) => r.city === user?.city) && user?.city ? user.city : "Bandung";
  const grid = useCommodityGrid(defaultRegion);
  const creditScore = useCreditScore();
  const alertSummary = useAlertSummary(true);
  const alerts = useAlerts();
  const salesSummary = useSalesSummary();

  // Time-of-day greeting
  const hour = new Date().getHours();
  const salam =
    hour < 11
      ? "Selamat pagi"
      : hour < 15
        ? "Selamat siang"
        : hour < 19
          ? "Selamat sore"
          : "Selamat malam";

  // Derive dashboard data from queries
  const topCommodities = grid.data?.slice(0, 3) ?? [];
  const recentAlerts = alerts.data?.slice(0, 3) ?? [];
  const totalAlerts = alertSummary.data?.unread ?? 0;
  const alertBreakdown = alertSummary.data
    ? {
        critical: alertSummary.data.critical,
        warning: alertSummary.data.warning,
      }
    : { critical: 0, warning: 0 };

  // Sales summary for demand stat
  const hasSalesData = (salesSummary.data?.total_rows ?? 0) > 0;
  const latestProduct = salesSummary.data?.products[0]?.product;

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      {/* Greeting */}
      <header className="fade-up">
        <h1 className="text-xl font-bold text-slate-900">
          {salam}, {user?.business_name ?? "UMKM"}!
        </h1>
        <p className="text-sm text-slate-500">
          {user?.city && user?.province
            ? `${user.city}, ${user.province}`
            : "Dashboard PasokPintar Anda"}
        </p>
      </header>

      {/* 4-Stat Summary Row */}
      <section aria-label="Ringkasan" className="grid grid-cols-2 gap-4 md:grid-cols-4">
        {/* Stat 1: Skor Kredit */}
        <Card className="p-5 fade-up">
          <div className="mb-3 flex items-center justify-between">
            <p className="text-xs text-slate-500">Skor Kredit</p>
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-pasok-50">
              <ShieldCheck className="h-4 w-4 text-pasok-600" aria-hidden />
            </span>
          </div>
          {creditScore.isLoading ? (
            <Skeleton className="h-10 w-20" />
          ) : creditScore.data ? (
            <>
              <p className="font-mono text-3xl font-extrabold text-pasok-700">
                {creditScore.data.score}
              </p>
              <div className="mt-1 flex items-center gap-2">
                <Badge variant="teal">{creditScore.data.band}</Badge>
              </div>
            </>
          ) : (
            <div className="py-2">
              <Link
                href="/modal"
                className="text-sm font-medium text-pasok-600 hover:underline"
              >
                Hitung skor Anda →
              </Link>
            </div>
          )}
        </Card>

        {/* Stat 2: Alert Aktif */}
        <Card className="p-5 fade-up fade-up-1">
          <div className="mb-3 flex items-center justify-between">
            <p className="text-xs text-slate-500">Alert Aktif</p>
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-red-50">
              <AlertTriangle className="h-4 w-4 text-red-500" aria-hidden />
            </span>
          </div>
          {alertSummary.isLoading ? (
            <Skeleton className="h-10 w-12" />
          ) : (
            <>
              <p className="font-mono text-3xl font-extrabold">{totalAlerts}</p>
              {totalAlerts > 0 && (
                <div className="mt-1 flex items-center gap-2">
                  {alertBreakdown.critical > 0 && (
                    <Badge variant="red" className="text-[10px]">
                      {alertBreakdown.critical} High
                    </Badge>
                  )}
                  {alertBreakdown.warning > 0 && (
                    <Badge variant="amber" className="text-[10px]">
                      {alertBreakdown.warning} Medium
                    </Badge>
                  )}
                </div>
              )}
            </>
          )}
        </Card>

        {/* Stat 3: Harga Bahan Utama */}
        <Card className="p-5 fade-up fade-up-2">
          <div className="mb-3 flex items-center justify-between">
            <p className="text-xs text-slate-500">Harga Bahan Utama</p>
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-amber-50">
              <TrendingUp className="h-4 w-4 text-amber-600" aria-hidden />
            </span>
          </div>
          {grid.isLoading ? (
            <Skeleton className="h-10 w-32" />
          ) : topCommodities.length > 0 ? (
            <>
              <p className="font-mono text-2xl font-extrabold">
                {formatRupiah(topCommodities[0].latest_price)}
                <span className="text-sm font-medium text-slate-500">/{topCommodities[0].unit}</span>
              </p>
              <div className="mt-1 flex items-center gap-1">
                <span className="truncate text-sm text-slate-500">
                  {topCommodities[0].name}
                </span>
                <span className="text-xs font-medium text-red-600">
                  {formatPercent(topCommodities[0].delta_7d_pct ?? 0)}
                </span>
              </div>
            </>
          ) : (
            <p className="py-2 text-sm text-slate-400">Belum ada data</p>
          )}
        </Card>

        {/* Stat 4: Status Data Penjualan (for Demand Forecast readiness) */}
        <Card className="p-5 fade-up fade-up-3">
          <div className="mb-3 flex items-center justify-between">
            <p className="text-xs text-slate-500">Data Penjualan</p>
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-pasok-50">
              <BarChart3 className="h-4 w-4 text-pasok-600" aria-hidden />
            </span>
          </div>
          {salesSummary.isLoading ? (
            <Skeleton className="h-10 w-24" />
          ) : hasSalesData ? (
            <>
              <p className="font-mono text-2xl font-extrabold">
                {salesSummary.data?.total_rows ?? 0}
              </p>
              <p className="mt-1 text-xs text-slate-500">
                {salesSummary.data?.products.length} produk • {latestProduct}
              </p>
            </>
          ) : (
            <div className="py-2">
              <Link
                href="/target"
                className="text-sm font-medium text-pasok-600 hover:underline"
              >
                Upload data →
              </Link>
            </div>
          )}
        </Card>
      </section>

      {/* Harga Bahan Baku Anda Panel */}
      <section aria-label="Harga Bahan Baku" className="fade-up fade-up-4">
        <Card className="p-6">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-lg font-semibold">Harga Bahan Baku Anda</h2>
            <Link
              href="/radar"
              className="text-sm font-semibold text-pasok-600 hover:text-pasok-700"
            >
              Lihat Semua →
            </Link>
          </div>

          <div className="space-y-3">
            {grid.isLoading ? (
              Array.from({ length: 3 }).map((_, i) => <Skeleton key={i} className="h-12" />)
            ) : topCommodities.length > 0 ? (
              topCommodities.map((c: CommodityCard) => {
                const isUp = (c.delta_7d_pct ?? 0) > 0;
                return (
                  <div
                    key={c.slug}
                    className="flex items-center justify-between border-b border-slate-100 pb-3 last:border-0 last:pb-0"
                  >
                    <div className="flex items-center gap-3">
                      <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-pasok-50">
                        <Package className="h-4 w-4 text-pasok-600" aria-hidden />
                      </span>
                      <span className="text-sm font-medium text-slate-700">{c.name}</span>
                    </div>
                    <div className="flex items-center gap-3">
                      <span className="font-mono text-base font-semibold">
                        {formatRupiah(c.latest_price)}
                        <span className="text-sm font-medium text-slate-500">/{c.unit}</span>
                      </span>
                      <span
                        className={`flex items-center gap-1 text-xs font-medium ${isUp ? "text-red-600" : "text-emerald-600"}`}
                      >
                        {isUp ? (
                          <TrendingUp className="h-3 w-3" aria-hidden />
                        ) : (
                          <TrendingDown className="h-3 w-3" aria-hidden />
                        )}
                        {formatPercent(Math.abs(c.delta_7d_pct ?? 0))}
                      </span>
                    </div>
                  </div>
                );
              })
            ) : (
              <p className="py-6 text-center text-sm text-slate-400">
                Belum ada data harga. Kunjungi{" "}
                <Link href="/radar" className="font-semibold text-pasok-600 hover:underline">
                  PasokRadar
                </Link>{" "}
                untuk memulai.
              </p>
            )}
          </div>

          {/* AI Insight Callout - show if any commodity has significant change */}
          {topCommodities.some((c: CommodityCard) => Math.abs(c.delta_7d_pct ?? 0) > 5) && (
            <div className="mt-4 rounded-lg border-l-[3px] border-l-pasok-600 bg-pasok-50 p-4">
              <div className="flex gap-3">
                <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-pasok-100">
                  <Target className="h-4 w-4 text-pasok-700" aria-hidden />
                </span>
                <div>
                  <p className="text-xs font-semibold text-pasok-800">Insight</p>
                  <p className="mt-1 text-sm text-slate-700">
                    Harga{" "}
                    {topCommodities
                      .find((c: CommodityCard) => Math.abs(c.delta_7d_pct ?? 0) > 5)
                      ?.name.toLowerCase()}{" "}
                    {(topCommodities.find((c: CommodityCard) => Math.abs(c.delta_7d_pct ?? 0) > 5)
                      ?.delta_7d_pct ?? 0) > 0
                      ? "naik"
                      : "turun"}{" "}
                    {formatPercent(
                      Math.abs(
                        topCommodities.find((c: CommodityCard) => Math.abs(c.delta_7d_pct ?? 0) > 5)
                          ?.delta_7d_pct ?? 0,
                      ),
                    )}{" "}
                    dalam 7 hari terakhir. Pantau terus di PasokRadar.
                  </p>
                </div>
              </div>
            </div>
          )}
        </Card>
      </section>

      {/* Bottom Row: Quick Links + Supply Alerts */}
      <div className="grid gap-6 md:grid-cols-2">
        {/* Quick Access to Demand Forecast */}
        <Card className="p-6 fade-up fade-up-5">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-lg font-semibold">Prediksi Permintaan</h2>
            <Link
              href="/target"
              className="text-sm font-semibold text-pasok-600 hover:text-pasok-700"
            >
              Buka PasokTarget →
            </Link>
          </div>
          {salesSummary.isLoading ? (
            <Skeleton className="h-20" />
          ) : hasSalesData ? (
            <>
              <p className="text-sm text-slate-500">
                {salesSummary.data?.products.length} produk terdaftar
              </p>
              <p className="mt-2 text-sm text-slate-700">
                Upload data penjualan Anda untuk mendapatkan prediksi permintaan mingguan dengan AI.
              </p>
            </>
          ) : (
            <p className="text-sm text-slate-500">
              Upload data penjualan Anda di PasokTarget untuk mendapatkan prediksi permintaan
              berbasis AI.
            </p>
          )}
        </Card>

        {/* Supply Alerts */}
        <Card className="p-6 fade-up fade-up-5">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-lg font-semibold">Supply Alerts</h2>
            <Link
              href="/alerts"
              className="text-sm font-semibold text-pasok-600 hover:text-pasok-700"
            >
              Lihat Semua →
            </Link>
          </div>

          {alerts.isLoading ? (
            <div className="space-y-3">
              {Array.from({ length: 3 }).map((_, i) => (
                <Skeleton key={i} className="h-16" />
              ))}
            </div>
          ) : recentAlerts.length > 0 ? (
            <div className="space-y-3">
              {recentAlerts.map((alert: AlertItem) => {
                const tones = {
                  high: { bg: "bg-red-50", border: "border-l-red-500", icon: "text-red-500" },
                  medium: {
                    bg: "bg-amber-50",
                    border: "border-l-amber-500",
                    icon: "text-amber-600",
                  },
                  low: { bg: "bg-blue-50", border: "border-l-blue-500", icon: "text-blue-600" },
                };
                const tone = tones[alert.severity] ?? tones.low;
                return (
                  <div
                    key={alert.id}
                    className={`rounded-lg border-l-[3px] ${tone.border} ${tone.bg} p-3`}
                  >
                    <div className="flex gap-3">
                      <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-white/60">
                        {alert.severity === "high" ? (
                          <AlertTriangle className={`h-4 w-4 ${tone.icon}`} aria-hidden />
                        ) : (
                          <Bell className={`h-4 w-4 ${tone.icon}`} aria-hidden />
                        )}
                      </span>
                      <div className="min-w-0 flex-1">
                        <p className="text-sm font-semibold text-slate-800">{alert.title}</p>
                        {alert.body && (
                          <p className="mt-0.5 line-clamp-1 text-xs text-slate-600">
                            {alert.body}
                          </p>
                        )}
                        <p className="mt-1 text-xs text-slate-500">
                          {formatRelative(alert.created_at)}
                        </p>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          ) : (
            <div className="flex h-32 items-center justify-center">
              <p className="text-sm text-slate-400">Tidak ada alert aktif</p>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
