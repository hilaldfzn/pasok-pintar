"use client";

import { AlertCircle, CheckCircle, ShieldCheck, Sparkles } from "lucide-react";
import { useState } from "react";
import {
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
} from "recharts";

import { Alert, Button, Card, cn } from "@/components/ui/primitives";
import { ApiError, type InsufficientDataDetail } from "@/lib/api";
import {
  type CreditScoreResponse,
  useComputeScore,
  useCreditScore,
  useStoreConsent,
} from "@/lib/queries/modal";

function isInsufficientDataError(
  error: Error | null
): error is ApiError & { detail: InsufficientDataDetail } {
  if (!(error instanceof ApiError) || error.status !== 422) {
    return false;
  }
  const detail = error.detail;
  return (
    typeof detail === "object" &&
    detail !== null &&
    "error" in detail &&
    "checklist" in detail &&
    Array.isArray(detail.checklist)
  );
}

const FACTOR_LABELS: Record<string, string> = {
  velocity: "Kecepatan Transaksi",
  consistency: "Konsistensi Pendapatan",
  growth: "Pertumbuhan",
  reliability: "Reliabilitas Supply Chain",
  digital: "Kehadiran Digital",
};

function RadialGauge({ score, band, color }: { score: number; band: string; color: string }) {
  const scorePercent = score / 100;
  const strokeDashoffset = 565 - 565 * 0.75 * scorePercent;

  const colorMap: Record<string, string> = {
    emerald: "#10b981",
    teal: "#0d9488",
    amber: "#f59e0b",
    red: "#ef4444",
  };
  const strokeColor = colorMap[color] || colorMap.teal;

  return (
    <div className="relative mx-auto h-56 w-56">
      <svg viewBox="0 0 200 200" className="h-full w-full">
        <circle
          cx="100"
          cy="100"
          r="90"
          fill="none"
          stroke="#e2e8f0"
          strokeWidth="12"
          strokeDasharray="565"
          strokeDashoffset="141"
          transform="rotate(135,100,100)"
          strokeLinecap="round"
        />
        <circle
          cx="100"
          cy="100"
          r="90"
          fill="none"
          stroke={strokeColor}
          strokeWidth="12"
          strokeDasharray="565"
          strokeDashoffset={strokeDashoffset}
          transform="rotate(135,100,100)"
          strokeLinecap="round"
          className="transition-all duration-1000 ease-out"
        />
        <text
          x="100"
          y="88"
          textAnchor="middle"
          fill="#134e4a"
          fontSize="42"
          fontWeight="800"
          fontFamily="JetBrains Mono"
        >
          {score}
        </text>
        <text x="100" y="108" textAnchor="middle" fill="#64748b" fontSize="12">
          dari 100
        </text>
        <text
          x="100"
          y="128"
          textAnchor="middle"
          fill={strokeColor}
          fontSize="13"
          fontWeight="700"
        >
          {band.toUpperCase()}
        </text>
      </svg>
    </div>
  );
}

function RadarBreakdown({ breakdown }: { breakdown: CreditScoreResponse["breakdown"] }) {
  const data = Object.entries(breakdown).map(([key, value]) => ({
    factor: FACTOR_LABELS[key] || key,
    value: value,
  }));

  return (
    <ResponsiveContainer width="100%" height={280}>
      <RadarChart data={data}>
        <PolarGrid stroke="#e2e8f0" />
        <PolarAngleAxis
          dataKey="factor"
          tick={{ fontSize: 11, fill: "#64748b" }}
        />
        <PolarRadiusAxis angle={90} domain={[0, 100]} tick={false} />
        <Radar
          dataKey="value"
          stroke="#0d9488"
          fill="#0d9488"
          fillOpacity={0.2}
          strokeWidth={2}
        />
      </RadarChart>
    </ResponsiveContainer>
  );
}

