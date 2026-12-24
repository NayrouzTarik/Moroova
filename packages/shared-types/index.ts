export type SupportedLanguage = "en" | "fr" | "ar" | "ary" | "es" | "de";

export type ChannelType =
  | "website_chat"
  | "website_voice"
  | "whatsapp_message"
  | "whatsapp_voice";

export type BookingStatus =
  | "searched"
  | "availability_verified"
  | "customer_approved"
  | "booking_pending"
  | "confirmed"
  | "failed"
  | "expired"
  | "cancel_pending"
  | "cancelled"
  | "refund_pending"
  | "refunded";

export type ProviderCategory = "stt" | "tts" | "llm";

export interface ApiErrorDetail {
  code: string;
  message: string;
  trace_id?: string | null;
  details?: Record<string, unknown> | null;
}

export interface ApiErrorResponse {
  error: ApiErrorDetail;
}

export interface UserSummary {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  preferred_language: SupportedLanguage;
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

export interface HealthStatus {
  status: "ok" | "degraded" | "error";
  service: string;
  environment: string;
  version: string;
  checks?: Record<string, { status: string; detail?: string }>;
}
