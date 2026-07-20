"use client";

import {
  Award,
  BookOpen,
  CheckCircle,
  ClipboardList,
  ExternalLink,
  Factory,
  FileCheck2,
  Globe,
  MinusCircle,
  ShieldCheck,
  Wallet,
} from "lucide-react";
import Link from "next/link";
import { useState } from "react";

import { Alert, Button, Card, cn } from "@/components/ui/primitives";
import {
  type AnswerValue,
  type DimensionStatus,
  type ExportScoreResponse,
  type QuestionnaireResponse,
  useAssess,
  useExportHistory,
  useExportScore,
  useQuestionnaire,
} from "@/lib/queries/ekspor";

const DIMENSION_ICONS: Record<string, typeof Award> = {
  kualitas: Award,
  kapasitas: Factory,
  legal: FileCheck2,
  pengetahuan: BookOpen,
  finansial: Wallet,
};

const STATUS_META: Record<
  DimensionStatus,
  { text: string; bar: string; card: string; badge: string }
> = {
  prioritas_tinggi: {
    text: "text-red-600",
    bar: "bg-red-500",
    card: "border-l-red-400 bg-red-50",
    badge: "bg-red-100 text-red-700",
  },
  prioritas_sedang: {
    text: "text-amber-600",
    bar: "bg-amber-500",
    card: "border-l-amber-400 bg-amber-50",
    badge: "bg-amber-100 text-amber-700",
  },
  dalam_progres: {
    text: "text-pasok-600",
    bar: "bg-pasok-500",
    card: "border-l-pasok-400 bg-pasok-50",
    badge: "bg-pasok-100 text-pasok-700",
  },
  siap: {
    text: "text-emerald-600",
    bar: "bg-emerald-500",
    card: "border-l-emerald-400 bg-emerald-50",
    badge: "bg-emerald-100 text-emerald-700",
  },
};