function ConsentGate({ onConsent }: { onConsent: () => void }) {
  const [accepted, setAccepted] = useState(false);
  const storeConsent = useStoreConsent();
  const computeScore = useComputeScore();

  const handleCompute = () => {
    storeConsent.mutate(undefined, {
      onSuccess: () => {
        computeScore.mutate();
        onConsent();
      },
    });
  };

  return (
    <Card className="mx-auto max-w-2xl space-y-4 py-10 text-center">
      <ShieldCheck className="mx-auto h-12 w-12 text-pasok-600" aria-hidden />
      <div>
        <h2 className="text-xl font-bold text-slate-900">
          Persetujuan Penggunaan Data
        </h2>
        <p className="mx-auto mt-2 max-w-md text-sm text-slate-600">
          PasokModal menghitung skor kredit Anda berdasarkan data aktivitas
          platform (penjualan, pencarian supplier, profil bisnis).
        </p>
      </div>
      <div className="mx-auto max-w-lg rounded-lg border border-slate-200 bg-slate-50 p-4 text-left text-xs text-slate-600">
        <p className="mb-2 font-semibold">Data yang digunakan:</p>
        <ul className="space-y-1">
          <li>✓ Riwayat penjualan (PasokTarget)</li>
          <li>✓ Aktivitas pencarian supplier (PasokMitra)</li>
          <li>✓ Kelengkapan profil bisnis</li>
        </ul>
        <p className="mt-3 text-[11px] text-slate-500">
          Sesuai UU PDP No. 27/2022, data Anda hanya digunakan untuk perhitungan
          skor dan tidak dibagikan ke pihak ketiga tanpa persetujuan.
        </p>
      </div>
      <div className="flex items-center justify-center gap-2">
        <input
          type="checkbox"
          id="consent"
          checked={accepted}
          onChange={(e) => setAccepted(e.target.checked)}
          className="h-4 w-4 rounded border-slate-300 text-pasok-600"
        />
        <label htmlFor="consent" className="text-sm text-slate-700">
          Saya setuju data saya digunakan untuk perhitungan skor kredit
        </label>
      </div>
      <Button
        onClick={handleCompute}
        disabled={!accepted}
        loading={storeConsent.isPending || computeScore.isPending}
      >
        Hitung Skor Saya
      </Button>
    </Card>
  );
}

