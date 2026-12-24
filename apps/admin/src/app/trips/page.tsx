"use client";

import { useEffect, useState } from "react";
import { useAdminAuth } from "@/components/AdminAuthProvider";
import { adminApi, AdminApiError } from "@/lib/adminApi";
import styles from "@/components/AdminShell.module.css";

export default function TripsAdminPage() {
  const { token } = useAdminAuth();
  const [items, setItems] = useState<Array<Record<string, unknown>>>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) return;
    adminApi
      .trips(token)
      .then((r) => setItems(r.items))
      .catch((err) => setError(err instanceof AdminApiError ? err.message : "Failed to load trips."));
  }, [token]);

  return (
    <div>
      <div className={styles.pageHead}>
        <div>
          <h1 className={styles.pageTitle}>Trips &amp; Itineraries</h1>
          <p className={styles.pageSub}>Customer-created trips and generated itinerary versions.</p>
        </div>
      </div>
      {!token ? <div className={styles.notice}>Sign in to view trips.</div> : null}
      {error ? <div className={styles.error}>{error}</div> : null}
      <div className={styles.tableWrap}>
        <table className={styles.table}>
          <thead><tr><th>Title</th><th>Customer</th><th>Destination</th><th>Guests</th><th>Budget</th><th>Itineraries</th><th>Status</th></tr></thead>
          <tbody>
            {items.length === 0 ? (
              <tr><td colSpan={7}>No trips created yet.</td></tr>
            ) : (
              items.map((t) => (
                <tr key={String(t.id)}>
                  <td><strong>{String(t.title)}</strong></td>
                  <td>{String(t.customer_name)}</td>
                  <td>{String(t.destination_city ?? "—")}</td>
                  <td>{String(t.party_size)}</td>
                  <td>{t.budget_amount != null ? `${t.budget_amount} ${t.currency}` : "—"}</td>
                  <td>{String(t.itinerary_count)}</td>
                  <td><span className={styles.badge}>{String(t.status)}</span></td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
