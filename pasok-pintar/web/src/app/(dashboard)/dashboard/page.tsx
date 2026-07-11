"use client";

import { useQuery } from "@tanstack/react-query";
import { Activity, Database, Timer } from "lucide-react";
import Link from "next/link";

import { Card, cn } from "@/components/ui/primitives";
import { apiHealth } from "@/lib/api";
import { useAuthStore } from "@/stores/auth";

const ROADMAP: {
  name: string;
  desc: string;
  status: string;
  href?: string;
}[] = [
  {
    name: "PasokRadar",
    desc: "Prediksi harga bahan baku 7–30 hari (data PIHPS Bank Indonesia).",
    status: "Aktif — data riil",
    href: "/radar",
  },
  {
    name: "PasokMitra",
    desc: "Pencarian & ranking supplier dengan skor transparan (harga pasar PIHPS riil).",
    status: "Aktif — supplier kurasi",
    href: "/mitra",
  },
  {
    name: "PasokTarget",
    desc: "Prediksi permintaan dari data penjualan + kalkulasi bahan baku (harga PIHPS riil).",
    status: "Aktif",
    href: "/target",
  },
  {
    name: "PasokModal",
    desc: "Simulasi skor kredit self-assessment berbasis data alternatif.",
    status: "Milestone M5 — direncanakan",
  },
];

export default function DashboardPage() {
  const user = useAuthStore((s) => s.user);
  const health = useQuery({ queryKey: ["health"], queryFn: apiHealth });

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <header className="fade-up">
        <h1 className="text-2xl font-bold text-slate-900">
          Halo, {user?.business_name ?? "UMKM"} 👋
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Selamat datang di PasokPintar — dari bahan baku sampai ekspor, semua
          terpantau &amp; terprediksi.
        </p>
      </header>

      <section aria-label="Status sistem" className="grid gap-4 sm:grid-cols-3">
        <Card className="fade-up fade-up-1">
          <div className="flex items-center gap-3">
            <span className="rounded-lg bg-pasok-50 p-2">
              <Activity className="h-5 w-5 text-pasok-700" aria-hidden />
            </span>
            <div>
              <p className="text-xs text-slate-500">Status API</p>
              <p
                className={cn(
                  "text-sm font-semibold",
                  health.data?.status === "ok" ? "text-emerald-600" : "text-amber-600",
                )}
              >
                {health.isLoading
                  ? "Memeriksa…"
                  : health.data?.status === "ok"
                    ? "Terhubung"
                    : "Tidak terhubung"}
              </p>
            </div>
          </div>
        </Card>
        <Card className="fade-up fade-up-2">
          <div className="flex items-center gap-3">
            <span className="rounded-lg bg-pasok-50 p-2">
              <Database className="h-5 w-5 text-pasok-700" aria-hidden />
            </span>
            <div>
              <p className="text-xs text-slate-500">Database</p>
              <p className="text-sm font-semibold text-slate-800">
                {health.data?.db === "ok" ? "Aktif" : "—"}
              </p>
            </div>
          </div>
        </Card>
        <Card className="fade-up fade-up-3">
          <div className="flex items-center gap-3">
            <span className="rounded-lg bg-pasok-50 p-2">
              <Timer className="h-5 w-5 text-pasok-700" aria-hidden />
            </span>
            <div>
              <p className="text-xs text-slate-500">Data harga terakhir (PIHPS)</p>
              <p className="text-sm font-semibold text-slate-800">
                {health.data?.last_price_date ??
                  (health.data?.last_successful_scrape_at
                    ? new Date(health.data.last_successful_scrape_at).toLocaleDateString("id-ID")
                    : "Belum ada")}
              </p>
            </div>
          </div>
        </Card>
      </section>

      <section aria-label="Roadmap fitur" className="space-y-3">
        <h2 className="text-lg font-semibold text-slate-800">Fitur PasokPintar</h2>
        <div className="grid gap-4 sm:grid-cols-2">
          {ROADMAP.map((f) => (
            <Card key={f.name} className="border-l-4 border-l-pasok-600">
              <h3 className="font-semibold text-slate-800">{f.name}</h3>
              <p className="mt-1 text-sm text-slate-500">{f.desc}</p>
              <div className="mt-3 flex items-center justify-between gap-2">
                <p
                  className={cn(
                    "inline-block rounded-full px-2.5 py-0.5 text-xs font-semibold",
                    f.href
                      ? "bg-emerald-100 text-emerald-700"
                      : "bg-amber-100 text-amber-700",
                  )}
                >
                  {f.status}
                </p>
                {f.href && (
                  <Link
                    href={f.href}
                    className="text-xs font-semibold text-pasok-700 hover:underline"
                  >
                    Buka →
                  </Link>
                )}
              </div>
            </Card>
          ))}
        </div>
        <p className="text-xs text-slate-400">
          Status fitur ditampilkan apa adanya sesuai kemajuan pengembangan — lihat
          README repositori untuk detail.
        </p>
      </section>
    </div>
  );
}
