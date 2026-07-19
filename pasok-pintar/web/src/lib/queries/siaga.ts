import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@/lib/api";

export type AlertSeverity = "high" | "medium" | "low";
export type AlertCategory = "harga" | "prediksi" | "cuaca" | "kalender";

export interface AlertAction {
  label: string;
  href: string;
}

export interface AlertItem {
  id: string;
  type: string;
  category: AlertCategory;
  severity: AlertSeverity;
  title: string;
  body: string | null;
  source: string;
  action: AlertAction | null;
  commodity_slug: string | null;
  created_at: string;
  read: boolean;
}

export interface AlertSummary {
  critical: number;
  warning: number;
  info: number;
  read: number;
  unread: number;
}

export interface AlertRule {
  id: string;
  commodity: string;
  commodity_slug: string;
  region: string;
  condition: "above" | "below" | "forecast_spike";
  threshold: number | null;
}

export const useAlerts = () =>
  useQuery({
    queryKey: ["alerts"],
    queryFn: () => api<AlertItem[]>("/alerts?limit=100"),
  });

export const useAlertSummary = (enabled = true) =>
  useQuery({
    queryKey: ["alerts-summary"],
    queryFn: () => api<AlertSummary>("/alerts/summary"),
    enabled,
    staleTime: 30_000,
  });

export const useMarkAlertRead = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api(`/alerts/${id}/read`, { method: "POST" }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["alerts"] });
      qc.invalidateQueries({ queryKey: ["alerts-summary"] });
    },
  });
};

export const useMarkAllAlertsRead = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api<{ updated: number }>("/alerts/read-all", { method: "POST" }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["alerts"] });
      qc.invalidateQueries({ queryKey: ["alerts-summary"] });
    },
  });
};

export const useAlertRules = () =>
  useQuery({
    queryKey: ["alert-rules"],
    queryFn: () => api<AlertRule[]>("/alerts/rules"),
  });

export const useCreateAlertRule = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: {
      commodity_slug: string;
      region_city: string;
      condition: string;
      threshold?: number;
    }) => api("/alerts/rules", { method: "POST", body: JSON.stringify(body) }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["alert-rules"] }),
  });
};

export const useDeleteAlertRule = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => api(`/alerts/rules/${id}`, { method: "DELETE" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["alert-rules"] }),
  });
};
