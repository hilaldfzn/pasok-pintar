import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@/lib/api";
import { useAuthStore } from "@/stores/auth";

export interface UploadReport {
  accepted: number;
  rejected: number;
  warnings: string[];
  errors: { row: number; field: string; message: string }[];
  forecast_updated_products: string[];
}

export interface DemandResponse {
  products: string[];
  product: string | null;
  history: { week: string; qty: number }[];
  forecast: { week: string; yhat: number; lo: number; hi: number }[];
  ladder: {
    mode: "full" | "partial" | "short" | "naive";
    horizon_weeks: number;
    weeks_of_history: number;
    disclaimer: string | null;
  } | null;
  recommendation: {
    avg_weekly: number;
    next_4_weeks_total: number;
    peak_week: string;
    peak_qty: number;
  } | null;
  sample_mode: boolean;
  run_date: string | null;
}

export interface MaterialNeed {
  commodity: string;
  commodity_slug: string;
  unit: string;
  qty: number;
  products: string[];
  market_price: number | null;
  market_date: string | null;
  est_cost: number | null;
  price_trend: "naik" | "turun" | "stabil" | null;
}

export interface MaterialsResponse {
  weeks: number;
  region: string | null;
  price_source: string | null;
  needs: MaterialNeed[];
}

export interface SalesSummary {
  products: { product: string; rows: number; first_date: string; last_date: string }[];
  sample_mode: boolean;
  total_rows: number;
}

export const useSalesSummary = () =>
  useQuery({
    queryKey: ["sales-summary"],
    queryFn: () => api<SalesSummary>("/sales/summary"),
  });

export const useDemandForecast = (product: string | null) =>
  useQuery({
    queryKey: ["demand-forecast", product],
    queryFn: () =>
      api<DemandResponse>(
        product
          ? `/demand-forecast?product=${encodeURIComponent(product)}`
          : "/demand-forecast",
      ),
  });

export const useMaterialNeeds = (weeks: number) =>
  useQuery({
    queryKey: ["material-needs", weeks],
    queryFn: () => api<MaterialsResponse>(`/materials/needs?weeks=${weeks}`),
  });

function useInvalidateTarget() {
  const qc = useQueryClient();
  return () =>
    Promise.all([
      qc.invalidateQueries({ queryKey: ["sales-summary"] }),
      qc.invalidateQueries({ queryKey: ["demand-forecast"] }),
      qc.invalidateQueries({ queryKey: ["material-needs"] }),
    ]);
}

export const useUploadSales = () => {
  const invalidate = useInvalidateTarget();
  return useMutation({
    mutationFn: async (file: File) => {
      const form = new FormData();
      form.append("file", file);
      const token = useAuthStore.getState().accessToken;
      const base =
        process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";
      const res = await fetch(`${base}/sales/upload`, {
        method: "POST",
        headers: token ? { Authorization: `Bearer ${token}` } : {},
        body: form,
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(
          typeof body.detail === "string" ? body.detail : "Unggah gagal",
        );
      }
      return res.json() as Promise<UploadReport>;
    },
    onSuccess: () => invalidate(),
  });
};

export const useLoadSample = () => {
  const invalidate = useInvalidateTarget();
  return useMutation({
    mutationFn: () => api("/sales/load-sample", { method: "POST" }),
    onSuccess: () => invalidate(),
  });
};

export const CSV_TEMPLATE =
  "tanggal,produk,jumlah_terjual,pendapatan\n" +
  "2026-01-05,Keripik Singkong Original,120,1800000\n" +
  "2026-01-12,Keripik Singkong Original,95,1425000\n";
