import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";

export interface SparkPoint {
  date: string;
  price: number;
}

export interface CommodityCard {
  slug: string;
  name: string;
  category: string | null;
  unit: string;
  latest_price: number;
  latest_date: string;
  delta_1d_pct: number | null;
  delta_7d_pct: number | null;
  sparkline: SparkPoint[];
}

export interface ForecastPoint {
  date: string;
  yhat: number;
  lo: number;
  hi: number;
}

export interface ForecastResponse {
  commodity: { slug: string; name: string; unit: string };
  region: string;
  source: string;
  current: { date: string; price: number };
  history_tail: SparkPoint[];
  forecast: ForecastPoint[];
  forecast_available: boolean;
  status_reason: string | null;
  model_version: string | null;
  run_date: string | null;
  accuracy: { mape_7d?: number; mape_14d?: number; mape_30d?: number } | null;
  low_confidence: boolean;
  recommendation: {
    action: "BELI_SEKARANG" | "TUNDA" | "STABIL";
    expected_change_pct: number;
    reason: string;
  } | null;
  last_data_date: string;
}

export const useRegions = () =>
  useQuery({
    queryKey: ["regions"],
    queryFn: () => api<{ city: string; province: string }[]>("/regions"),
    staleTime: Infinity,
  });

export const useCommodityGrid = (region: string) =>
  useQuery({
    queryKey: ["commodities", region],
    queryFn: () =>
      api<CommodityCard[]>(`/commodities?region=${encodeURIComponent(region)}`),
    enabled: !!region,
  });

export const useForecast = (slug: string, region: string, horizon: number) =>
  useQuery({
    queryKey: ["forecast", slug, region, horizon],
    queryFn: () =>
      api<ForecastResponse>(
        `/forecast/${slug}?region=${encodeURIComponent(region)}&horizon=${horizon}`,
      ),
    enabled: !!slug && !!region,
  });

export const formatRupiah = (value: number) =>
  new Intl.NumberFormat("id-ID", {
    style: "currency",
    currency: "IDR",
    maximumFractionDigits: 0,
  }).format(value);
