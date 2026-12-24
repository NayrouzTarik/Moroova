"use client";

import { FormEvent, useEffect, useState } from "react";
import { useAdminAuth } from "@/components/AdminAuthProvider";
import { adminApi, AdminApiError } from "@/lib/adminApi";
import styles from "@/components/AdminShell.module.css";

export default function SuppliersPage() {
  const { token } = useAdminAuth();
  const [items, setItems] = useState<Array<Record<string, unknown>>>([]);
  const [name, setName] = useState("");
  const [city, setCity] = useState("Marrakech");
  const [email, setEmail] = useState("");
  const [mode, setMode] = useState("request_to_book");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) return;
    adminApi
      .suppliers(token)
      .then(setItems)
      .catch((err) => setError(err instanceof AdminApiError ? err.message : "Failed to load suppliers."));
  }, [token]);

  async function handleAdd(e: FormEvent) {
    e.preventDefault();
    if (!token || !name.trim()) return;
    setError(null);
    try {
      const created = await adminApi.createSupplier(token, {
        business_name: name.trim(),
        city: city.trim(),
        contact_email: email.trim() || null,
        service_mode: mode,
      });
      setItems((prev) => [created, ...prev]);
      setName("");
      setEmail("");
    } catch (err) {
      setError(err instanceof AdminApiError ? err.message : "Could not add supplier.");
    }
  }

  return (
    <div>
      <div className={styles.pageHead}>
        <div>
          <h1 className={styles.pageTitle}>Suppliers</h1>
          <p className={styles.pageSub}>Internal supplier directory (not a self-service supplier portal).</p>
        </div>
      </div>
      {!token ? <div className={styles.notice}>Sign in to manage suppliers.</div> : null}
      {error ? <div className={styles.error}>{error}</div> : null}

      <form onSubmit={handleAdd} className={styles.card} style={{ display: "flex", flexWrap: "wrap", gap: "0.65rem", marginBottom: "1.25rem" }}>
        <input className={styles.input} placeholder="Business name" required value={name} onChange={(e) => setName(e.target.value)} />
        <input className={styles.input} placeholder="City" required value={city} onChange={(e) => setCity(e.target.value)} />
        <input className={styles.input} placeholder="Email (optional)" value={email} onChange={(e) => setEmail(e.target.value)} />
        <select className={styles.input} value={mode} onChange={(e) => setMode(e.target.value)}>
          <option value="discovery_only">Discovery only</option>
          <option value="request_to_book">Request to book</option>
          <option value="instant_confirmation">Instant confirmation</option>
        </select>
        <button type="submit" className={styles.btnPrimary}>Add Supplier</button>
      </form>

      <div className={styles.tableWrap}>
        <table className={styles.table}>
          <thead><tr><th>Business</th><th>City</th><th>Mode</th><th>Verification</th><th>Email</th></tr></thead>
          <tbody>
            {items.length === 0 ? (
              <tr><td colSpan={5}>No suppliers registered yet.</td></tr>
            ) : (
              items.map((s) => (
                <tr key={String(s.id)}>
                  <td><strong>{String(s.business_name)}</strong></td>
                  <td>{String(s.city)}</td>
                  <td>{String(s.service_mode)}</td>
                  <td><span className={styles.badge}>{String(s.verification_status)}</span></td>
                  <td>{String(s.contact_email ?? "—")}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
