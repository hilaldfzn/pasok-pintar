/**
 * Public statistics queries for landing page.
 * No authentication required.
 */

import { useQuery } from "@tanstack/react-query";
import { api } from "../api";

export interface PublicStats {
  avg_credit_score: number | null;
  total_active_alerts: number;
  avg_weekly_demand: number | null;
  user_count: number;
  forecast_accuracy_pct: number | null;
}

/**
 * Fetch public aggregate statistics for landing page preview.
 * Shows platform-wide anonymized data, not individual user data.
 */
export function usePublicStats() {
  return useQuery({
    queryKey: ["stats", "public"],
    queryFn: () => api<PublicStats>("/stats/public", {}, false), // No retry, public endpoint
    staleTime: 5 * 60 * 1000, // 5 minutes - these stats don't change frequently
  });
}
