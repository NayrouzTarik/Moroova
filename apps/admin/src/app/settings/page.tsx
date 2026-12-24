"use client";

import { useEffect, useState } from "react";
import { useAdminAuth } from "@/components/AdminAuthProvider";
import { adminApi, AdminApiError } from "@/lib/adminApi";
import styles from "@/components/AdminShell.module.css";

export default function SettingsPage() {
  const { token } = useAdminAuth();
  const [users, setUsers] = useState<Array<Record<string, unknown>>>([]);
  const [logs, setLogs] = useState<Array<Record<string, unknown>>>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) return;
    Promise.all([adminApi.users(token), adminApi.auditLogs(token)])
      .then(([u, l]) => {
        setUsers(u);
        setLogs(l.items);
      })
      .catch((err) => setError(err instanceof AdminApiError ? err.message : "Failed to load settings."));
  }, [token]);

  return (
    <div>
      <div className={styles.pageHead}>
        <div>
          <h1 className={styles.pageTitle}>Settings, Users &amp; Audit Logs</h1>
          <p className={styles.pageSub}>Backend-enforced RBAC accounts and immutable operational audit trail.</p>
        </div>
      </div>
      {!token ? <div className={styles.notice}>Sign in as an owner/admin to view users and audit logs.</div> : null}
      {error ? <div className={styles.error}>{error}</div> : null}

      <h2 style={{ fontFamily: "var(--font-display)", fontSize: "1.2rem", marginBottom: "0.65rem" }}>Users &amp; Roles</h2>
      <div className={styles.tableWrap} style={{ marginBottom: "1.5rem" }}>
        <table className={styles.table}>
          <thead><tr><th>Name</th><th>Email</th><th>Roles</th><th>Language</th><th>Active</th></tr></thead>
          <tbody>
            {users.length === 0 ? (
              <tr><td colSpan={5}>No users loaded.</td></tr>
            ) : (
              users.map((u) => (
                <tr key={String(u.id)}>
                  <td><strong>{String(u.full_name)}</strong></td>
                  <td>{String(u.email)}</td>
                  <td>{((u.roles as string[]) ?? []).join(", ") || "customer"}</td>
                  <td>{String(u.preferred_language).toUpperCase()}</td>
                  <td>{u.is_active ? "Yes" : "No"}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      <h2 style={{ fontFamily: "var(--font-display)", fontSize: "1.2rem", marginBottom: "0.65rem" }}>Audit Log</h2>
      <div className={styles.tableWrap}>
        <table className={styles.table}>
          <thead><tr><th>Action</th><th>Resource</th><th>Trace ID</th><th>Time</th></tr></thead>
          <tbody>
            {logs.length === 0 ? (
              <tr><td colSpan={4}>No audit entries recorded yet.</td></tr>
            ) : (
              logs.map((l) => (
                <tr key={String(l.id)}>
                  <td><span className={styles.badge}>{String(l.action)}</span></td>
                  <td>{String(l.resource_type)}</td>
                  <td><code>{String(l.trace_id ?? "—")}</code></td>
                  <td>{new Date(String(l.created_at)).toLocaleString()}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
