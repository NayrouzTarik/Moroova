"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { adminApi, AdminUser, TokenBundle } from "@/lib/adminApi";

interface AuthCtx {
  user: AdminUser | null;
  token: string | null;
  ready: boolean;
  setSession: (b: TokenBundle) => void;
  logout: () => void;
}

const Ctx = createContext<AuthCtx | null>(null);
const KEY = "moroova_admin_session_v1";

export function AdminAuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AdminUser | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [ready, setReady] = useState(false);

  const setSession = useCallback((b: TokenBundle) => {
    setUser(b.user);
    setToken(b.access_token);
    try {
      sessionStorage.setItem(KEY, JSON.stringify(b));
    } catch {
      // Ignore
    }
  }, []);

  const logout = useCallback(() => {
    setUser(null);
    setToken(null);
    try {
      sessionStorage.removeItem(KEY);
    } catch {
      // Ignore
    }
  }, []);

  useEffect(() => {
    try {
      const raw = sessionStorage.getItem(KEY);
      if (raw) {
        const parsed = JSON.parse(raw) as TokenBundle;
        adminApi
          .me(parsed.access_token)
          .then((u) => {
            setUser(u);
            setToken(parsed.access_token);
          })
          .catch(() => sessionStorage.removeItem(KEY))
          .finally(() => setReady(true));
        return;
      }
    } catch {
      // Ignore
    }
    setReady(true);
  }, []);

  return <Ctx.Provider value={{ user, token, ready, setSession, logout }}>{children}</Ctx.Provider>;
}

export function useAdminAuth() {
  const v = useContext(Ctx);
  if (!v) throw new Error("useAdminAuth must be used inside AdminAuthProvider");
  return v;
}
