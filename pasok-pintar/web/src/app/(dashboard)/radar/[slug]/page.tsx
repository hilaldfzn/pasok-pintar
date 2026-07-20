"use client";

import {
  AlertTriangle,
  ArrowLeft,
  BellPlus,
  Clock,
  Info,
  ShieldCheck,
  TrendingUp,
} from "lucide-react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, use, useMemo, useState } from "react";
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

import { Alert, Button, Card, Input, cn } from "@/components/ui/primitives";
import {
  type ForecastResponse,
  formatRupiah,
  useForecast,
} from "@/lib/queries/radar";
import { useCreateAlertRule } from "@/lib/queries/siaga";

const HORIZONS = [7, 14, 30] as const;
const RANGES = [30, 90] as const;

const formatDateID = new Intl.DateTimeFormat("id-ID", {
  day: "numeric",
  month: "short",
  year: "numeric",
});
const formatDateShortID = new Intl.DateTimeFormat("id-ID", {
  day: "numeric",
  month: "short",
});

function RecommendationBanner({ data }: { data: ForecastResponse }) {
  const reco = data.recommendation;
  if (!reco) {
    return data.status_reason ? (
      <Alert tone="warning">
        <span className="font-semibold">Rekomendasi ditahan.</span> {data.status_reason}
      </Alert>
    ) : null;
  }

  const config = {
    BELI_SEKARANG: {
      border: "border-l-amber-500",
      icon: AlertTriangle,
      iconBg: "bg-amber-50",
      iconColor: "text-amber-600",
      label: "Beli Sekarang",
    },
    TUNDA: {
      border: "border-l-pasok-500",
      icon: Clock,
      iconBg: "bg-pasok-50",
      iconColor: "text-pasok-600",
      label: "Tunda Pembelian",
    },
    STABIL: {
      border: "border-l-emerald-500",
      icon: TrendingUp,
      iconBg: "bg-emerald-50",
      iconColor: "text-emerald-600",
      label: "Harga Stabil",
    },
  } as const;

  const { border, icon: Icon, iconBg, iconColor, label } = config[reco.action];

  return (
    <Card className={cn("flex items-start gap-4 border-l-4", border)}>
      <div
        className={cn(
          "flex h-10 w-10 shrink-0 items-center justify-center rounded-lg",
          iconBg,
        )}
      >
        <Icon className={cn("h-5 w-5", iconColor)} aria-hidden />
      </div>
      <div className="min-w-0 flex-1">
        <p className="text-xs font-semibold text-slate-600">Rekomendasi AI</p>
        <p className="mt-1 font-semibold text-slate-900">{label}</p>
        <p className="mt-1 text-sm text-slate-700">{reco.reason}</p>
      </div>
    </Card>
  );
}

