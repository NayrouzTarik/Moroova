"use client";

import { FormEvent, useEffect, useState } from "react";
import Link from "next/link";
import { useAuth } from "@/components/AuthProvider";
import { apiClient, ApiError } from "@/lib/api";
import styles from "./account.module.css";

const INTEREST_OPTIONS = ["Riads", "Sahara", "Food & Markets", "Hammam & Spa", "Atlas Hikes", "Coast", "Artisans", "Photography"];

export default function AccountPage() {
  const { user, accessToken, isReady, logout } = useAuth();
  const [language, setLanguage] = useState("en");
  const [currency, setCurrency] = useState("EUR");
  const [budgetTier, setBudgetTier] = useState("balanced");
  const [interests, setInterests] = useState<string[]>([]);
  const [status, setStatus] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!accessToken) return;
    apiClient
      .getMemory(accessToken)
      .then((mem) => {
        if (typeof mem.primary_language === "string") setLanguage(mem.primary_language);
        if (typeof mem.preferred_currency === "string") setCurrency(mem.preferred_currency);
        const prefs = mem.preferences as { budget_tier?: string; interests?: string[] } | undefined;
        if (prefs?.budget_tier) setBudgetTier(prefs.budget_tier);
        if (Array.isArray(prefs?.interests)) setInterests(prefs.interests);
      })
      .catch(() => {
        // Non-blocking initial load
      });
  }, [accessToken]);

  function toggleInterest(tag: string) {
    setInterests((prev) => (prev.includes(tag) ? prev.filter((t) => t !== tag) : [...prev, tag]));
  }

  async function handleSave(e: FormEvent) {
    e.preventDefault();
    if (!accessToken) return;
    setSaving(true);
    setStatus(null);
    setError(null);
    try {
      const res = await fetch(`${apiClient.baseUrl}/customers/me/preferences`, {
        method: "PATCH",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${accessToken}`,
        },
        body: JSON.stringify({
          primary_language: language,
          preferred_currency: currency,
          budget_tier: budgetTier,
          interests,
        }),
      });
      if (!res.ok) throw new ApiError("Could not save preferences.", "save_error", res.status);
      setStatus("Preferences saved to your MOROOVA profile.");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to save settings.");
    } finally {
      setSaving(false);
    }
  }

  if (!isReady) return <div className={styles.page}>Loading account...</div>;

  if (!user || !accessToken) {
    return (
      <div className={styles.page}>
        <div className={styles.card}>
          <h1 className={styles.cardTitle}>Sign in to manage your account</h1>
          <Link href="/login" className={styles.saveBtn} style={{ textAlign: "center" }}>
            Sign in
          </Link>
        </div>
      </div>
    );
  }

  const initial = (user.full_name || user.email || "M").slice(0, 1).toUpperCase();

  return (
    <div className={styles.page}>
      <section className={styles.header}>
        <div className={styles.profileRow}>
          <div className={styles.avatar}>{initial}</div>
          <div>
            <h1 className={styles.name}>{user.full_name}</h1>
            <p className={styles.email}>{user.email}</p>
          </div>
        </div>
        <button type="button" className={styles.ghostBtn} onClick={() => void logout()}>
          Sign out
        </button>
      </section>

      <div className={styles.grid}>
        <form className={styles.card} onSubmit={handleSave}>
          <h2 className={styles.cardTitle}>Travel Preferences &amp; Settings</h2>
          {status ? <div className={styles.saved}>{status}</div> : null}
          {error ? <div className={styles.card} style={{ color: "var(--color-danger)" }}>{error}</div> : null}

          <label className={styles.field}>
            Preferred language
            <select className={styles.input} value={language} onChange={(e) => setLanguage(e.target.value)}>
              <option value="en">English</option>
              <option value="fr">Français</option>
              <option value="ar">العربية</option>
              <option value="ary">Moroccan Darija</option>
            </select>
          </label>

          <label className={styles.field}>
            Preferred currency
            <select className={styles.input} value={currency} onChange={(e) => setCurrency(e.target.value)}>
              <option value="EUR">EUR (€)</option>
              <option value="MAD">MAD (Moroccan Dirham)</option>
              <option value="USD">USD ($)</option>
              <option value="GBP">GBP (£)</option>
            </select>
          </label>

          <label className={styles.field}>
            Budget style
            <select className={styles.input} value={budgetTier} onChange={(e) => setBudgetTier(e.target.value)}>
              <option value="value">Smart Value</option>
              <option value="balanced">Balanced Boutique</option>
              <option value="luxury">Luxury Escapes</option>
            </select>
          </label>

          <div className={styles.field}>
            Travel interests
            <div className={styles.chipRow}>
              {INTEREST_OPTIONS.map((tag) => (
                <button
                  key={tag}
                  type="button"
                  className={`${styles.chip} ${interests.includes(tag) ? styles.chipActive : ""}`}
                  onClick={() => toggleInterest(tag)}
                >
                  {tag}
                </button>
              ))}
            </div>
          </div>

          <button type="submit" className={styles.saveBtn} disabled={saving}>
            {saving ? "Saving..." : "Save Settings"}
          </button>
        </form>

        <aside className={styles.card}>
          <h2 className={styles.cardTitle}>Privacy &amp; AI Memory</h2>
          <p style={{ fontSize: "0.9rem", color: "var(--color-muted)" }}>
            MOROOVA remembers only your explicit preferences to make future conversations and trip flows faster.
          </p>
          <Link href="/my-trips" className={styles.saveBtn} style={{ textAlign: "center", background: "var(--color-midnight)" }}>
            View My Trips
          </Link>
          <Link href="/concierge" className={styles.chip} style={{ textAlign: "center", padding: "0.75rem" }}>
            Open Trip Flow Studio →
          </Link>
        </aside>
      </div>
    </div>
  );
}
