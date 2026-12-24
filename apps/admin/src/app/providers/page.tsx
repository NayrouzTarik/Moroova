"use client";

import { useEffect, useState } from "react";
import { useAdminAuth } from "@/components/AdminAuthProvider";
import { adminApi, AdminApiError } from "@/lib/adminApi";
import styles from "@/components/AdminShell.module.css";

export default function ProvidersPage() {
  const { token } = useAdminAuth();
  const [providers, setProviders] = useState<Array<Record<string, unknown>>>([]);
  const [history, setHistory] = useState<Array<Record<string, unknown>>>([]);
  const [msg, setMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) return;
    Promise.all([adminApi.providers(token), adminApi.providerHistory(token)])
      .then(([p, h]) => {
        setProviders(p);
        setHistory(h);
      })
      .catch((err) => setError(err instanceof AdminApiError ? err.message : "Failed to load providers."));
  }, [token]);

  async function handleTest(id: string) {
    if (!token) return;
    setMsg(null);
    try {
      const res = await adminApi.testProvider(token, id);
      setMsg(`Health check for ${String(res.slug)}: ${String(res.status)} (${String(res.detail)})`);
    } catch (err) {
      setError(err instanceof AdminApiError ? err.message : "Test failed.");
    }
  }

  return (
    <div>
      <div className={styles.pageHead}>
        <div>
          <h1 className={styles.pageTitle}>AI &amp; Providers</h1>
          <p className={styles.pageSub}>Dynamic STT, TTS, and LLM registry — credentials are always masked and stored as references.</p>
        </div>
      </div>
      {!token ? <div className={styles.notice}>Sign in to manage AI providers.</div> : null}
      {msg ? <div className={styles.notice}>{msg}</div> : null}
      {error ? <div className={styles.error}>{error}</div> : null}

      <div className={styles.tableWrap} style={{ marginBottom: "1.5rem" }}>
        <table className={styles.table}>
          <thead>
            <tr><th>Category</th><th>Provider</th><th>Priority</th><th>Role</th><th>Credentials</th><th>Health</th><th>Action</th></tr>
          </thead>
          <tbody>
            {providers.length === 0 ? (
              <tr><td colSpan={7}>No providers registered yet via /api/v1/admin/providers.</td></tr>
            ) : (
              providers.map((p) => {
                const creds = (p.credentials as { configured?: boolean; masked_hint?: string } | undefined) ?? {};
                return (
                  <tr key={String(p.id)}>
                    <td><span className={styles.badge}>{String(p.category).toUpperCase()}</span></td>
                    <td><strong>{String(p.display_name)}</strong> ({String(p.slug)})</td>
                    <td>{String(p.priority)}</td>
                    <td>{p.is_primary ? "Primary" : p.is_fallback ? "Fallback" : "Standard"}</td>
                    <td>{creds.configured ? creds.masked_hint : "Unset"}</td>
                    <td><span className={`${styles.badge} ${p.health_status === "healthy" ? styles.badgeOk : ""}`}>{String(p.health_status)}</span></td>
                    <td><button type="button" className={styles.btnPrimary} onClick={() => void handleTest(String(p.id))}>Test</button></td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      <h2 style={{ fontFamily: "var(--font-display)", fontSize: "1.2rem", marginBottom: "0.65rem" }}>Configuration Version History</h2>
      <div className={styles.tableWrap}>
        <table className={styles.table}>
          <thead><tr><th>Version</th><th>Active</th><th>Notes</th><th>Created</th></tr></thead>
          <tbody>
            {history.length === 0 ? (
              <tr><td colSpan={4}>No configuration snapshots created yet.</td></tr>
            ) : (
              history.map((h) => (
                <tr key={String(h.id)}>
                  <td>v{String(h.version_number)}</td>
                  <td>{h.is_active ? <span className={`${styles.badge} ${styles.badgeOk}`}>Active</span> : "Inactive"}</td>
                  <td>{String(h.notes ?? "—")}</td>
                  <td>{new Date(String(h.created_at)).toLocaleString()}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
