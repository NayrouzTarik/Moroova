"use client";

import { useEffect, useState } from "react";
import { useAdminAuth } from "@/components/AdminAuthProvider";
import { adminApi, AdminApiError } from "@/lib/adminApi";
import styles from "@/components/AdminShell.module.css";

export default function BookingsAdminPage() {
  const { token } = useAdminAuth();
  const [items, setItems] = useState<Array<Record<string, unknown>>>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) return;
    adminApi
      .bookings(token)
      .then((r) => setItems(r.items))
      .catch((err) => setError(err instanceof AdminApiError ? err.message : "Failed to load bookings."));
  }, [token]);

  return (
    <div>
      <div className={styles.pageHead}>
        <div>
          <h1 className={styles.pageTitle}>Bookings</h1>
          <p className={styles.pageSub}>Explicit booking state machine records. Live supplier booking execution arrives in later phases.</p>
        </div>
      </div>
      {!token ? <div className={styles.notice}>Sign in to inspect bookings.</div> : null}
      {error ? <div className={styles.error}>{error}</div> : null}
      <div className={styles.tableWrap}>
        <table className={styles.table}>
          <thead><tr><th>Reference</th><th>Status</th><th>Amount</th><th>External Ref</th><th>Updated</th></tr></thead>
          <tbody>
            {items.length === 0 ? (
              <tr><td colSpan={5}>No booking records exist yet.</td></tr>
            ) : (
              items.map((b) => (
                <tr key={String(b.id)}>
                  <td><strong>{String(b.booking_reference)}</strong></td>
                  <td><span className={styles.badge}>{String(b.status)}</span></td>
                  <td>{String(b.total_amount)} {String(b.currency)}</td>
                  <td>{String(b.external_reference ?? "—")}</td>
                  <td>{new Date(String(b.updated_at)).toLocaleString()}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
