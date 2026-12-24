"use client";

import { useEffect, useState } from "react";
import { useAdminAuth } from "@/components/AdminAuthProvider";
import { adminApi, AdminApiError } from "@/lib/adminApi";
import styles from "@/components/AdminShell.module.css";

function DistCard({ title, map }: { title: string; map: Record<string, number> }) {
  const entries = Object.entries(map);
  const max = Math.max(1, ...entries.map(([, v]) => v));
  return (
    <div className={styles.card}>
      <h2 style={{ fontFamily: "var(--font-display)", fontSize: "1.1rem", marginBottom: "0.85rem" }}>{title}</h2>
      {entries.length === 0 ? (
        <p className={styles.pageSub}>No measured data yet.</p>
      ) : (
        <div style={{ display: "flex", flexDirection: "column", gap: "0.6rem" }}>
          {entries.map(([k, v]) => (
            <div key={k}>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.82rem", marginBottom: "0.2rem" }}>
                <span>{k}</span>
                <strong>{v}</strong>
              </div>
              <div style={{ height: 8, background: "#efe8dc", borderRadius: 999, overflow: "hidden" }}>
                <div style={{ width: `${Math.round((v / max) * 100)}%`, height: "100%", background: "var(--color-terracotta)" }} />
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default function AnalyticsPage() {
  const { token } = useAdminAuth();
  const [data, setData] = useState<Record<string, Record<string, number>> | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) return;
    adminApi
      .analytics(token)
      .then((res) => setData(res as unknown as Record<string, Record<string, number>>))
      .catch((err) => setError(err instanceof AdminApiError ? err.message : "Failed to load analytics."));
  }, [token]);

  return (
    <div>
      <div className={styles.pageHead}>
        <div>
          <h1 className={styles.pageTitle}>Analytics</h1>
          <p className={styles.pageSub}>Measured SQL aggregations only — no simulated or fabricated charts.</p>
        </div>
      </div>
      {!token ? <div className={styles.notice}>Sign in to view analytics.</div> : null}
      {error ? <div className={styles.error}>{error}</div> : null}
      {data ? (
        <div className={styles.kpiGrid} style={{ gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))" }}>
          <DistCard title="Conversations by Channel" map={data.conversations_by_channel ?? {}} />
          <DistCard title="Conversations by Language" map={data.conversations_by_language ?? {}} />
          <DistCard title="Trips by Status" map={data.trips_by_status ?? {}} />
          <DistCard title="Bookings by Status" map={data.bookings_by_status ?? {}} />
        </div>
      ) : null}
    </div>
  );
}
