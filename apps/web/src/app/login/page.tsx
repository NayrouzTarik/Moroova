"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuth } from "@/components/AuthProvider";
import { apiClient, ApiError } from "@/lib/api";
import styles from "../auth.module.css";

export default function LoginPage() {
  const router = useRouter();
  const { applySession } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const tokens = await apiClient.login({ email, password });
      applySession(tokens);
      router.push("/concierge");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unable to sign in.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className={styles.split}>
      <section className={styles.visual}>
        <img src="/images/marrakech.jpg" alt="Sunlit Marrakech riad courtyard" className={styles.visualImg} />
        <div className={styles.visualScrim} aria-hidden="true" />
        <div className={styles.visualContent}>
          <span className={styles.visualTag}>Welcome back</span>
          <h2 className={styles.visualTitle}>Pick up your Morocco journey right where you left off.</h2>
          <p className={styles.visualDesc}>
            Your saved trips, preferences, and multilingual concierge conversations stay synced in one place.
          </p>
        </div>
      </section>

      <section className={styles.formPane}>
        <div className={styles.card}>
          <div className={styles.logoRow}>
            <img src="/brand/moroova-logo.png" alt="MOROOVA" className={styles.logoImg} />
            <span className={styles.logoText}>MOROOVA</span>
          </div>
          <div>
            <h1 className={styles.title}>Sign in</h1>
            <p className={styles.subtitle}>Access your personal AI travel workspace.</p>
          </div>
          {error ? <div className={styles.error} role="alert">{error}</div> : null}
          <form onSubmit={handleSubmit} className={styles.form}>
            <label className={styles.field}>
              Email
              <input
                className={styles.input}
                type="email"
                required
                placeholder="you@example.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </label>
            <label className={styles.field}>
              Password
              <input
                className={styles.input}
                type="password"
                required
                placeholder="••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </label>
            <button type="submit" className={styles.submit} disabled={loading}>
              {loading ? "Signing in..." : "Sign in"}
            </button>
          </form>
          <p className={styles.foot}>
            New to MOROOVA? <Link href="/register">Create an account</Link>
          </p>
        </div>
      </section>
    </div>
  );
}
