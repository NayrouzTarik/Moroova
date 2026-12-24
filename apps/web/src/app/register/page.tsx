"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuth } from "@/components/AuthProvider";
import { apiClient, ApiError } from "@/lib/api";
import styles from "../auth.module.css";

export default function RegisterPage() {
  const router = useRouter();
  const { applySession } = useAuth();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [language, setLanguage] = useState("en");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const tokens = await apiClient.register({
        full_name: fullName,
        email,
        password,
        preferred_language: language,
      });
      applySession(tokens);
      router.push("/concierge");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unable to create account.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className={styles.split}>
      <section className={styles.visual}>
        <img src="/images/chefchaouen.jpg" alt="Chefchaouen blue alleyway" className={styles.visualImg} />
        <div className={styles.visualScrim} aria-hidden="true" />
        <div className={styles.visualContent}>
          <span className={styles.visualTag}>Personal Concierge</span>
          <h2 className={styles.visualTitle}>Plan Morocco in the language that feels like home.</h2>
          <p className={styles.visualDesc}>
            English, French, Arabic, or Moroccan Darija — with structured itineraries and verified booking rules.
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
            <h1 className={styles.title}>Create account</h1>
            <p className={styles.subtitle}>Start planning unforgettable journeys across Morocco.</p>
          </div>
          {error ? <div className={styles.error} role="alert">{error}</div> : null}
          <form onSubmit={handleSubmit} className={styles.form}>
            <label className={styles.field}>
              Full name
              <input
                className={styles.input}
                type="text"
                required
                minLength={2}
                placeholder="Your name"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
              />
            </label>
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
              Password (min. 8 characters)
              <input
                className={styles.input}
                type="password"
                required
                minLength={8}
                placeholder="Create a strong password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </label>
            <label className={styles.field}>
              Preferred language
              <select
                className={styles.input}
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
              >
                <option value="en">English</option>
                <option value="fr">Français</option>
                <option value="ar">العربية</option>
                <option value="ary">Moroccan Darija</option>
              </select>
            </label>
            <button type="submit" className={styles.submit} disabled={loading}>
              {loading ? "Creating account..." : "Create account"}
            </button>
          </form>
          <p className={styles.foot}>
            Already have an account? <Link href="/login">Sign in</Link>
          </p>
        </div>
      </section>
    </div>
  );
}
