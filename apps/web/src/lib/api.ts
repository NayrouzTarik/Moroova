const API_BASE = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1").replace(/\/$/, "");

export class ApiError extends Error {
  code: string;
  status: number;
  traceId?: string | null;

  constructor(message: string, code: string, status: number, traceId?: string | null) {
    super(message);
    this.code = code;
    this.status = status;
    this.traceId = traceId;
  }
}

export interface UserSummary {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  preferred_language: string;
  roles: string[];
  permissions: string[];
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: "bearer";
  expires_in: number;
  user: UserSummary;
}

export interface ConversationItem {
  id: string;
  customer_id: string;
  primary_channel: string;
  language: string;
  status: string;
  human_handoff_active: boolean;
  created_at: string;
}

export interface ChatMessageItem {
  id: string;
  conversation_id: string;
  sender_type: string;
  channel: string;
  content: string;
  language?: string | null;
  created_at: string;
}

export interface SendMessageResult {
  customer_message: ChatMessageItem;
  assistant_message: ChatMessageItem;
  escalated_to_human: boolean;
  provider_slug?: string | null;
  model?: string | null;
  tool_actions: Array<{ tool: string; success: boolean; data: Record<string, unknown> }>;
}

export interface TripRecord {
  id: string;
  customer_id: string;
  title: string;
  destination_city?: string | null;
  start_date?: string | null;
  end_date?: string | null;
  party_size: number;
  budget_amount?: number | null;
  currency: string;
  status: string;
}

export interface ItineraryResponse {
  id: string;
  trip_id: string;
  title: string;
  version: number;
  days: Array<{
    day_number: number;
    city: string;
    theme: string;
    items: Array<{
      time_slot: string;
      title: string;
      category: string;
      city: string;
      notes: string;
      data_source: string;
    }>;
  }>;
  data_source_note: string;
}

function makeTraceId(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
    return crypto.randomUUID();
  }
  return `web-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

async function apiRequest<T>(
  path: string,
  options: RequestInit = {},
  accessToken?: string | null,
): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    "X-Trace-Id": makeTraceId(),
    ...((options.headers as Record<string, string> | undefined) ?? {}),
  };
  if (accessToken) {
    headers.Authorization = `Bearer ${accessToken}`;
  }

  let response: Response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers,
      cache: "no-store",
    });
  } catch {
    throw new ApiError(
      "Unable to reach the MOROOVA API. Please check that the backend is running.",
      "network_error",
      0,
    );
  }

  if (response.status === 204) {
    return undefined as T;
  }

  let body: Record<string, unknown> | null = null;
  try {
    body = (await response.json()) as Record<string, unknown>;
  } catch {
    body = null;
  }

  if (!response.ok) {
    const err = body?.error as { code?: string; message?: string; trace_id?: string } | undefined;
    throw new ApiError(
      err?.message ?? `Request failed (HTTP ${response.status}).`,
      err?.code ?? `http_${response.status}`,
      response.status,
      err?.trace_id,
    );
  }

  return body as T;
}

export const apiClient = {
  baseUrl: API_BASE,

  register(payload: { email: string; password: string; full_name: string; preferred_language?: string }) {
    return apiRequest<TokenResponse>("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  login(payload: { email: string; password: string }) {
    return apiRequest<TokenResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  refresh(refresh_token: string) {
    return apiRequest<TokenResponse>("/auth/refresh", {
      method: "POST",
      body: JSON.stringify({ refresh_token }),
    });
  },

  logout(refresh_token: string) {
    return apiRequest<void>("/auth/logout", {
      method: "POST",
      body: JSON.stringify({ refresh_token }),
    });
  },

  me(token: string) {
    return apiRequest<UserSummary>("/auth/me", { method: "GET" }, token);
  },

  listConversations(token: string) {
    return apiRequest<ConversationItem[]>("/conversations", { method: "GET" }, token);
  },

  createConversation(token: string, language = "en") {
    return apiRequest<ConversationItem>(
      "/conversations",
      { method: "POST", body: JSON.stringify({ channel: "website_chat", language }) },
      token,
    );
  },

  listMessages(token: string, conversationId: string) {
    return apiRequest<ChatMessageItem[]>(`/conversations/${conversationId}/messages`, { method: "GET" }, token);
  },

  sendMessage(token: string, conversationId: string, content: string, language?: string) {
    return apiRequest<SendMessageResult>(
      `/conversations/${conversationId}/messages`,
      { method: "POST", body: JSON.stringify({ content, channel: "website_chat", language }) },
      token,
    );
  },

  cancelConversation(token: string, conversationId: string) {
    return apiRequest<{ conversation_id: string; cancelled_active_turn: boolean }>(
      `/conversations/${conversationId}/cancel`,
      { method: "POST" },
      token,
    );
  },

  deleteConversation(token: string, conversationId: string) {
    return apiRequest<void>(`/conversations/${conversationId}`, { method: "DELETE" }, token);
  },

  listTrips(token: string) {
    return apiRequest<TripRecord[]>("/trips", { method: "GET" }, token);
  },

  getTrip(token: string, tripId: string) {
    return apiRequest<TripRecord>(`/trips/${tripId}`, { method: "GET" }, token);
  },

  createTrip(
    token: string,
    payload: {
      title: string;
      destination_city?: string;
      start_date?: string;
      end_date?: string;
      party_size?: number;
      budget_amount?: number;
      currency?: string;
    },
  ) {
    return apiRequest<TripRecord>("/trips", { method: "POST", body: JSON.stringify(payload) }, token);
  },

  updateTrip(token: string, tripId: string, payload: Partial<TripRecord>) {
    return apiRequest<TripRecord>(`/trips/${tripId}`, { method: "PATCH", body: JSON.stringify(payload) }, token);
  },

  generateItinerary(token: string, tripId: string, destinations: string[], duration_days: number) {
    return apiRequest<ItineraryResponse>(
      `/trips/${tripId}/itinerary`,
      { method: "POST", body: JSON.stringify({ destinations, duration_days }) },
      token,
    );
  },

  getMemory(token: string) {
    return apiRequest<Record<string, unknown>>("/customers/me/memory", { method: "GET" }, token);
  },
};
