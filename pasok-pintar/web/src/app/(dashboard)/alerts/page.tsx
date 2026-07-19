"use client";

import {
  AlertOctagon,
  AlertTriangle,
  BellOff,
  CalendarDays,
  CheckCheck,
  CheckCircle2,
  CloudRain,
  Info,
  LineChart,
  Trash2,
  TrendingUp,
} from "lucide-react";
import Link from "next/link";
import { useState } from "react";

import { Alert, Button, Card, cn } from "@/components/ui/primitives";
import { formatRupiah } from "@/lib/queries/radar";
import {
  type AlertCategory,
  type AlertItem,
  type AlertSeverity,
  useAlertRules,
  useAlerts,
  useAlertSummary,
  useDeleteAlertRule,
  useMarkAlertRead,
  useMarkAllAlertsRead,
} from "@/lib/queries/siaga";

const CONDITION_LABEL: Record<string, string> = {
  above: "Harga di atas",
  below: "Harga di bawah",
  forecast_spike: "Prediksi lonjakan ≥10%",
};

const SEVERITY_META: Record<
  AlertSeverity,
  { label: string; border: string; iconBox: string; badge: string }
> = {
  high: {
    label: "KRITIS",
    border: "border-l-red-500",
    iconBox: "bg-red-50 text-red-500",
    badge: "bg-red-100 text-red-700",
  },
  medium: {
    label: "PERINGATAN",
    border: "border-l-amber-500",
    iconBox: "bg-amber-50 text-amber-500",
    badge: "bg-amber-100 text-amber-700",
  },
  low: {
    label: "INFO",
    border: "border-l-blue-400",
    iconBox: "bg-blue-50 text-blue-500",
    badge: "bg-blue-100 text-blue-700",
  },
};

const CATEGORY_META: Record<AlertCategory, { label: string; icon: typeof TrendingUp }> = {
  harga: { label: "Harga", icon: TrendingUp },
  prediksi: { label: "Prediksi", icon: LineChart },
  cuaca: { label: "Cuaca", icon: CloudRain },
  kalender: { label: "Kalender", icon: CalendarDays },
};

const SEVERITY_FILTERS = [
  { value: "all", label: "Semua" },
  { value: "high", label: "Kritis" },
  { value: "medium", label: "Peringatan" },
  { value: "low", label: "Info" },
] as const;

function FilterChip({
  active,
  onClick,
  children,
}: {
  active: boolean;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      onClick={onClick}
      className={cn(
        "rounded-full border px-3 py-1.5 text-xs font-medium transition-colors",
        active
          ? "border-pasok-200 bg-pasok-50 text-pasok-700"
          : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50",
      )}
    >
      {children}
    </button>
  );
}

function SummaryCard({
  label,
  value,
  icon: Icon,
  tone,
}: {
  label: string;
  value: number | undefined;
  icon: typeof AlertOctagon;
  tone: string;
}) {
  return (
    <Card className="flex items-center gap-3 p-4">
      <span className={cn("flex h-10 w-10 items-center justify-center rounded-lg", tone)}>
        <Icon className="h-5 w-5" aria-hidden />
      </span>
      <div>
        <p className="text-xs text-slate-400">{label}</p>
        <p className="font-mono text-xl font-bold text-slate-900">{value ?? "–"}</p>
      </div>
    </Card>
  );
}

function AlertCard({ alert }: { alert: AlertItem }) {
  const markRead = useMarkAlertRead();
  const severity = SEVERITY_META[alert.severity];
  const CategoryIcon = CATEGORY_META[alert.category].icon;
  const timestamp = new Date(alert.created_at).toLocaleString("id-ID", {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });

  return (
    <Card
      className={cn(
        "border-l-4 p-5 transition-shadow hover:shadow-md",
        severity.border,
        alert.read && "bg-slate-50/60",
      )}
    >
      <div className="flex items-start gap-4">
        <span
          className={cn(
            "flex h-10 w-10 shrink-0 items-center justify-center rounded-lg",
            severity.iconBox,
          )}
        >
          <CategoryIcon className="h-5 w-5" aria-hidden />
        </span>
        <div className="min-w-0 flex-1">
          <div className="mb-1 flex flex-wrap items-center gap-2">
            <span
              className={cn(
                "rounded-full px-2 py-0.5 text-xs font-bold",
                severity.badge,
              )}
            >
              {severity.label}
            </span>
            <span className="text-xs text-slate-400">{timestamp}</span>
            {!alert.read && (
              <span
                className="h-2 w-2 animate-pulse rounded-full bg-red-500"
                aria-label="Belum dibaca"
              />
            )}
          </div>
          <h3 className={cn("font-bold text-slate-900", alert.read && "text-slate-600")}>
            {alert.title}
          </h3>
          {alert.body && (
            <p className="mt-1 text-sm leading-relaxed text-slate-600">{alert.body}</p>
          )}
          <div className="mt-3 flex flex-wrap items-center gap-3">
            {alert.action && (
              <Link
                href={alert.action.href}
                className="rounded-lg bg-pasok-600 px-3 py-1.5 text-xs font-semibold text-white transition-colors hover:bg-pasok-700"
              >
                {alert.action.label}
              </Link>
            )}
            {!alert.read && (
              <Button
                variant="ghost"
                className="px-3 py-1.5 text-xs"
                onClick={() => markRead.mutate(alert.id)}
                loading={markRead.isPending}
              >
                Tandai Dibaca
              </Button>
            )}
            <span className="ml-auto text-xs text-slate-400">
              Sumber: {alert.source}
            </span>
          </div>
        </div>
      </div>
    </Card>
  );
}

