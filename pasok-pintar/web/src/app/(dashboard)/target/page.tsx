"use client";

import {
  ArrowDownRight,
  ArrowUpRight,
  Download,
  FlaskConical,
  Minus,
  Package,
  Search,
  TrendingUp,
  Upload,
} from "lucide-react";
import Link from "next/link";
import { useRef, useState } from "react";
import {
  Area,
  ComposedChart,
  Line,
  ReferenceArea,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { Alert, Button, Card, cn, Skeleton } from "@/components/ui/primitives";
import { formatRupiah } from "@/lib/format";
import {
  CSV_TEMPLATE,
  type DemandResponse,
  useDemandForecast,
  useLoadSample,
  useMaterialNeeds,
  useSalesSummary,
  useUploadSales,
} from "@/lib/queries/target";

const nf = new Intl.NumberFormat("id-ID");

function downloadTemplate() {
  const blob = new Blob([CSV_TEMPLATE], { type: "text/csv" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "template-penjualan-pasokpintar.csv";
  a.click();
  URL.revokeObjectURL(url);
}

function UploadPanel({ compact = false }: { compact?: boolean }) {
  const inputRef = useRef<HTMLInputElement>(null);
  const upload = useUploadSales();

  return (
    <div className={cn(!compact && "space-y-3")}>
      <input
        ref={inputRef}
        type="file"
        accept=".csv,text/csv"
        className="hidden"
        onChange={(e) => {
          const file = e.target.files?.[0];
          if (file) upload.mutate(file);
          e.target.value = "";
        }}
      />
      <div className="flex flex-wrap gap-2">
        <Button onClick={() => inputRef.current?.click()} loading={upload.isPending}>
          <Upload className="h-4 w-4" aria-hidden /> Unggah CSV Penjualan
        </Button>
        <Button variant="ghost" onClick={downloadTemplate}>
          <Download className="h-4 w-4" aria-hidden /> Template CSV
        </Button>
      </div>
      {upload.isError && (
        <Alert tone="error">{(upload.error as Error).message}</Alert>
      )}
      {upload.data && (
        <div className="space-y-2">
          <Alert tone={upload.data.rejected ? "warning" : "info"}>
            {upload.data.accepted} baris diterima, {upload.data.rejected} ditolak.
            {upload.data.forecast_updated_products.length > 0 &&
              ` Prediksi diperbarui: ${upload.data.forecast_updated_products.join(", ")}.`}
          </Alert>
          {upload.data.errors.length > 0 && (
            <Card className="max-h-56 overflow-y-auto">
              <p className="mb-2 text-xs font-semibold text-slate-600">
                Perbaiki baris berikut lalu unggah ulang (unggahan aman diulang):
              </p>
              <table className="w-full text-xs">
                <tbody>
                  {upload.data.errors.map((err, i) => (
                    <tr key={i} className="border-b border-slate-100">
                      <td className="py-1 pr-3 font-mono text-slate-400">
                        baris {err.row}
                      </td>
                      <td className="py-1 pr-3 text-slate-500">{err.field}</td>
                      <td className="py-1 text-slate-700">{err.message}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </Card>
          )}
          {upload.data.warnings.length > 0 && (
            <p className="text-xs text-slate-400">
              {upload.data.warnings.join(" · ")}
            </p>
          )}
        </div>
      )}
    </div>
  );
}

function DemandChart({ data }: { data: DemandResponse }) {
  const history = data.history.slice(-26).map((h) => ({
    week: h.week,
    actual: h.qty,
    yhat: undefined as number | undefined,
    band: undefined as [number, number] | undefined,
  }));
  const forecast = data.forecast.map((f) => ({
    week: f.week,
    actual: undefined,
    yhat: f.yhat,
    band: [f.lo, f.hi] as [number, number],
  }));
  if (history.length && forecast.length) {
    const last = history[history.length - 1];
    last.yhat = last.actual;
    last.band = [last.actual, last.actual];
  }
  const chartData = [...history, ...forecast];
  return (
    <div className="h-72">
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={chartData} margin={{ top: 8, right: 8 }}>
          <XAxis
            dataKey="week"
            tick={{ fontSize: 11, fill: "#94a3b8" }}
            tickFormatter={(w: string) => w.slice(5)}
            minTickGap={40}
          />
          <YAxis tick={{ fontSize: 11, fill: "#94a3b8" }} width={40} />
          <Tooltip
            formatter={(value, name) => {
              if (Array.isArray(value))
                return [`${Math.round(Number(value[0]))} – ${Math.round(Number(value[1]))} unit`, "Rentang 80%"];
              if (typeof value !== "number") return ["-", String(name)];
              return [
                `${Math.round(value)} unit`,
                name === "actual" ? "Penjualan" : "Prediksi",
              ];
            }}
            labelFormatter={(w) => `Minggu mulai ${w}`}
          />
          {/* PREDIKSI zone background */}
          {forecast.length > 0 && (
            <ReferenceArea
              x1={forecast[0].week}
              x2={forecast[forecast.length - 1].week}
              fill="#F0FDFA"
              fillOpacity={1}
            />
          )}
          {/* History/forecast boundary */}
          {history.length > 0 && (
            <ReferenceLine
              x={history[history.length - 1].week}
              stroke="#cbd5e1"
              strokeDasharray="3 3"
              strokeWidth={1.5}
            />
          )}
          {/* History area fill */}
          <Area
            dataKey="actual"
            stroke="none"
            fill="#0d9488"
            fillOpacity={0.08}
            isAnimationActive={false}
          />
          <Area dataKey="band" stroke="none" fill="#0d9488" fillOpacity={0.2} connectNulls isAnimationActive={false} />
          <Line dataKey="actual" stroke="#0f766e" strokeWidth={2.5} dot={false} isAnimationActive={false} />
          <Line dataKey="yhat" stroke="#0d9488" strokeWidth={2.5} strokeDasharray="6 4" dot={false} connectNulls isAnimationActive={false} />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}

function TrendChip({ trend }: { trend: "naik" | "turun" | "stabil" | null }) {
  if (!trend)
    return <span className="text-xs text-slate-400">-</span>;
  const map = {
    naik: {
      cls: "bg-red-50 text-red-700",
      icon: ArrowUpRight,
      label: "naik - beli lebih awal",
    },
    turun: { cls: "bg-emerald-50 text-emerald-700", icon: ArrowDownRight, label: "turun" },
    stabil: { cls: "bg-slate-100 text-slate-600", icon: Minus, label: "stabil" },
  } as const;
  const { cls, icon: Icon, label } = map[trend];
  return (
    <span className={cn("inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[11px] font-semibold", cls)}>
      <Icon className="h-3 w-3" aria-hidden /> {label}
    </span>
  );
}

export default function TargetPage() {
  const summary = useSalesSummary();
  const [product, setProduct] = useState<string | null>(null);
  const [weeks, setWeeks] = useState(4);
  const demand = useDemandForecast(product);
  const materials = useMaterialNeeds(weeks);
  const loadSample = useLoadSample();

  const hasData = (summary.data?.total_rows ?? 0) > 0;
  const data = demand.data;

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <header className="fade-up flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">PasokTarget</h1>
          <p className="mt-1 text-sm text-slate-500">
            Prediksi permintaan mingguan dari data penjualan Anda + kalkulasi
            kebutuhan bahan baku.
          </p>
        </div>
        {summary.data?.sample_mode && (
          <span className="inline-flex items-center gap-1 rounded-full bg-amber-100 px-3 py-1 text-xs font-bold text-amber-700">
            <FlaskConical className="h-3.5 w-3.5" aria-hidden /> CONTOH DATA
          </span>
        )}
      </header>

      {summary.isLoading && <Card className="h-48 animate-pulse bg-slate-100" />}
      {summary.isError && (
        <Card className="border-red-200 bg-red-50 text-sm text-red-700">
          Gagal memuat data penjualan. Coba muat ulang halaman.
        </Card>
      )}

      {summary.data && !hasData && (
        <Card className="space-y-4 py-10 text-center">
          <Package className="mx-auto h-10 w-10 text-slate-300" aria-hidden />
          <div>
            <h2 className="text-lg font-semibold text-slate-800">
              Mulai dengan data penjualan Anda
            </h2>
            <p className="mx-auto mt-1 max-w-md text-sm text-slate-500">
              Unggah CSV penjualan (kolom: tanggal, produk, jumlah_terjual,
              pendapatan) - atau jelajahi dulu dengan data contoh berlabel.
            </p>
          </div>
          <div className="flex flex-wrap justify-center gap-2">
            <UploadPanel compact />
            <Button
              variant="secondary"
              loading={loadSample.isPending}
              onClick={() => loadSample.mutate()}
            >
              <FlaskConical className="h-4 w-4" aria-hidden /> Lihat dengan data contoh
            </Button>
          </div>
        </Card>
      )}

      {hasData && data && data.product && (
        <>
          <div className="flex flex-wrap gap-2">
            {data.products.map((p) => (
              <button
                key={p}
                onClick={() => setProduct(p)}
                className={cn(
                  "rounded-full px-3.5 py-1.5 text-sm font-medium",
                  p === data.product
                    ? "bg-pasok-600 text-white"
                    : "bg-white text-slate-600 border border-slate-200 hover:bg-slate-50",
                )}
              >
                {p}
              </button>
            ))}
          </div>

          {demand.isError && (
            <Card className="border-red-200 bg-red-50 text-sm text-red-700">
              Gagal memuat data prediksi. Coba muat ulang halaman.
            </Card>
          )}

          {hasData && demand.isLoading && !data && (
            <>
              <div className="flex gap-2">
                {[1, 2, 3].map((i) => (
                  <Skeleton key={i} className="h-9 w-28 rounded-full" />
                ))}
              </div>
              <div className="grid gap-4 sm:grid-cols-3">
                {[1, 2, 3].map((i) => (
                  <Skeleton key={i} className="h-24" />
                ))}
              </div>
            </>
          )}

          {data.recommendation && (
            <section className="grid gap-4 sm:grid-cols-3">
              <Card className="p-5">
                <div className="mb-3 flex items-center gap-3">
                  <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-emerald-50">
                    <TrendingUp className="h-5 w-5 text-emerald-600" aria-hidden />
                  </span>
                  <p className="text-xs text-slate-500">Rekomendasi produksi</p>
                </div>
                <p className="font-mono text-2xl font-extrabold text-slate-900">
                  ±{nf.format(data.recommendation.avg_weekly)}
                </p>
                <p className="mt-1 text-xs text-slate-500">unit/minggu</p>
              </Card>
              <Card className="p-5">
                <div className="mb-3 flex items-center gap-3">
                  <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-pasok-50">
                    <Package className="h-5 w-5 text-pasok-600" aria-hidden />
                  </span>
                  <p className="text-xs text-slate-500">Total 4 minggu</p>
                </div>
                <p className="font-mono text-2xl font-extrabold text-slate-900">
                  {nf.format(data.recommendation.next_4_weeks_total)}
                </p>
                <p className="mt-1 text-xs text-slate-500">unit</p>
              </Card>
              <Card className="p-5">
                <div className="mb-3 flex items-center gap-3">
                  <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-amber-50">
                    <ArrowUpRight className="h-5 w-5 text-amber-600" aria-hidden />
                  </span>
                  <p className="text-xs text-slate-500">Puncak permintaan</p>
                </div>
                <p className="font-mono text-2xl font-extrabold text-slate-900">
                  {nf.format(data.recommendation.peak_qty)}
                </p>
                <p className="mt-1 text-xs text-slate-500">minggu {data.recommendation.peak_week}</p>
              </Card>
            </section>
          )}

          {data.ladder?.disclaimer && (
            <Alert tone="warning">{data.ladder.disclaimer}</Alert>
          )}

          <Card>
            <div className="mb-3 flex items-center justify-between">
              <h2 className="text-sm font-semibold text-slate-700">
                Penjualan mingguan & prediksi - {data.product}
              </h2>
              <p className="text-xs text-slate-400">
                {data.ladder?.mode === "naive"
                  ? "rata-rata bergerak"
                  : `Prophet · ${data.ladder?.weeks_of_history} minggu data`}
              </p>
            </div>
            <DemandChart data={data} />
            <p className="mt-2 text-xs text-slate-400">
              Garis putus-putus = prediksi · area = rentang keyakinan 80% ·
              horizon {data.ladder?.horizon_weeks} minggu
            </p>
          </Card>

          <Card>
            <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-sm font-semibold text-slate-700">
                Kebutuhan bahan baku
              </h2>
              <div className="flex items-center gap-2 text-xs">
                {[4, 8].map((w) => (
                  <button
                    key={w}
                    onClick={() => setWeeks(w)}
                    className={cn(
                      "rounded-lg border px-3 py-1.5 font-medium",
                      weeks === w
                        ? "border-pasok-600 bg-pasok-600 text-white"
                        : "border-slate-200 bg-white text-slate-600",
                    )}
                  >
                    {w} minggu
                  </button>
                ))}
              </div>
            </div>
            {materials.data && materials.data.needs.length === 0 && (
              <p className="text-sm text-slate-500">
                Belum ada resep produk - resep menghubungkan produk ke bahan baku
                (contoh: 1 bungkus keripik = 0,08 kg minyak goreng).
              </p>
            )}
            {materials.data && materials.data.needs.length > 0 && (
              <>
                <div className="overflow-x-auto">
                  <table className="w-full min-w-[560px] text-sm">
                    <thead>
                      <tr className="border-b border-slate-200 text-left text-xs text-slate-500">
                        <th className="py-2 pr-3">Bahan baku</th>
                        <th className="py-2 pr-3">Kebutuhan</th>
                        <th className="py-2 pr-3">Harga pasar</th>
                        <th className="py-2 pr-3">Estimasi biaya</th>
                        <th className="py-2 pr-3">Tren harga</th>
                        <th className="py-2"></th>
                      </tr>
                    </thead>
                    <tbody>
                      {materials.data.needs.map((n) => (
                        <tr key={n.commodity_slug} className="border-b border-slate-100">
                          <td className="py-2.5 pr-3 font-medium text-slate-800">
                            {n.commodity}
                          </td>
                          <td className="py-2.5 pr-3 font-mono">
                            {nf.format(n.qty)} {n.unit}
                          </td>
                          <td className="py-2.5 pr-3 font-mono text-slate-600">
                            {n.market_price ? `${formatRupiah(n.market_price)}/${n.unit}` : "-"}
                          </td>
                          <td className="py-2.5 pr-3 font-mono font-semibold">
                            {n.est_cost ? formatRupiah(n.est_cost) : "-"}
                          </td>
                          <td className="py-2.5 pr-3">
                            <TrendChip trend={n.price_trend} />
                          </td>
                          <td className="py-2.5 text-right">
                            <Link
                              href={`/mitra?commodity=${n.commodity_slug}&qty=${Math.ceil(n.qty)}`}
                              className="inline-flex items-center gap-1 text-xs font-semibold text-pasok-700 hover:underline"
                            >
                              <Search className="h-3.5 w-3.5" aria-hidden /> Cari supplier
                            </Link>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                  {materials.data.price_source && (
                    <p className="mt-2 text-xs text-slate-400">
                      Harga pasar: {materials.data.price_source} ({materials.data.region}) ·
                      biaya = kebutuhan × harga pasar terkini
                    </p>
                  )}
                </div>
                {(() => {
                  const total = materials.data.needs.reduce((s, n) => s + (n.est_cost ?? 0), 0);
                  return total > 0 ? (
                    <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-4">
                      <span className="text-sm font-semibold text-slate-700">
                        Total Estimasi ({weeks} minggu)
                      </span>
                      <span className="font-mono text-lg font-bold text-slate-900">
                        {formatRupiah(total)}
                      </span>
                    </div>
                  ) : null;
                })()}
              </>
            )}
          </Card>

          <Card>
            <h2 className="mb-2 text-sm font-semibold text-slate-700">
              Perbarui data penjualan
            </h2>
            <UploadPanel />
          </Card>
        </>
      )}
    </div>
  );
}
