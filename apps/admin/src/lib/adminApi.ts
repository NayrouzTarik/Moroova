const API_BASE = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1").replace(/\/$/, "");

export class AdminApiError extends Error {
  status: number;
  code: string;
  constructor(message: string, status: number, code: string) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

export interface AdminUser {
  id: string;
  email: string;
  full_name: string;
  roles: string[];
  permissions: string[];
}

export interface TokenBundle {
  access_token: string;
  refresh_token: string;
  user: AdminUser;
}

async function req<T>(path: string, token?: string | null, init: RequestInit = {}): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...((init.headers as Record<string, string> | undefined) ?? {}),
  };
  if (token) headers.Authorization = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}${path}`, { ...init, headers, cache: "no-store" });
  if (res.status === 204) return undefined as T;
  let body: Record<string, unknown> | null = null;
  try {
    body = (await res.json()) as Record<string, unknown>;
  } catch {
    body = null;
  }
  if (!res.ok) {
    const err = body?.error as { message?: string; code?: string } | undefined;
    throw new AdminApiError(err?.message ?? `HTTP ${res.status}`, res.status, err?.code ?? "error");
  }
  return body as T;
}

export const adminApi = {
  login: (email: string, password: string) =>
    req<TokenBundle>("/auth/login", null, { method: "POST", body: JSON.stringify({ email, password }) }),
  me: (token: string) => req<AdminUser>("/auth/me", token),
  overview: (token: string) => req<{ kpis: Record<string, number>; recent_activity: Array<Record<string, unknown>> }>("/admin/overview", token),
  customers: (token: string, q = "") =>
    req<{ total: number; items: Array<Record<string, unknown>> }>(`/admin/customers?q=${encodeURIComponent(q)}`, token),
  conversations: (token: string) =>
    req<{ total: number; items: Array<Record<string, unknown>> }>("/admin/conversations", token),
  providers: (token: string) => req<Array<Record<string, unknown>>>("/admin/providers", token),
  providerHistory: (token: string) => req<Array<Record<string, unknown>>>("/admin/providers/configurations/history", token),
  testProvider: (token: string, id: string) => req<Record<string, unknown>>(`/admin/providers/${id}/test`, token, { method: "POST" }),
  trips: (token: string) => req<{ total: number; items: Array<Record<string, unknown>> }>("/admin/trips", token),
  suppliers: (token: string) => req<Array<Record<string, unknown>>>("/admin/suppliers", token),
  createSupplier: (token: string, payload: Record<string, unknown>) =>
    req<Record<string, unknown>>("/admin/suppliers", token, { method: "POST", body: JSON.stringify(payload) }),
  bookings: (token: string) => req<{ total: number; items: Array<Record<string, unknown>> }>("/admin/bookings", token),
  analytics: (token: string) => req<Record<string, unknown>>("/admin/analytics", token),
  health: () => req<Record<string, unknown>>("/health/ready"),
  auditLogs: (token: string) => req<{ total: number; items: Array<Record<string, unknown>> }>("/admin/audit-logs", token),
  users: (token: string) => req<Array<Record<string, unknown>>>("/admin/users", token),
};
