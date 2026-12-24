"use client";

import { useEffect, useState } from "react";
import { useAdminAuth } from "@/components/AdminAuthProvider";
import { adminApi, AdminApiError } from "@/lib/adminApi";
import styles from "@/components/AdminShell.module.css";

export default function CustomersPage() {
  const { token } = useAdminAuth();
  const [query, setQuery] = useState("");
  const [items, setItems] = useState<Array<Record<string, unknown>>>([]);
  const [total, setTotal] = useState(0);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) return;
    adminApi
      .customers(token, query)
      .then((res) => {
        setItems(res.items);
        setTotal(res.total);
      })
      .catch((err) => setError(err instanceof AdminApiError ? err.message : "Failed to load customers."));
  }, [token, query]);

  return (
    <div>
      <div className={styles.pageHead}>
        <div>
          <h1 className={styles.pageTitle}>Customers</h1>
          <p className={styles.pageSub}>{total} registered traveler record(s).</p>
        </div>
        <input className={styles.input} placeholder="Search name or email..." value={query} onChange={(e) => setQuery(e.target.value)} />
      </div>
      {!token ? <div className={styles.notice}>Sign in as an authorized admin to view customers.</div> : null}
      {error ? <div className={styles.error}>{error}</div> : null}
      <div className={styles.tableWrap}>
        <table className={styles.table}>
          <thead>
            <tr><th>Name</th><th>Email</th><th>Language</th><th>Currency</th><th>Trips</th><th>Chats</th><th>Joined</th></tr>
          </thead>
          <tbody>
            {items.length === 0 ? (
              <tr><td colSpan={7}>No customers found.</td></tr>
            ) : (
              items.map((c) => (
                <tr key={String(c.id)}>
                  <td><strong>{String(c.full_name)}</strong></td>
                  <td>{String(c.email ?? "—")}</td>
                  <td><span className={styles.badge}>{String(c.primary_language).toUpperCase()}</span></td>
                  <td>{String(c.preferred_currency)}</td>
                  <td>{String(c.trip_count)}</td>
                  <td>{String(c.conversation_count)}</td>
                  <td>{new Date(String(c.created_at)).toLocaleDateString()}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
