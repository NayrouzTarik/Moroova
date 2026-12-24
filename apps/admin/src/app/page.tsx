"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useAdminAuth } from "@/components/AdminAuthProvider";
import { adminApi, AdminApiError } from "@/lib/adminApi";
import styles from "@/components/AdminShell.module.css";

export default function OverviewPage() {
  const { token, ready } = useAdminAuth();
  const [data, setData] = useState<{ kpis: Record<string, number>; recent_activity: Array<Record<string, unknown>> } | null>(null);
  const [health, setHealth] = useState<Record<string, unknown> | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    adminApi.health().then(setHealth).catch(() => setHealth({ status: "error" }));
    if (!token) return;
    adminApi
      .overview(token)
      .then(setData)
      .catch((err) => setError(err instanceof AdminApiError ? err.message : "Failed to load overview."));
  }, [token]);

  if (!ready) return <p className={styles.pageSub}>Loading...</p>;

  return (
    <div>
      <div className={styles.pageHead}>
        <div>
          <h1 className={styles.pageTitle}>Operations Overview</h1>
          <p className={styles.pageSub}>Live metrics queried directly from PostgreSQL, Redis, and storage.</p>
        </div>
        <span className={`${styles.badge} ${health?.status === "ok" ? styles.badgeOk : styles.badgeWarn}`}>
          System: {String(health?.status ?? "checking")}
        </span>
      </div>

      {!token ? (
        <div className={styles.notice}>
          Sign in with an authorized RBAC account to load operational KPIs and audit activity.{" "}
          <Link href="/login" style={{ textDecoration: "underline", fontWeight: 700 }}>Sign in →</Link>
        </div>
      ) : null}
      {error ? <div className={styles.error}>{error}</div> : null}

      {data ? (
        <>
          <div className={styles.kpiGrid}>
            {[
              ["Total Customers", data.kpis.total_customers],
              ["New (7d)", data.kpis.new_customers_7d],
              ["Active Conversations", data.kpis.active_conversations],
              ["Pending Handoffs", data.kpis.pending_handoffs],
              ["Trips Created", data.kpis.total_trips],
              ["Itineraries", data.kpis.total_itineraries],
              ["Bookings", data.kpis.total_bookings],
              ["Confirmed Bookings", data.kpis.confirmed_bookings],
              ["Suppliers", data.kpis.total_suppliers],
              ["Enabled AI Providers", `${data.kpis.enabled_providers} / ${data.kpis.total_providers}`],
            ].map(([label, val]) => (
              <div key={String(label)} className={styles.card}>
                <div className={styles.kpiLabel}>{label}</div>
                <div className={styles.kpiValue}>{val}</div>
              </div>
            ))}
          </div>

          <h2 style={{ fontFamily: "var(--font-display)", fontSize: "1.25rem", marginBottom: "0.75rem" }}>
            Recent Operational Activity
          </h2>
          <div className={styles.tableWrap}>
            <table className={styles.table}>
              <thead>
                <tr><th>Action</th><th>Resource</th><th>Trace ID</th><th>Timestamp</th></tr>
              </thead>
              <tbody>
                {data.recent_activity.length === 0 ? (
                  <tr><td colSpan={4}>No recorded audit events yet.</td></tr>
                ) : (
                  data.recent_activity.map((ev) => (
                    <tr key={String(ev.id)}>
                      <td><span className={styles.badge}>{String(ev.action)}</span></td>
                      <td>{String(ev.resource_type)} {ev.resource_id ? `· ${String(ev.resource_id).slice(0, 8)}` : ""}</td>
                      <td><code>{String(ev.trace_id ?? "—")}</code></td>
                      <td>{new Date(String(ev.created_at)).toLocaleString()}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </>
      ) : null}
    </div>
  );
}
