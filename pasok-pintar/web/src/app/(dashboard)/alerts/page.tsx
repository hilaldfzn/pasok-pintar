"use client";

import { BellOff, BellRing, Trash2 } from "lucide-react";

import { Alert, Button, Card, cn } from "@/components/ui/primitives";
import {
  useAlertRules,
  useAlerts,
  useDeleteAlertRule,
  formatRupiah,
} from "@/lib/queries/radar";

const CONDITION_LABEL: Record<string, string> = {
  above: "Harga di atas",
  below: "Harga di bawah",
  forecast_spike: "Prediksi lonjakan ≥10%",
};

export default function AlertsPage() {
  const alerts = useAlerts();
  const rules = useAlertRules();
  const deleteRule = useDeleteAlertRule();

  return (
    <div className="mx-auto max-w-4xl space-y-8">
      <header className="fade-up">
        <h1 className="text-2xl font-bold text-slate-900">Notifikasi</h1>
        <p className="mt-1 text-sm text-slate-500">
          Peringatan harga dari aturan yang Anda pasang di PasokRadar — dipindai
          setiap pagi setelah data PIHPS masuk.
        </p>
      </header>

      <section className="space-y-3" aria-label="Aturan alert aktif">
        <h2 className="text-lg font-semibold text-slate-800">Aturan aktif</h2>
        {rules.data && rules.data.length === 0 && (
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

      <section className="space-y-3" aria-label="Riwayat notifikasi">
        <h2 className="text-lg font-semibold text-slate-800">Riwayat</h2>
        {alerts.isError && (
          <Alert tone="error">Gagal memuat notifikasi.</Alert>
        )}
        {alerts.data && alerts.data.length === 0 && (
          <Card className="flex items-center gap-3 text-sm text-slate-500">
            <BellOff className="h-5 w-5 text-slate-300" aria-hidden />
            Belum ada notifikasi yang terbit.
          </Card>
        )}
        {(alerts.data ?? []).map((a) => (
          <Card
            key={a.id}
            className={cn(
              "flex items-start gap-3 py-4",
              a.severity === "high" && "border-amber-300",
            )}
          >
            <span
              className={cn(
                "mt-0.5 rounded-lg p-2",
                a.severity === "high" ? "bg-amber-100" : "bg-pasok-50",
              )}
            >
              <BellRing
                className={cn(
                  "h-4 w-4",
                  a.severity === "high" ? "text-amber-700" : "text-pasok-700",
                )}
                aria-hidden
              />
            </span>
            <div>
              <p className="text-sm font-semibold text-slate-800">{a.title}</p>
              {a.body && <p className="mt-0.5 text-sm text-slate-500">{a.body}</p>}
              <p className="mt-1 text-xs text-slate-400">
                {new Date(a.created_at).toLocaleString("id-ID")}
              </p>
            </div>
          </Card>
        ))}
      </section>
    </div>
  );
}