function ForecastChart({
  data,
  horizon,
  range,
}: {
  data: ForecastResponse;
  horizon: number;
  range: number;
}) {
  const chartData = useMemo(() => {
    const history = data.history_tail.slice(-range).map((h) => ({
      date: h.date,
      actual: h.price,
      yhat: undefined as number | undefined,
      band: undefined as [number, number] | undefined,
    }));
    const forecast = data.forecast.slice(0, horizon).map((f) => ({
      date: f.date,
      actual: undefined,
      yhat: f.yhat,
      band: [f.lo, f.hi] as [number, number],
    }));
    // bridge the two lines visually at the last actual point
    if (history.length && forecast.length) {
      const last = history[history.length - 1];
      last.yhat = last.actual;
      last.band = [last.actual, last.actual];
    }
    return [...history, ...forecast];
  }, [data, horizon, range]);

  const boundaryDate =
    chartData.length > 0 && data.history_tail.length > 0
      ? data.history_tail[data.history_tail.length - 1].date
      : null;
  const lastForecastDate =
    data.forecast.length > 0 ? data.forecast[Math.min(horizon - 1, data.forecast.length - 1)].date : null;

  return (
    <div className="h-80">
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={chartData} margin={{ top: 8, right: 8, left: 8 }}>
          <XAxis
            dataKey="date"
            tick={{ fontSize: 11, fill: "#94a3b8" }}
            tickFormatter={(d: string) => {
              const parsed = new Date(d + "T00:00:00");
              return formatDateShortID.format(parsed);
            }}
            minTickGap={40}
          />
          <YAxis
            tick={{ fontSize: 11, fill: "#94a3b8" }}
            tickFormatter={(v: number) => `${Math.round(v / 1000)}k`}
            domain={["auto", "auto"]}
            width={44}
          />
          <Tooltip
            formatter={(value, name) => {
              if (Array.isArray(value))
                return [
                  `${formatRupiah(Number(value[0]))} – ${formatRupiah(Number(value[1]))}`,
                  "Rentang keyakinan 80%",
                ];
              if (typeof value !== "number") return ["-", String(name)];
              return [
                formatRupiah(value),
                name === "actual" ? "Harga aktual" : "Prediksi",
              ];
            }}
            labelFormatter={(d) => {
              const parsed = new Date(d + "T00:00:00");
              return `Tanggal: ${formatDateID.format(parsed)}`;
            }}
          />
          {/* PREDIKSI zone background */}
          {boundaryDate && lastForecastDate && (
            <ReferenceArea
              x1={boundaryDate}
              x2={lastForecastDate}
              fill="#F0FDFA"
              fillOpacity={1}
              ifOverflow="extendDomain"
            />
          )}
          {/* History/forecast boundary line */}
          {boundaryDate && (
            <ReferenceLine
              x={boundaryDate}
              stroke="#cbd5e1"
              strokeDasharray="3 3"
              strokeWidth={1.5}
            />
          )}
          <Area
            dataKey="band"
            stroke="none"
            fill="#ccfbf1"
            fillOpacity={0.8}
            connectNulls
            isAnimationActive={false}
          />
          <Line
            dataKey="actual"
            stroke="#0f766e"
            strokeWidth={2}
            dot={false}
            isAnimationActive={false}
          />
          <Line
            dataKey="yhat"
            stroke="#0d9488"
            strokeWidth={2}
            strokeDasharray="6 4"
            dot={false}
            connectNulls
            isAnimationActive={false}
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}

function AlertRuleForm({
  slug,
  region,
  currentPrice,
}: {
  slug: string;
  region: string;
  currentPrice: number;
}) {
  const [open, setOpen] = useState(false);
  const [condition, setCondition] = useState<"above" | "below" | "forecast_spike">(
    "above",
  );
  const [threshold, setThreshold] = useState(String(Math.round(currentPrice)));
  const create = useCreateAlertRule();

  if (!open)
    return (
      <Button variant="secondary" onClick={() => setOpen(true)}>
        <BellPlus className="h-4 w-4" aria-hidden /> Pasang Alert Harga
      </Button>
    );

  return (
    <Card className="space-y-3">
      <p className="text-sm font-semibold text-slate-700">Alert harga baru</p>
      {!create.isSuccess ? (
        <>
          <div className="flex flex-wrap items-end gap-3">
            <label className="text-sm text-slate-600">
              Kondisi
              <select
                value={condition}
                onChange={(e) =>
                  setCondition(e.target.value as typeof condition)
                }
                className="mt-1 block rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
              >
                <option value="above">Harga di atas ambang</option>
                <option value="below">Harga di bawah ambang</option>
                <option value="forecast_spike">Prediksi lonjakan ≥10%</option>
              </select>
            </label>
            {condition !== "forecast_spike" && (
              <div className="w-40">
                <Input
                  label="Ambang (Rp/kg)"
                  type="number"
                  value={threshold}
                  onChange={(e) => setThreshold(e.target.value)}
                />
              </div>
            )}
            <Button
              loading={create.isPending}
              onClick={() =>
                create.mutate({
                  commodity_slug: slug,
                  region_city: region,
                  condition,
                  ...(condition !== "forecast_spike"
                    ? { threshold: Number(threshold) }
                    : {}),
                })
              }
            >
              Simpan
            </Button>
            <Button variant="ghost" onClick={() => setOpen(false)}>
              Batal
            </Button>
          </div>
          {create.isError && (
            <Alert tone="error">Gagal menyimpan alert. Periksa kembali input Anda.</Alert>
          )}
        </>
      ) : (
        <>
          <Alert tone="info">Alert tersimpan - lihat di halaman Notifikasi.</Alert>
          <Button variant="ghost" onClick={() => setOpen(false)}>
            Tutup
          </Button>
        </>
      )}
    </Card>
  );
}

function RadarDetail({ slug }: { slug: string }) {
  const searchParams = useSearchParams();
  const region = searchParams.get("region") ?? "Bandung";
  const [horizon, setHorizon] = useState<number>(30);
  const [range, setRange] = useState<number>(90);
  const forecast = useForecast(slug, region, 30);

  if (forecast.isLoading)
    return <Card className="h-96 animate-pulse bg-slate-100" />;
  if (forecast.isError || !forecast.data)
    return (
      <Alert tone="error">
        Gagal memuat data seri ini.{" "}
        <Link href="/radar" className="font-semibold underline">
          Kembali ke PasokRadar
        </Link>
      </Alert>
    );
  const data = forecast.data;
  const deltaVsYesterday =
    data.history_tail.length >= 2
      ? ((data.current.price -
          data.history_tail[data.history_tail.length - 2].price) /
          data.history_tail[data.history_tail.length - 2].price) *
        100
      : null;

  return (
    <div className="space-y-6">
      <Link
        href="/radar"
        className="inline-flex items-center gap-1 text-sm font-medium text-slate-500 hover:text-pasok-700"
      >
        <ArrowLeft className="h-4 w-4" aria-hidden /> Semua komoditas
      </Link>

      <header className="fade-up">
        <h1 className="text-2xl font-bold text-slate-900">
          {data.commodity.name}
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          {data.region} · {data.source} · Data terakhir: {data.last_data_date}
        </p>
      </header>

      <section className="grid gap-4 sm:grid-cols-3">
        <Card>
          <p className="text-xs text-slate-500">Harga saat ini</p>
          <p className="mt-1 font-mono text-2xl font-bold text-slate-900">
            {formatRupiah(data.current.price)}
          </p>
          {deltaVsYesterday !== null && (
            <p
              className={cn(
                "mt-1 text-xs font-semibold",
                deltaVsYesterday > 0 ? "text-red-600" : "text-emerald-600",
              )}
            >
              {deltaVsYesterday > 0 ? "+" : ""}
              {deltaVsYesterday.toFixed(1)}% vs data sebelumnya
            </p>
          )}
        </Card>
        <Card>
          <p className="text-xs text-slate-500">Akurasi model (backtest)</p>
          {data.accuracy?.mape_7d ? (
            <>
              <p className="mt-1 font-mono text-2xl font-bold text-slate-900">
                {(100 - data.accuracy.mape_7d * 100).toFixed(0)}%
              </p>
              <p className="mt-1 text-xs text-slate-400">
                MAPE 7-hari {(data.accuracy.mape_7d * 100).toFixed(1)}% ·{" "}
                {data.model_version}
              </p>
            </>
          ) : (
            <p className="mt-1 text-sm font-medium text-slate-500">
              Belum diukur untuk seri ini
            </p>
          )}
        </Card>
        <Card>
          <p className="text-xs text-slate-500">Prediksi diperbarui</p>
          <p className="mt-1 text-sm font-semibold text-slate-800">
            {data.run_date ?? "-"}
          </p>
          <p className="mt-1 flex items-center gap-1 text-xs text-slate-400">
            <ShieldCheck className="h-3.5 w-3.5" aria-hidden />
            Batch harian 07:15 WIB
          </p>
        </Card>
      </section>

      <RecommendationBanner data={data} />

      <Card>
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-sm font-semibold text-slate-700">
            Riwayat & prediksi harga
          </h2>
          <div className="flex flex-wrap gap-2 text-xs">
            <div className="flex overflow-hidden rounded-lg border border-slate-200">
              {RANGES.map((r) => (
                <button
                  key={r}
                  onClick={() => setRange(r)}
                  aria-pressed={range === r}
                  className={cn(
                    "min-h-11 px-3 py-2.5 font-medium focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-pasok-600 sm:min-h-0 sm:py-1.5",
                    range === r
                      ? "bg-pasok-600 text-white"
                      : "bg-white text-slate-600 hover:bg-slate-50",
                  )}
                >
                  {r}h riwayat
                </button>
              ))}
            </div>
            <div className="flex overflow-hidden rounded-lg border border-slate-200">
              {HORIZONS.map((h) => (
                <button
                  key={h}
                  onClick={() => setHorizon(h)}
                  disabled={!data.forecast_available}
                  aria-pressed={horizon === h}
                  className={cn(
                    "min-h-11 px-3 py-2.5 font-medium disabled:opacity-40 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-pasok-600 sm:min-h-0 sm:py-1.5",
                    horizon === h
                      ? "bg-pasok-600 text-white"
                      : "bg-white text-slate-600 hover:bg-slate-50",
                  )}
                >
                  +{h}h prediksi
                </button>
              ))}
            </div>
          </div>
        </div>
        {data.forecast_available ? (
          <ForecastChart data={data} horizon={horizon} range={range} />
        ) : (
          <div className="flex h-60 flex-col items-center justify-center gap-2 text-center">
            <Info className="h-6 w-6 text-slate-300" aria-hidden />
            <p className="text-sm text-slate-500">
              {data.status_reason ?? "Prediksi belum tersedia untuk seri ini."}
            </p>
          </div>
        )}
        <p className="mt-3 text-xs text-slate-400">
          Garis putus-putus = prediksi AI ({data.model_version ?? "menunggu batch"}) ·
          area hijau muda = rentang keyakinan 80% · Prediksi bukan kepastian -
          gunakan sebagai bahan pertimbangan.
        </p>
      </Card>

      <AlertRuleForm slug={slug} region={region} currentPrice={data.current.price} />
    </div>
  );
}

export default function RadarDetailPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = use(params);
  return (
    <div className="mx-auto max-w-5xl">
      <Suspense fallback={<Card className="h-96 animate-pulse bg-slate-100" />}>
        <RadarDetail slug={slug} />
      </Suspense>
    </div>
  );
}