function RadialGauge({ score, band, color }: { score: number; band: string; color: string }) {
  const strokeDashoffset = 565 - 565 * 0.75 * (score / 100);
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

function IntroState({ onStart }: { onStart: () => void }) {
  return (
    <Card className="mx-auto max-w-2xl space-y-4 py-10 text-center">
      <Globe className="mx-auto h-12 w-12 text-pasok-600" aria-hidden />
      <div>
        <h2 className="text-xl font-bold text-slate-900">
          Seberapa siap bisnis Anda untuk ekspor?
        </h2>
        <p className="mx-auto mt-2 max-w-md text-sm text-slate-600">
          Jawab 18 pertanyaan singkat (±5 menit) dan dapatkan skor kesiapan
          ekspor, analisis kesenjangan, serta langkah konkret berikutnya.
        </p>
      </div>
      <div className="mx-auto max-w-lg rounded-lg border border-slate-200 bg-slate-50 p-4 text-left text-xs text-slate-600">
        <p className="mb-2 font-semibold">Yang akan Anda dapatkan:</p>
        <ul className="space-y-1">
          <li>✓ Skor 0–100 dari 5 dimensi kesiapan</li>
          <li>✓ Gap analysis dengan tautan institusi resmi (OSS, BPJPH, PPEI)</li>
          <li>✓ Estimasi waktu menuju siap ekspor</li>
          <li>✓ Referensi pasar potensial sesuai kategori produk</li>
        </ul>
        <p className="mt-3 text-[11px] text-slate-500">
          Ini self-assessment untuk memandu persiapan - bukan sertifikasi resmi.
        </p>
      </div>
      <Button onClick={onStart}>
        <ClipboardList className="h-4 w-4" aria-hidden /> Mulai Assessment
      </Button>
    </Card>
  );
}

function QuestionnaireForm({
  questionnaire,
  initialAnswers,
  onCancel,
}: {
  questionnaire: QuestionnaireResponse;
  initialAnswers: Record<string, AnswerValue>;
  onCancel: (() => void) | null;
}) {
  const assess = useAssess();
  const [step, setStep] = useState(0);
  const [answers, setAnswers] = useState<Record<string, AnswerValue>>(initialAnswers);
  const [touchedNext, setTouchedNext] = useState(false);

  const sections = questionnaire.sections;
  const section = sections[step];
  const isLast = step === sections.length - 1;

  const sectionComplete = section.questions.every(
    (q) => q.type === "multi" || typeof answers[q.id] === "string",
  );

  const setSingle = (qid: string, value: string) =>
    setAnswers((prev) => ({ ...prev, [qid]: value }));

  const toggleMulti = (qid: string, value: string) =>
    setAnswers((prev) => {
      const current = Array.isArray(prev[qid]) ? (prev[qid] as string[]) : [];
      const next = current.includes(value)
        ? current.filter((v) => v !== value)
        : [...current, value];
      return { ...prev, [qid]: next };
    });

  const goNext = () => {
    if (!sectionComplete) {
      setTouchedNext(true);
      return;
    }
    setTouchedNext(false);
    if (isLast) {
      const complete: Record<string, AnswerValue> = {};
      for (const s of sections) {
        for (const q of s.questions) {
          complete[q.id] = answers[q.id] ?? (q.type === "multi" ? [] : "");
        }
      }
      assess.mutate(complete);
    } else {
      setStep(step + 1);
    }
  };

  return (
    <Card className="mx-auto max-w-2xl space-y-6">
      <div>
        <div className="mb-2 flex items-center justify-between text-xs text-slate-500">
          <span className="font-semibold text-slate-700">
            {step + 1}/{sections.length} · {section.label}
          </span>
          <span>Bobot {Math.round(section.weight * 100)}%</span>
        </div>
        <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
          <div
            className="h-2 rounded-full bg-pasok-500 transition-all duration-300"
            style={{ width: `${((step + 1) / sections.length) * 100}%` }}
          />
        </div>
      </div>

      <div className="space-y-6">
        {section.questions.map((q) => (
          <fieldset key={q.id}>
            <legend className="mb-2 text-sm font-semibold text-slate-800">
              {q.text}
              {q.type === "multi" && (
                <span className="ml-1 font-normal text-slate-400">
                  (pilih semua yang sesuai)
                </span>
              )}
            </legend>
            <div className="space-y-2">
              {q.options.map((o) => {
                const selected =
                  q.type === "single"
                    ? answers[q.id] === o.id
                    : Array.isArray(answers[q.id]) &&
                      (answers[q.id] as string[]).includes(o.id);
                return (
                  <label
                    key={o.id}
                    className={cn(
                      "flex cursor-pointer items-center gap-3 rounded-lg border px-3.5 py-2.5 text-sm transition-colors",
                      selected
                        ? "border-pasok-300 bg-pasok-50 text-pasok-800"
                        : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50",
                    )}
                  >
                    <input
                      type={q.type === "single" ? "radio" : "checkbox"}
                      name={q.id}
                      checked={selected}
                      onChange={() =>
                        q.type === "single"
                          ? setSingle(q.id, o.id)
                          : toggleMulti(q.id, o.id)
                      }
                      className="h-4 w-4 border-slate-300 text-pasok-600"
                    />
                    {o.label}
                  </label>
                );
              })}
            </div>
          </fieldset>
        ))}
      </div>

      {touchedNext && !sectionComplete && (
        <Alert tone="warning">Jawab semua pertanyaan di bagian ini dulu.</Alert>
      )}
      {assess.isError && (
        <Alert tone="error">Gagal menyimpan assessment. Coba lagi.</Alert>
      )}

      <div className="flex items-center justify-between">
        <div className="flex gap-2">
          {step > 0 && (
            <Button variant="ghost" onClick={() => setStep(step - 1)}>
              Kembali
            </Button>
          )}
          {onCancel && (
            <Button variant="ghost" onClick={onCancel}>
              Batal
            </Button>
          )}
        </div>
        <Button onClick={goNext} loading={assess.isPending}>
          {isLast ? "Lihat Hasil" : "Lanjut"}
        </Button>
      </div>
    </Card>
  );
}

function ScoreView({
  data,
  onRetake,
}: {
  data: ExportScoreResponse;
  onRetake: () => void;
}) {
  const history = useExportHistory();

  return (
    <div className="space-y-6">
      <Alert tone="warning">
        <div className="flex items-start gap-2">
          <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0" aria-hidden />
          <div>
            <p className="font-semibold">Self-assessment kesiapan ekspor</p>
            <p className="mt-0.5 text-xs">
              Skor ini memandu persiapan Anda - <strong>bukan sertifikasi
              resmi</strong> dan bukan jaminan keberhasilan ekspor. Rubrik
              penilaian terbuka di repositori.
            </p>
          </div>
        </div>
      </Alert>

      <Card className="flex flex-col items-center gap-6 md:flex-row md:items-center">
        <RadialGauge score={data.total} band={data.band.label} color={data.band.color} />
        <div className="flex-1 text-center md:text-left">
          <p className="text-xs text-slate-400">
            Update: {new Date(data.created_at).toLocaleDateString("id-ID")}
          </p>
          <h2 className="mt-1 text-xl font-bold text-slate-900">
            {data.total >= 80
              ? "Bisnis Anda siap menjajaki ekspor!"
              : data.total >= 60
                ? "Bisnis Anda hampir siap ekspor!"
                : "Masih ada persiapan yang perlu dilakukan."}
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            Lihat gap analysis di bawah untuk langkah yang paling berdampak.
          </p>
          <div className="mt-4 flex flex-wrap justify-center gap-3 md:justify-start">
            <Button variant="secondary" onClick={onRetake}>
              Ulang Assessment
            </Button>
          </div>
        </div>
      </Card>

      <div className="grid grid-cols-2 gap-4 md:grid-cols-5">
        {data.dimensions.map((d) => {
          const Icon = DIMENSION_ICONS[d.key] ?? Award;
          const meta = STATUS_META[d.status];
          return (
            <Card key={d.key} className="p-4 text-center">
              <span
                className={cn(
                  "mx-auto mb-2 flex h-10 w-10 items-center justify-center rounded-lg",
                  meta.badge,
                )}
              >
                <Icon className="h-5 w-5" aria-hidden />
              </span>
              <p className={cn("font-mono text-2xl font-extrabold", meta.text)}>
                {Math.round(d.score)}
              </p>
              <p className="mt-1 text-xs text-slate-500">{d.label}</p>
              <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-slate-100">
                <div
                  className={cn("h-full rounded-full", meta.bar)}
                  style={{ width: `${d.score}%` }}
                />
              </div>
            </Card>
          );
        })}
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <h3 className="mb-4 text-base font-bold text-slate-900">
            Gap Analysis & Langkah Selanjutnya
          </h3>
          <div className="space-y-4">
            {data.gaps.map((gap) => {
              const meta = STATUS_META[gap.status];
              return (
                <div
                  key={gap.key}
                  className={cn("rounded-r-lg border-l-4 p-4", meta.card)}
                >
                  <div className="flex items-center justify-between gap-2">
                    <p className="text-sm font-semibold text-slate-900">
                      {gap.label}
                    </p>
                    <span
                      className={cn(
                        "rounded-full px-2 py-0.5 text-xs font-semibold",
                        meta.badge,
                      )}
                    >
                      {gap.priority}
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-slate-600">{gap.summary}</p>
                  <div className="mt-2 flex flex-wrap items-center gap-x-2 gap-y-1">
                    {gap.links.map((link, i) => (
                      <span key={link.href} className="flex items-center gap-2">
                        {i > 0 && <span className="text-xs text-slate-300">|</span>}
                        {link.internal ? (
                          <Link
                            href={link.href}
                            className="text-xs font-semibold text-pasok-600 hover:underline"
                          >
                            {link.label}
                          </Link>
                        ) : (
                          <a
                            href={link.href}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 text-xs font-semibold text-pasok-600 hover:underline"
                          >
                            {link.label}
                            <ExternalLink className="h-3 w-3" aria-hidden />
                          </a>
                        )}
                      </span>
                    ))}
                  </div>
                </div>
              );
            })}
            {data.strengths.map((s) => (
              <div
                key={s.key}
                className="rounded-r-lg border-l-4 border-l-emerald-400 bg-emerald-50 p-4"
              >
                <p className="text-sm font-semibold text-slate-900">
                  {s.label} - Siap
                </p>
                <p className="mt-1 text-xs text-slate-600">
                  Skor {Math.round(s.score)}/100. Pertahankan dan dokumentasikan
                  sebagai nilai jual ke buyer.
                </p>
              </div>
            ))}
          </div>
        </Card>

        <div className="space-y-6">
          <Card>
            <h3 className="mb-4 text-base font-bold text-slate-900">
              Estimasi Waktu
            </h3>
            {data.timeline.items.length === 0 ? (
              <p className="text-sm text-slate-600">
                Tidak ada sertifikasi/persiapan tertunda dari jawaban Anda. 🎉
              </p>
            ) : (
              <>
                <div className="mb-4 text-center">
                  <p className="font-mono text-4xl font-extrabold text-pasok-700">
                    ~{data.timeline.months}
                  </p>
                  <p className="text-sm text-slate-500">
                    bulan menuju siap ekspor (estimasi)
                  </p>
                </div>
                <div className="space-y-3">
                  {data.timeline.items.map((item) => (
                    <div key={item.item} className="flex items-center gap-3">
                      <span className="h-2 w-2 rounded-full bg-pasok-500" aria-hidden />
                      <span className="flex-1 text-xs text-slate-600">{item.item}</span>
                      <span className="font-mono text-xs text-slate-500">
                        {item.months < 1 ? "<1" : item.months} bln
                      </span>
                    </div>
                  ))}
                </div>
              </>
            )}
            <p className="mt-4 text-[11px] text-slate-400">{data.timeline.note}</p>
          </Card>

          <Card>
            <h3 className="mb-1 text-base font-bold text-slate-900">Pasar Potensial</h3>
            <p className="mb-4 text-xs text-slate-500">{data.markets.category_label}</p>
            <div className="space-y-3">
              {data.markets.items.map((m) => (
                <div
                  key={m.market}
                  className="flex items-center gap-3 rounded-lg bg-slate-50 p-3"
                >
                  <span className="text-xl">{m.flag}</span>
                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-semibold text-slate-800">{m.market}</p>
                    <p className="text-xs text-slate-500">{m.reason}</p>
                  </div>
                  <span
                    className={cn(
                      "rounded-full px-2 py-0.5 text-xs font-semibold",
                      m.potential === "Tinggi"
                        ? "bg-emerald-100 text-emerald-700"
                        : "bg-amber-100 text-amber-700",
                    )}
                  >
                    {m.potential}
                  </span>
                </div>
              ))}
            </div>
            <p className="mt-4 text-[11px] text-slate-400">{data.markets.note}</p>
          </Card>
        </div>
      </div>

      <Card>
        <h3 className="mb-4 text-sm font-semibold text-slate-700">
          Data yang Digunakan
        </h3>
        <div className="space-y-2">
          {data.data_used.map((entry) => (
            <div
              key={entry.item}
              className="flex items-center gap-3 rounded-lg bg-slate-50 p-3"
            >
              {entry.status === "used" ? (
                <CheckCircle className="h-4 w-4 shrink-0 text-emerald-500" aria-hidden />
              ) : (
                <MinusCircle className="h-4 w-4 shrink-0 text-slate-300" aria-hidden />
              )}
              <div className="min-w-0 flex-1">
                <p className="text-sm font-medium text-slate-800">{entry.item}</p>
                <p
                  className={cn(
                    "text-xs",
                    entry.status === "used" ? "text-emerald-600" : "text-slate-400",
                  )}
                >
                  {entry.detail}
                </p>
              </div>
            </div>
          ))}
        </div>
      </Card>

      {history.data && history.data.count >= 2 && (
        <Card>
          <h3 className="mb-4 text-sm font-semibold text-slate-700">
            Riwayat Assessment
          </h3>
          <div className="space-y-2">
            {history.data.history.map((h) => (
              <div
                key={h.created_at}
                className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-2 text-sm"
              >
                <span className="text-slate-600">
                  {new Date(h.created_at).toLocaleDateString("id-ID")}
                </span>
                <span className="text-xs text-slate-500">{h.band}</span>
                <span className="font-mono font-bold text-pasok-700">{h.total}</span>
              </div>
            ))}
          </div>
        </Card>
      )}
    </div>
  );
}

export default function EksporPage() {
  const score = useExportScore();
  const [formOpen, setFormOpen] = useState(false);
  const questionnaire = useQuestionnaire(formOpen);

  const showForm = formOpen && questionnaire.data;

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <header className="fade-up">
        <h1 className="text-2xl font-bold text-slate-900">Kesiapan Ekspor</h1>
        <p className="mt-1 text-sm text-slate-500">
          Export Readiness Assessment - ukur kesiapan bisnis Anda menembus pasar
          luar negeri dari 5 dimensi.
        </p>
      </header>

      {score.isLoading && <Card className="h-96 animate-pulse bg-slate-100" />}

      {showForm && (
        <QuestionnaireForm
          questionnaire={questionnaire.data}
          initialAnswers={score.data?.answers ?? {}}
          onCancel={score.data ? () => setFormOpen(false) : null}
        />
      )}
      {formOpen && questionnaire.isLoading && (
        <Card className="h-96 animate-pulse bg-slate-100" />
      )}

      {!formOpen && score.isError && <IntroState onStart={() => setFormOpen(true)} />}

      {!showForm && score.data && (
        <ScoreView data={score.data} onRetake={() => setFormOpen(true)} />
      )}
    </div>
  );
}
