import { useAuthStore } from "@/stores/auth";

const BASE =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

export interface InsufficientDataDetail {
  error: string;
  message: string;
  checklist: Array<{
    item: string;
    completed: boolean;
    hint: string;
  }>;
}

export type ApiErrorDetail = string | InsufficientDataDetail | Record<string, never>;

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
    public detail?: ApiErrorDetail,
  ) {
    super(message);
  }
}

async function refreshSession(): Promise<boolean> {
  const { refreshToken, setSession, clear } = useAuthStore.getState();
  if (!refreshToken) return false;
  try {
    const res = await fetch(`${BASE}/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refreshToken }),
    });
    if (!res.ok) {
      clear();
      return false;
    }
    setSession(await res.json());
    return true;
  } catch {
    return false;
  }
}

/** Typed fetch wrapper: attaches JWT, retries once after a 401 via refresh. */
export async function api<T>(
  path: string,
  options: RequestInit = {},
  retry = true,
): Promise<T> {
  const token = useAuthStore.getState().accessToken;
  const res = await fetch(`${BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  });

  if (res.status === 401 && retry && (await refreshSession())) {
    return api<T>(path, options, false);
  }

  if (!res.ok) {
    let message = `Terjadi kesalahan (${res.status})`;
    let detail: ApiErrorDetail = {};
    try {
      const body = await res.json();
      detail = body.detail ?? {};
      if (typeof body.detail === "string") {
        message = body.detail;
      }
    } catch {
      /* keep default message */
    }
    throw new ApiError(res.status, message, detail);
  }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

/** Health endpoint lives at the API root, outside /api/v1. */
export async function apiHealth(): Promise<{
  status: string;
  db: string;
  last_successful_scrape_at: string | null;
  last_price_date: string | null;
}> {
  const root = BASE.replace(/\/api\/v1\/?$/, "");
  const res = await fetch(`${root}/health`);
  if (!res.ok) throw new ApiError(res.status, "API tidak dapat dihubungi");
  return res.json();
}
