"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { useAdminAuth } from "@/components/AdminAuthProvider";
import { adminApi, AdminApiError } from "@/lib/adminApi";
import styles from "@/components/AdminShell.module.css";

export default function AdminLoginPage() {
  const router = useRouter();
  const { setSession } = useAdminAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const tokens = await adminApi.login(email, password);
      setSession(tokens);
      router.push("/");
    } catch (err) {
      setError(err instanceof AdminApiError ? err.message : "Sign in failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ minHeight: "100vh", display: "grid", placeItems: "center", background: "#101e27", padding: "1.5rem" }}>
      <form
        onSubmit={onSubmit}
        className={styles.card}
        style={{ width: "100%", maxWidth: 400, padding: "2rem", display: "flex", flexDirection: "column", gap: "1rem" }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: "0.65rem" }}>
          <img src="/brand/moroova-logo.png" alt="MOROOVA" width={40} height={40} style={{ objectFit: "contain" }} />
          <span style={{ fontFamily: "var(--font-display)", fontSize: "1.15rem", fontWeight: 700, letterSpacing: "0.14em" }}>
            MOROOVA OPS
          </span>
        </div>
        <p className={styles.pageSub}>Sign in with an authorized administrator account.</p>
        {error ? <div className={styles.error}>{error}</div> : null}
        <input className={styles.input} type="email" required placeholder="Admin email" value={email} onChange={(e) => setEmail(e.target.value)} />
        <input className={styles.input} type="password" required placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} />
        <button type="submit" className={styles.btnPrimary} disabled={loading} style={{ padding: "0.75rem" }}>
          {loading ? "Signing in..." : "Sign in to Back Office"}
        </button>
      </form>
    </div>
  );
}
