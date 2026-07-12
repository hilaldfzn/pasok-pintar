import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@/lib/api";

export interface CreditScoreResponse {
  score: number;
  band: string;
  color: string;
  breakdown: {
    velocity: number;
    consistency: number;
    growth: number;
    reliability: number;
    digital: number;
  };
  tips: {
    factor: string;
    current_score: number;
    title: string;
    body: string;
    est_points: string;
  }[];
  model_version: string;
  is_simulated: boolean;
  computed_at: string;
  consent_at: string | null;
}

export interface CreditHistoryResponse {
  history: {
    score: number;
    band: string;
    computed_at: string;
  }[];
  count: number;
}

export const useCreditScore = () =>
  useQuery<CreditScoreResponse>({
    queryKey: ["credit-score"],
    queryFn: () => api<CreditScoreResponse>("/credit/score"),
    retry: false,
  });

export const useCreditHistory = () =>
  useQuery<CreditHistoryResponse>({
    queryKey: ["credit-history"],
    queryFn: () => api<CreditHistoryResponse>("/credit/history"),
    retry: false,
  });

export const useStoreConsent = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () =>
      api("/credit/consent", {
        method: "POST",
        body: JSON.stringify({ consent: true }),
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["credit-score"] });
    },
  });
};

export const useComputeScore = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () =>
      api("/credit/compute", {
        method: "POST",
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["credit-score"] });
      qc.invalidateQueries({ queryKey: ["credit-history"] });
    },
  });
};
