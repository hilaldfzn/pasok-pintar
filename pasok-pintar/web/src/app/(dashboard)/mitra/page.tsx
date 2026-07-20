"use client";

import {
  Award,
  BadgeCheck,
  ChevronDown,
  Factory,
  Info,
  MapPin,
  Search,
  Star,
} from "lucide-react";
import { useSearchParams } from "next/navigation";
import { Suspense, useState } from "react";

import { Alert, Badge, Button, Card, Input, cn } from "@/components/ui/primitives";
import { formatRupiah } from "@/lib/format";
import {
  type MatchResponse,
  type MatchResult,
  useCommodityOptions,
  useMatchMutation,
} from "@/lib/queries/mitra";
import { useRegions } from "@/lib/queries/radar";
import { useAuthStore } from "@/stores/auth";

const BADGE_LABEL: Record<string, string> = {
  harga_terbaik: "Harga Terbaik",
  terdekat: "Terdekat",
  rating_tertinggi: "Rating Tertinggi",
};

const FACTOR_LABEL: Record<string, string> = {
  distance: "Jarak",
  price: "Harga",
  rating: "Rating",
  availability: "Ketersediaan",
  reliability: "Reliabilitas",
};

function ScoreBreakdown({
  result,
  weights,
}: {
  result: MatchResult;
  weights: MatchResponse["weights"];
}) {
  return (
    <div className="mt-3 space-y-1.5 rounded-lg bg-slate-50 p-3">
      {(Object.keys(FACTOR_LABEL) as (keyof typeof FACTOR_LABEL)[]).map((k) => {
        const value = result.score_breakdown[k as keyof MatchResult["score_breakdown"]];
        return (
          <div key={k} className="flex items-center gap-2 text-xs">
            <span className="w-24 text-slate-500">
              {FACTOR_LABEL[k]}{" "}
              <span className="text-slate-400">
                ({Math.round(weights[k as keyof MatchResponse["weights"]] * 100)}%)
              </span>
            </span>
            <div className="h-1.5 flex-1 rounded-full bg-slate-200">
              <div
                className="h-1.5 rounded-full bg-pasok-500"
                style={{ width: `${value}%` }}
              />
            </div>
            <span className="w-10 text-right font-mono font-semibold text-slate-700">
              {value.toFixed(0)}
            </span>
          </div>
        );
      })}
      <p className="pt-1 text-[11px] text-slate-400">
        Skor = Σ (faktor × bobot). Reliabilitas supplier kurasi = estimasi awal.
      </p>
    </div>
  );
}

