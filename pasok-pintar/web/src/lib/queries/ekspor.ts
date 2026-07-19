import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@/lib/api";

export type AnswerValue = string | string[];

export interface QuestionnaireOption {
  id: string;
  label: string;
}

export interface QuestionnaireQuestion {
  id: string;
  type: "single" | "multi";
  text: string;
  options: QuestionnaireOption[];
}

export interface QuestionnaireSection {
  key: string;
  label: string;
  weight: number;
  questions: QuestionnaireQuestion[];
}

export interface QuestionnaireResponse {
  version: string;
  sections: QuestionnaireSection[];
}

export type DimensionStatus =
  | "prioritas_tinggi"
  | "prioritas_sedang"
  | "dalam_progres"
  | "siap";

export interface ExportDimension {
  key: string;
  label: string;
  weight: number;
  score: number;
  status: DimensionStatus;
}

export interface ExportGapLink {
  label: string;
  href: string;
  internal: boolean;
}

export interface ExportGap {
  key: string;
  label: string;
  score: number;
  status: DimensionStatus;
  priority: string;
  summary: string;
  links: ExportGapLink[];
}

export interface ExportScoreResponse {
  version: string;
  is_self_assessment: boolean;
  total: number;
  band: { label: string; color: string };
  created_at: string;
  answers: Record<string, AnswerValue>;
  dimensions: ExportDimension[];
  gaps: ExportGap[];
  strengths: { key: string; label: string; score: number }[];
  timeline: {
    months: number;
    items: { item: string; months: number }[];
    note: string;
  };
  markets: {
    category_label: string;
    items: { market: string; flag: string; reason: string; potential: string }[];
    note: string;
  };
  data_used: { item: string; status: "used" | "absent"; detail: string }[];
}

export interface ExportHistoryResponse {
  history: { total: number; band: string; created_at: string }[];
  count: number;
}

export const useExportScore = () =>
  useQuery<ExportScoreResponse>({
    queryKey: ["export-score"],
    queryFn: () => api<ExportScoreResponse>("/export/score"),
    retry: false,
  });

export const useQuestionnaire = (enabled: boolean) =>
  useQuery<QuestionnaireResponse>({
    queryKey: ["export-questionnaire"],
    queryFn: () => api<QuestionnaireResponse>("/export/questionnaire"),
    enabled,
    staleTime: Infinity,
  });

export const useExportHistory = () =>
  useQuery<ExportHistoryResponse>({
    queryKey: ["export-history"],
    queryFn: () => api<ExportHistoryResponse>("/export/history"),
    retry: false,
  });

export const useAssess = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (answers: Record<string, AnswerValue>) =>
      api<ExportScoreResponse>("/export/assess", {
        method: "POST",
        body: JSON.stringify({ answers }),
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["export-score"] });
      qc.invalidateQueries({ queryKey: ["export-history"] });
    },
  });
};
