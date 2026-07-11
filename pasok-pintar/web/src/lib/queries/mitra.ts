import { useMutation, useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";

export interface MatchBreakdown {
  distance: number;
  price: number;
  rating: number;
  availability: number;
  reliability: number;
}

export interface MatchResult {
  supplier: {
    id: string;
    name: string;
    city: string;
    province: string;
    rating: number;
    verified: boolean;
    is_seed: boolean;
  };
  offer: {
    price: number;
    min_order: number | null;
    stock_qty: number | null;
    lead_time_days: number;
    est_total: number;
  };
  distance_km: number;
  score_total: number;
  score_breakdown: MatchBreakdown;
  savings_vs_market_pct: number | null;
  badges: string[];
}

export interface MatchResponse {
  request_id: string;
  commodity: { slug: string; name: string; unit: string };
  buyer_region: string;
  market: { price: number; date: string; source: string } | null;
  weights: Record<keyof MatchBreakdown, number>;
  results: MatchResult[];
  data_notice: string;
}

export interface CommodityOption {
  slug: string;
  name: string;
  unit: string;
}

export const useCommodityOptions = (region: string) =>
  useQuery({
    queryKey: ["commodity-options", region],
    queryFn: () =>
      api<{ slug: string; name: string; unit: string }[]>(
        `/commodities?region=${encodeURIComponent(region)}`,
      ),
    staleTime: 3_600_000,
  });

export const useMatchMutation = () =>
  useMutation({
    mutationFn: (body: {
      commodity_slug: string;
      quantity: number;
      max_budget?: number;
      region_city?: string;
    }) =>
      api<MatchResponse>("/match", {
        method: "POST",
        body: JSON.stringify(body),
      }),
  });
