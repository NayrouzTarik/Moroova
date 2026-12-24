"use client";

import { useEffect, useState } from "react";
import { useAdminAuth } from "@/components/AdminAuthProvider";
import { adminApi, AdminApiError } from "@/lib/adminApi";
import styles from "@/components/AdminShell.module.css";

export default function ConversationsPage() {
  const { token } = useAdminAuth();
  const [items, setItems] = useState<Array<Record<string, unknown>>>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) return;
    adminApi
      .conversations(token)
      .then((res) => setItems(res.items))
      .catch((err) => setError(err instanceof AdminApiError ? err.message : "Failed to load conversations."));
  }, [token]);

  return (
    <div>
      <div className={styles.pageHead}>
        <div>
          <h1 className={styles.pageTitle}>Conversations</h1>
          <p className={styles.pageSub}>Cross-channel chat monitoring &amp; human handoff queue. Live voice monitoring arrives in Phase 6.</p>
        </div>
      </div>
      {!token ? <div className={styles.notice}>Sign in as an authorized admin to review conversations.</div> : null}
      {error ? <div className={styles.error}>{error}</div> : null}
      <div className={styles.tableWrap}>
        <table className={styles.table}>
          <thead>
            <tr><th>Customer</th><th>Channel</th><th>Language</th><th>Messages</th><th>Handoff</th><th>Status</th><th>Updated</th></tr>
          </thead>
          <tbody>
            {items.length === 0 ? (
              <tr><td colSpan={7}>No conversations recorded yet.</td></tr>
            ) : (
              items.map((c) => (
                <tr key={String(c.id)}>
                  <td><strong>{String(c.customer_name)}</strong></td>
                  <td>{String(c.channel)}</td>
                  <td><span className={styles.badge}>{String(c.language).toUpperCase()}</span></td>
                  <td>{String(c.message_count)}</td>
                  <td>
                    <span className={`${styles.badge} ${c.human_handoff_active ? styles.badgeWarn : styles.badgeOk}`}>
                      {c.human_handoff_active ? "Required" : "AI Active"}
                    </span>
                  </td>
                  <td>{String(c.status)}</td>
                  <td>{new Date(String(c.updated_at)).toLocaleString()}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
