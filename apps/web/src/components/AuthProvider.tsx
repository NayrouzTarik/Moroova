"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { apiClient, TokenResponse, UserSummary } from "@/lib/api";

interface AuthContextValue {
  user: UserSummary | null;
  accessToken: string | null;
  isReady: boolean;
  applySession: (tokens: TokenResponse) => void;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);
const SESSION_KEY = "moroova_session_v1";

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<UserSummary | null>(null);
  const [accessToken, setAccessToken] = useState<string | null>(null);
  const [refreshToken, setRefreshToken] = useState<string | null>(null);
  const [isReady, setIsReady] = useState(false);

  const applySession = useCallback((tokens: TokenResponse) => {
    setUser(tokens.user);
    setAccessToken(tokens.access_token);
    setRefreshToken(tokens.refresh_token);
    try {
      sessionStorage.setItem(SESSION_KEY, JSON.stringify(tokens));
    } catch {
      // sessionStorage may be unavailable in restricted contexts
    }
  }, []);

  const logout = useCallback(async () => {
    if (refreshToken) {
      try {
        await apiClient.logout(refreshToken);
      } catch {
        // Ignore network errors on logout; clear client state anyway
      }
    }
    setUser(null);
    setAccessToken(null);
    setRefreshToken(null);
    try {
      sessionStorage.removeItem(SESSION_KEY);
    } catch {
      // Ignore
    }
  }, [refreshToken]);

  useEffect(() => {
    let active = true;
    async function restore() {
      try {
        const raw = sessionStorage.getItem(SESSION_KEY);
        if (!raw) return;
        const parsed = JSON.parse(raw) as TokenResponse;
        const profile = await apiClient.me(parsed.access_token);
        if (active) {
          setUser(profile);
          setAccessToken(parsed.access_token);
          setRefreshToken(parsed.refresh_token);
        }
      } catch {
        try {
          const raw = sessionStorage.getItem(SESSION_KEY);
          if (raw) {
            const parsed = JSON.parse(raw) as TokenResponse;
            const refreshed = await apiClient.refresh(parsed.refresh_token);
            if (active) applySession(refreshed);
          }
        } catch {
          try {
            sessionStorage.removeItem(SESSION_KEY);
          } catch {
            // Ignore
          }
        }
      } finally {
        if (active) setIsReady(true);
      }
    }
    void restore();
    return () => {
      active = false;
    };
  }, [applySession]);

  return (
    <AuthContext.Provider value={{ user, accessToken, isReady, applySession, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