function ResultCard({
  result,
  weights,
  selected,
  onToggle,
  isBest,
  index,
}: {
  result: MatchResult;
  weights: MatchResponse["weights"];
  selected: boolean;
  onToggle: () => void;
  isBest?: boolean;
  index: number;
}) {
  const [open, setOpen] = useState(false);

  // Cycle icon background colors
  const iconStyles = [
    "bg-pasok-50 text-pasok-600",
    "bg-amber-50 text-amber-600",
    "bg-slate-100 text-slate-500",
    "bg-blue-50 text-blue-600",
  ];
  const iconClass = iconStyles[index % 4];

  return (
    <Card
      className={cn(
        "transition-shadow",
        selected && "ring-2 ring-pasok-500",
        isBest && "border-2 border-pasok-200",
      )}
    >
      <div className="flex items-start gap-4">
        {/* Icon Container */}
        <div
          className={cn(
            "flex h-12 w-12 shrink-0 items-center justify-center rounded-xl",
            iconClass,
          )}
        >
          <Factory className="h-6 w-6" aria-hidden />
        </div>

        {/* Main Content */}
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2">
            {isBest && (
              <Badge variant="teal" className="bg-pasok-600 text-white">
                Best Match
              </Badge>
            )}
            <h3 className="font-semibold text-slate-800">{result.supplier.name}</h3>
            {result.supplier.verified && (
              <BadgeCheck className="h-4 w-4 text-pasok-600" aria-label="Terverifikasi" />
            )}
            {result.badges.map((b) => (
              <span
                key={b}
                className="rounded-full bg-amber-100 px-2 py-0.5 text-[11px] font-semibold text-amber-700"
              >
                {BADGE_LABEL[b] ?? b}
              </span>
            ))}
          </div>
          <p className="mt-0.5 flex items-center gap-1 text-xs text-slate-500">
            <MapPin className="h-3.5 w-3.5" aria-hidden />
            {result.supplier.city} · {result.distance_km} km
            <Star className="ml-2 h-3.5 w-3.5 text-amber-500" aria-hidden />
            {result.supplier.rating.toFixed(1)}
          </p>
        </div>

        {/* CTA Column */}
        <div className="hidden shrink-0 flex-col gap-2 sm:flex">
          <Button
            onClick={() => alert("Fitur kontak supplier segera hadir")}
            className="px-4 py-2 text-sm"
          >
            Hubungi
          </Button>
          <Button
            variant="secondary"
            onClick={onToggle}
            className={cn("px-4 py-2 text-sm", selected && "bg-pasok-50 border-pasok-500")}
          >
            {selected ? "✓ Dipilih" : "Bandingkan"}
          </Button>
        </div>
      </div>

      {/* 4-Column Stat Grid */}
      <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4">
        <div>
          <p className="text-xs text-slate-500">Harga/kg</p>
          <p
            className={cn(
              "mt-1 font-mono text-sm font-bold",
              result.savings_vs_market_pct !== null && result.savings_vs_market_pct > 0
                ? "text-emerald-600"
                : "text-slate-900",
            )}
          >
            {formatRupiah(result.offer.price)}
          </p>
          {result.savings_vs_market_pct !== null && (
            <p className="mt-0.5 text-xs text-slate-500">
              {result.savings_vs_market_pct > 0 ? "↓" : "↑"}{" "}
              {Math.abs(result.savings_vs_market_pct)}% vs pasar
            </p>
          )}
        </div>

        <div>
          <p className="text-xs text-slate-500">Estimasi total</p>
          <p className="mt-1 font-mono text-sm font-bold text-slate-900">
            {formatRupiah(result.offer.est_total)}
          </p>
        </div>

        <div>
          <p className="text-xs text-slate-500">Stok</p>
          <p className="mt-1 font-mono text-sm font-bold text-slate-900">
            {result.offer.stock_qty !== null ? `${result.offer.stock_qty} kg` : "-"}
          </p>
        </div>

        <div>
          <p className="text-xs text-slate-500">Waktu kirim</p>
          <p className="mt-1 font-mono text-sm font-bold text-slate-900">
            ±{result.offer.lead_time_days} hari
          </p>
        </div>
      </div>

      {/* Score Badge + Breakdown Toggle */}
      <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3">
        <button
          onClick={() => setOpen((v) => !v)}
          className="inline-flex items-center gap-1 text-xs font-semibold text-pasok-700 hover:underline"
        >
          <ChevronDown
            className={cn("h-3.5 w-3.5 transition-transform", open && "rotate-180")}
            aria-hidden
          />
          Kenapa skor ini?
        </button>
        <span className="inline-flex items-center gap-1 rounded-full bg-pasok-50 px-2.5 py-1 text-xs font-semibold text-pasok-800">
          <Award className="h-3.5 w-3.5" aria-hidden />
          Skor {result.score_total}
        </span>
      </div>
      {open && <ScoreBreakdown result={result} weights={weights} />}

      {/* Mobile CTAs */}
      <div className="mt-3 flex gap-2 sm:hidden">
        <Button
          onClick={() => alert("Fitur kontak supplier segera hadir")}
          className="flex-1 text-sm"
        >
          Hubungi
        </Button>
        <Button
          variant="secondary"
          onClick={onToggle}
          className={cn("flex-1 text-sm", selected && "bg-pasok-50 border-pasok-500")}
        >
          {selected ? "✓ Dipilih" : "Bandingkan"}
        </Button>
      </div>
    </Card>
  );
}