export default function AlertsPage() {
  const alerts = useAlerts();
  const summary = useAlertSummary();
  const rules = useAlertRules();
  const deleteRule = useDeleteAlertRule();
  const markAll = useMarkAllAlertsRead();
  const [severityFilter, setSeverityFilter] = useState<"all" | AlertSeverity>("all");
  const [categoryFilter, setCategoryFilter] = useState<"all" | AlertCategory>("all");

  const feed = (alerts.data ?? []).filter(
    (a) =>
      (severityFilter === "all" || a.severity === severityFilter) &&
      (categoryFilter === "all" || a.category === categoryFilter),
  );

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <header className="fade-up flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Alerts</h1>
          <p className="mt-1 text-sm text-slate-500">
            Supply Risk Alert System — early warning gangguan supply chain,
            dipindai setiap pagi dari harga PIHPS, prakiraan cuaca & kalender
            nasional.
          </p>
        </div>
        {(summary.data?.unread ?? 0) > 0 && (
          <Button
            variant="secondary"
            onClick={() => markAll.mutate()}
            loading={markAll.isPending}
          >
            <CheckCheck className="h-4 w-4" aria-hidden /> Tandai Semua Dibaca
          </Button>
        )}
      </header>

      <div className="fade-up grid grid-cols-2 gap-4 lg:grid-cols-4">
        <SummaryCard
          label="Kritis"
          value={summary.data?.critical}
          icon={AlertOctagon}
          tone="bg-red-50 text-red-500"
        />
        <SummaryCard
          label="Peringatan"
          value={summary.data?.warning}
          icon={AlertTriangle}
          tone="bg-amber-50 text-amber-500"
        />
        <SummaryCard
          label="Info"
          value={summary.data?.info}
          icon={Info}
          tone="bg-blue-50 text-blue-500"
        />
        <SummaryCard
          label="Dibaca"
          value={summary.data?.read}
          icon={CheckCircle2}
          tone="bg-emerald-50 text-emerald-500"
        />
      </div>

      <div className="fade-up flex flex-wrap items-center gap-2" aria-label="Filter notifikasi">
        <span className="text-xs text-slate-400">Filter:</span>
        {SEVERITY_FILTERS.map((f) => (
          <FilterChip
            key={f.value}
            active={severityFilter === f.value}
            onClick={() => setSeverityFilter(f.value)}
          >
            {f.label}
          </FilterChip>
        ))}
        <span className="mx-1 h-4 w-px bg-slate-200" aria-hidden />
        <FilterChip
          active={categoryFilter === "all"}
          onClick={() => setCategoryFilter("all")}
        >
          Semua kategori
        </FilterChip>
        {(Object.keys(CATEGORY_META) as AlertCategory[]).map((c) => (
          <FilterChip
            key={c}
            active={categoryFilter === c}
            onClick={() => setCategoryFilter(c)}
          >
            {CATEGORY_META[c].label}
          </FilterChip>
        ))}
      </div>

      <section className="space-y-3" aria-label="Daftar peringatan">
        {alerts.isError && <Alert tone="error">Gagal memuat notifikasi.</Alert>}
        {alerts.data && feed.length === 0 && (
          <Card className="flex items-center gap-3 text-sm text-slate-500">
            <BellOff className="h-5 w-5 text-slate-300" aria-hidden />
            {alerts.data.length === 0
              ? "Tidak ada peringatan aktif — sistem memantau harga, cuaca & kalender setiap pagi."
              : "Tidak ada peringatan yang cocok dengan filter."}
          </Card>
        )}
        {feed.map((a) => (
          <AlertCard key={a.id} alert={a} />
        ))}
      </section>

      <section className="space-y-3" aria-label="Aturan alert aktif">
        <h2 className="text-lg font-semibold text-slate-800">Aturan harga aktif</h2>
        {rules.data?.length === 0 && (
          <Card className="text-sm text-slate-500">
            Belum ada aturan. Buka detail komoditas di PasokRadar lalu pilih
            &ldquo;Pasang Alert Harga&rdquo;.
          </Card>
        )}
        {(rules.data ?? []).map((rule) => (
          <Card key={rule.id} className="flex items-center justify-between gap-3 py-4">
            <div>
              <p className="text-sm font-semibold text-slate-800">
                {rule.commodity} · {rule.region}
              </p>
              <p className="text-xs text-slate-500">
                {CONDITION_LABEL[rule.condition]}
                {rule.threshold != null && ` ${formatRupiah(rule.threshold)}`}
              </p>
            </div>
            <Button
              variant="ghost"
              aria-label="Hapus aturan"
              onClick={() => deleteRule.mutate(rule.id)}
              loading={deleteRule.isPending}
            >
              <Trash2 className="h-4 w-4 text-slate-400" aria-hidden />
            </Button>
          </Card>
        ))}
      </section>
    </div>
  );
}