function InsufficientData({ checklist }: { checklist: { item: string; hint: string }[] }) {
  return (
    <Card className="mx-auto max-w-2xl space-y-4 py-10 text-center">
      <AlertCircle className="mx-auto h-12 w-12 text-amber-500" aria-hidden />
      <div>
        <h2 className="text-xl font-bold text-slate-900">
          Data Belum Mencukupi
        </h2>
        <p className="mx-auto mt-2 max-w-md text-sm text-slate-600">
          Lengkapi langkah berikut untuk menghitung skor kredit Anda
        </p>
      </div>
      <div className="mx-auto max-w-lg space-y-3">
        {checklist.map((item, i) => (
          <div
            key={i}
            className="flex items-start gap-3 rounded-lg border border-slate-200 bg-white p-4 text-left"
          >
            <div className="mt-0.5 h-5 w-5 shrink-0 rounded-full border-2 border-slate-300" />
            <div className="flex-1">
              <p className="text-sm font-medium text-slate-800">{item.item}</p>
              <p className="mt-1 text-xs text-slate-500">{item.hint}</p>
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
}

function ScoreView({ data }: { data: CreditScoreResponse }) {
  return (
    <div className="space-y-6">
      <Alert tone="warning">
        <div className="flex items-start gap-2">
          <Sparkles className="mt-0.5 h-4 w-4 shrink-0" aria-hidden />
          <div>
            <p className="font-semibold">Simulasi self-assessment</p>
            <p className="mt-0.5 text-xs">
              Skor ini adalah simulasi untuk membantu Anda memahami kelayakan kredit.
              Ini <strong>bukan keputusan kredit</strong>. Integrasi dengan lembaga
              keuangan menunggu regulatory sandbox OJK.
            </p>
          </div>
        </div>
      </Alert>

      <div className="grid gap-6 md:grid-cols-3">
        <Card className="flex flex-col items-center">
          <h3 className="mb-4 self-start text-sm font-semibold text-slate-700">
            Skor Kredit Anda
          </h3>
          <RadialGauge score={data.score} band={data.band} color={data.color} />
          <p className="mt-3 text-xs text-slate-400">
            Terakhir diperbarui: {new Date(data.computed_at).toLocaleDateString("id-ID")}
          </p>
        </Card>

        <Card>
          <h3 className="mb-3 text-sm font-semibold text-slate-700">
            Profil Kredit (5 Faktor)
          </h3>
          <RadarBreakdown breakdown={data.breakdown} />
        </Card>

        <Card>
          <h3 className="mb-4 text-sm font-semibold text-slate-700">
            Breakdown Skor
          </h3>
          <div className="space-y-3">
            {Object.entries(data.breakdown).map(([key, value]) => (
              <div key={key}>
                <div className="mb-1 flex items-center justify-between">
                  <span className="text-xs text-slate-600">
                    {FACTOR_LABELS[key]}
                  </span>
                  <span className="font-mono text-xs font-bold text-pasok-700">
                    {Math.round(value)}/100
                  </span>
                </div>
                <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
                  <div
                    className="h-2 rounded-full bg-pasok-500 transition-all duration-500"
                    style={{ width: `${value}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </Card>
      </div>

      <Card>
        <h3 className="mb-1 text-sm font-semibold text-slate-700">
          Tips Peningkatan Skor
        </h3>
        <p className="mb-4 text-xs text-slate-500">
          Lakukan langkah ini untuk meningkatkan skor kredit Anda
        </p>
        <div className="grid gap-4 md:grid-cols-3">
          {data.tips.map((tip, i) => (
            <div
              key={i}
              className={cn(
                "rounded-xl border p-4 transition-shadow hover:shadow-md",
                i === 0 && "border-pasok-200 bg-pasok-50",
                i === 1 && "border-amber-200 bg-amber-50",
                i === 2 && "border-slate-200 bg-slate-50",
              )}
            >
              <div className="mb-3 flex items-center gap-2">
                <span
                  className={cn(
                    "rounded-full px-2 py-0.5 text-xs font-bold",
                    i === 0 && "bg-pasok-100 text-pasok-700",
                    i === 1 && "bg-amber-100 text-amber-700",
                    i === 2 && "bg-slate-200 text-slate-600",
                  )}
                >
                  {tip.est_points}
                </span>
              </div>
              <h4 className="mb-1 text-sm font-semibold text-slate-900">
                {tip.title}
              </h4>
              <p className="text-xs leading-relaxed text-slate-600">{tip.body}</p>
            </div>
          ))}
        </div>
      </Card>

      <Card>
        <h3 className="mb-4 text-sm font-semibold text-slate-700">
          Data yang Digunakan
        </h3>
        <div className="space-y-2">
          <div className="flex items-center gap-3 rounded-lg bg-slate-50 p-3">
            <CheckCircle className="h-4 w-4 text-emerald-500" aria-hidden />
            <div className="flex-1">
              <p className="text-sm font-medium text-slate-800">
                Riwayat Penjualan
              </p>
              <p className="text-xs text-emerald-600">
                Terhubung · Data dari PasokTarget
              </p>
            </div>
          </div>
          <div className="flex items-center gap-3 rounded-lg bg-slate-50 p-3">
            <CheckCircle className="h-4 w-4 text-emerald-500" aria-hidden />
            <div className="flex-1">
              <p className="text-sm font-medium text-slate-800">
                Aktivitas Platform
              </p>
              <p className="text-xs text-emerald-600">
                Terhubung · Pencarian supplier & profil bisnis
              </p>
            </div>
          </div>
        </div>
      </Card>
    </div>
  );
}

export default function ModalPage() {
  const { data, error, isLoading } = useCreditScore();
  const [showConsent, setShowConsent] = useState(false);

  const insufficientData = isInsufficientDataError(error);
  const checklist = insufficientData ? error.detail.checklist : [];

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <header className="fade-up">
        <h1 className="text-2xl font-bold text-slate-900">PasokModal</h1>
        <p className="mt-1 text-sm text-slate-500">
          Credit scoring berbasis data alternatif — simulasi self-assessment untuk
          memahami kelayakan kredit Anda.
        </p>
      </header>

      {isLoading && <Card className="h-96 animate-pulse bg-slate-100" />}

      {error && !insufficientData && !showConsent && (
        <ConsentGate onConsent={() => setShowConsent(true)} />
      )}

      {insufficientData && <InsufficientData checklist={checklist} />}

      {data && <ScoreView data={data} />}
    </div>
  );
}