function ComparisonTable({
  results,
}: {
  results: MatchResult[];
}) {
  const rows: [string, (r: MatchResult) => string][] = [
    ["Harga/kg", (r) => formatRupiah(r.offer.price)],
    ["Estimasi total", (r) => formatRupiah(r.offer.est_total)],
    ["Jarak", (r) => `${r.distance_km} km`],
    ["Rating", (r) => r.supplier.rating.toFixed(1)],
    ["Stok", (r) => (r.offer.stock_qty !== null ? `${r.offer.stock_qty} kg` : "-")],
    ["Waktu kirim", (r) => `±${r.offer.lead_time_days} hari`],
    ["Skor total", (r) => String(r.score_total)],
  ];
  return (
    <Card className="overflow-x-auto">
      <h2 className="mb-3 text-sm font-semibold text-slate-700">Perbandingan</h2>
      <table className="w-full min-w-[480px] text-sm">
        <thead>
          <tr className="border-b border-slate-200 text-left text-xs text-slate-500">
            <th className="py-2 pr-4"></th>
            {results.map((r) => (
              <th key={r.supplier.id} className="py-2 pr-4 font-semibold text-slate-700">
                {r.supplier.name}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map(([label, fn]) => (
            <tr key={label} className="border-b border-slate-100">
              <td className="py-2 pr-4 text-xs text-slate-500">{label}</td>
              {results.map((r) => (
                <td key={r.supplier.id} className="py-2 pr-4 font-mono text-slate-800">
                  {fn(r)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </Card>
  );
}

function MitraInner() {
  const searchParams = useSearchParams();
  const user = useAuthStore((s) => s.user);
  const regions = useRegions();
  const cityRegions = (regions.data ?? []).filter((r) =>
    // only supported buyer cities (they have coordinates)
    ["Bandung", "Bogor", "Bekasi", "Jakarta", "Tangerang", "Semarang", "Yogyakarta", "Surabaya", "Medan", "Palembang"].includes(r.city),
  );
  const defaultRegion =
    cityRegions.some((r) => r.city === user?.city) && user?.city ? user.city : "Bandung";

  const [region, setRegion] = useState<string | null>(null);
  // prefill from PasokTarget's "Cari supplier" link (?commodity=com_17&qty=120)
  const [commodity, setCommodity] = useState(
    searchParams.get("commodity") ?? "com_14",
  );
  const [quantity, setQuantity] = useState(searchParams.get("qty") ?? "100");
  const [budget, setBudget] = useState("");
  const [compare, setCompare] = useState<string[]>([]);
  const selectedRegion = region ?? defaultRegion;

  const options = useCommodityOptions(selectedRegion);
  const match = useMatchMutation();

  const submit = () =>
    match.mutate(
      {
        commodity_slug: commodity,
        quantity: Number(quantity),
        region_city: selectedRegion,
        ...(budget ? { max_budget: Number(budget) } : {}),
      },
      { onSuccess: () => setCompare([]) },
    );

  const data = match.data;
  const compared = (data?.results ?? []).filter((r) =>
    compare.includes(r.supplier.id),
  );

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <header className="fade-up">
        <h1 className="text-2xl font-bold text-slate-900">PasokMitra</h1>
        <p className="mt-1 text-sm text-slate-500">
          Temukan supplier terbaik - skor transparan berbasis jarak, harga pasar
          riil (PIHPS), rating, ketersediaan, dan reliabilitas.
        </p>
      </header>

      <Card className="fade-up fade-up-1">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <label className="text-sm text-slate-600">
            Bahan baku
            <select
              value={commodity}
              onChange={(e) => setCommodity(e.target.value)}
              className="mt-1 block w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm"
            >
              {(options.data ?? []).map((c) => (
                <option key={c.slug} value={c.slug}>
                  {c.name}
                </option>
              ))}
            </select>
          </label>
          <Input
            label="Jumlah (kg)"
            type="number"
            min={1}
            value={quantity}
            onChange={(e) => setQuantity(e.target.value)}
          />
          <label className="text-sm text-slate-600">
            Lokasi usaha
            <select
              value={selectedRegion}
              onChange={(e) => setRegion(e.target.value)}
              className="mt-1 block w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm"
            >
              {cityRegions.map((r) => (
                <option key={r.city} value={r.city}>
                  {r.city}
                </option>
              ))}
            </select>
          </label>
          <Input
            label="Budget maks. (opsional)"
            type="number"
            placeholder="Rp"
            value={budget}
            onChange={(e) => setBudget(e.target.value)}
          />
        </div>
        <Button
          className="mt-4"
          onClick={submit}
          loading={match.isPending}
          disabled={!quantity || Number(quantity) <= 0}
        >
          <Search className="h-4 w-4" aria-hidden /> Cari Supplier
        </Button>
      </Card>

      {match.isError && (
        <Alert tone="error">Pencarian gagal - periksa input lalu coba lagi.</Alert>
      )}

      {data && (
        <>
          <div className="flex flex-wrap items-center justify-between gap-2 text-sm">
            <p className="text-slate-600">
              <span className="font-semibold">{data.results.length}</span> supplier untuk{" "}
              <span className="font-semibold">{data.commodity.name}</span> ·{" "}
              {data.buyer_region}
            </p>
            {data.market && (
              <p className="rounded-full bg-pasok-50 px-3 py-1 text-xs font-semibold text-pasok-800">
                Harga pasar ({data.market.date}): {formatRupiah(data.market.price)}/kg ·{" "}
                {data.market.source}
              </p>
            )}
          </div>

          <Alert tone="info">
            <Info className="mr-1 inline h-3.5 w-3.5" aria-hidden />
            {data.data_notice}
          </Alert>

          {data.results.length === 0 && (
            <Card className="text-sm text-slate-500">
              Tidak ada supplier yang cocok - coba longgarkan budget atau ubah jumlah.
            </Card>
          )}

          {compared.length >= 2 && <ComparisonTable results={compared} />}

          <div className="space-y-4">
            {data.results.map((r, index) => (
              <ResultCard
                key={r.supplier.id}
                result={r}
                weights={data.weights}
                selected={compare.includes(r.supplier.id)}
                onToggle={() =>
                  setCompare((prev) =>
                    prev.includes(r.supplier.id)
                      ? prev.filter((id) => id !== r.supplier.id)
                      : [...prev, r.supplier.id].slice(-3),
                  )
                }
                index={index}
                isBest={index === 0}
              />
            ))}
          </div>
        </>
      )}
    </div>
  );
}

export default function MitraPage() {
  return (
    <Suspense fallback={<Card className="mx-auto h-96 max-w-4xl animate-pulse bg-slate-100" />}>
      <MitraInner />
    </Suspense>
  );
}
