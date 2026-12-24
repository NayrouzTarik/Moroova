"use client";

import { FormEvent, useEffect, useState } from "react";
import Link from "next/link";
import { useAuth } from "@/components/AuthProvider";
import { apiClient, ApiError, TripRecord } from "@/lib/api";
import styles from "./trips.module.css";

const FALLBACK_IMAGES = [
  "/images/marrakech.jpg",
  "/images/sahara-merzouga.jpg",
  "/images/chefchaouen.jpg",
  "/images/fes.jpg",
  "/images/essaouira.jpg",
  "/images/atlas-mountains.jpg",
];

function pickTripImage(trip: TripRecord, idx: number): string {
  const c = (trip.destination_city || "").toLowerCase();
  if (c.includes("sahara") || c.includes("merzouga")) return "/images/sahara-merzouga.jpg";
  if (c.includes("chef")) return "/images/chefchaouen.jpg";
  if (c.includes("fes")) return "/images/fes.jpg";
  if (c.includes("essaouira")) return "/images/essaouira.jpg";
  if (c.includes("atlas")) return "/images/atlas-mountains.jpg";
  if (c.includes("agafay")) return "/images/agafay.jpg";
  return FALLBACK_IMAGES[idx % FALLBACK_IMAGES.length];
}

export default function MyTripsPage() {
  const { user, accessToken, isReady } = useAuth();
  const [trips, setTrips] = useState<TripRecord[]>([]);
  const [showCreate, setShowCreate] = useState(false);
  const [title, setTitle] = useState("");
  const [city, setCity] = useState("");
  const [partySize, setPartySize] = useState(2);
  const [budget, setBudget] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [creating, setCreating] = useState(false);

  useEffect(() => {
    if (!accessToken) return;
    apiClient
      .listTrips(accessToken)
      .then(setTrips)
      .catch((err) => setError(err instanceof ApiError ? err.message : "Failed to load trips."));
  }, [accessToken]);

  async function handleCreate(e: FormEvent) {
    e.preventDefault();
    if (!accessToken || !title.trim()) return;
    setError(null);
    setCreating(true);
    try {
      const created = await apiClient.createTrip(accessToken, {
        title: title.trim(),
        destination_city: city.trim() || undefined,
        party_size: partySize,
        budget_amount: budget ? Number(budget) : undefined,
        currency: "EUR",
      });
      setTrips((prev) => [created, ...prev]);
      setTitle("");
      setCity("");
      setBudget("");
      setShowCreate(false);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unable to create trip.");
    } finally {
      setCreating(false);
    }
  }

  if (!isReady) return <div className={styles.page}>Loading trips...</div>;

  if (!user || !accessToken) {
    return (
      <div className={styles.page}>
        <div className={styles.emptyState}>
          <h1 className={styles.emptyTitle}>Your Morocco journeys</h1>
          <p className={styles.subtitle}>Sign in to view, create, and organize your trips.</p>
          <Link href="/login" className={styles.submitBtn}>Sign in</Link>
        </div>
      </div>
    );
  }

  return (
    <div className={styles.page}>
      <header className={styles.topBar}>
        <div>
          <div className={styles.kicker}>Traveler Workspace</div>
          <h1 className={styles.title}>My Trips</h1>
          <p className={styles.subtitle}>Your saved Morocco itineraries, preferences, and planning status.</p>
        </div>
        <button type="button" className={styles.newBtn} onClick={() => setShowCreate((v) => !v)}>
          {showCreate ? "Close" : "New trip"}
        </button>
      </header>

      {error ? <div className={styles.error} role="alert">{error}</div> : null}

      {showCreate ? (
        <form className={styles.createPanel} onSubmit={handleCreate}>
          <h2 style={{ fontFamily: "var(--font-display)", fontSize: "1.35rem", color: "var(--color-midnight)" }}>
            Create a trip
          </h2>
          <div className={styles.formGrid}>
            <label className={styles.field}>
              Trip title
              <input
                className={styles.input}
                type="text"
                placeholder="Autumn in Morocco"
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
              />
            </label>
            <label className={styles.field}>
              Primary destination
              <input
                className={styles.input}
                type="text"
                placeholder="Marrakech, Fes, Essaouira..."
                value={city}
                onChange={(e) => setCity(e.target.value)}
              />
            </label>
            <label className={styles.field}>
              Travelers
              <input
                className={styles.input}
                type="number"
                min={1}
                max={50}
                value={partySize}
                onChange={(e) => setPartySize(Number(e.target.value))}
              />
            </label>
            <label className={styles.field}>
              Budget (EUR)
              <input
                className={styles.input}
                type="number"
                min={0}
                placeholder="Optional"
                value={budget}
                onChange={(e) => setBudget(e.target.value)}
              />
            </label>
          </div>
          <div className={styles.formActions}>
            <button type="button" className={styles.ghostBtn} onClick={() => setShowCreate(false)}>
              Cancel
            </button>
            <button type="submit" className={styles.submitBtn} disabled={creating}>
              {creating ? "Creating..." : "Create trip"}
            </button>
          </div>
        </form>
      ) : null}

      {trips.length === 0 ? (
        <div className={styles.emptyState}>
          <h2 className={styles.emptyTitle}>No trips planned yet</h2>
          <p className={styles.subtitle}>
            Create your first trip above or open the Concierge to start shaping one through conversation.
          </p>
          <div style={{ display: "flex", gap: "0.75rem", flexWrap: "wrap", justifyContent: "center" }}>
            <button type="button" className={styles.newBtn} onClick={() => setShowCreate(true)}>
              Create trip
            </button>
            <Link href="/concierge" className={styles.ghostBtn}>
              Open Concierge
            </Link>
          </div>
        </div>
      ) : (
        <div className={styles.tripGrid}>
          {trips.map((t, idx) => (
            <Link key={t.id} href={`/my-trips/${t.id}`} className={styles.tripCard}>
              <img src={pickTripImage(t, idx)} alt={t.title} className={styles.tripImg} />
              <div className={styles.tripScrim} aria-hidden="true" />
              <div className={styles.tripBody}>
                <span className={styles.tripStatus}>{t.status}</span>
                <h2 className={styles.tripTitle}>{t.title}</h2>
                <p className={styles.tripMeta}>
                  {t.destination_city || "Destination pending"} · {t.party_size} guest(s)
                  {t.budget_amount != null ? ` · ${t.budget_amount} ${t.currency}` : ""}
                </p>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
