"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useAuth } from "@/components/AuthProvider";
import { apiClient, ApiError, ItineraryResponse, TripRecord } from "@/lib/api";
import styles from "../../catalog.module.css";

export default function TripDetailPage() {
  const { tripId } = useParams<{ tripId: string }>();
  const { user, accessToken, isReady } = useAuth();
  const [trip, setTrip] = useState<TripRecord | null>(null);
  const [itinerary, setItinerary] = useState<ItineraryResponse | null>(null);
  const [durationDays, setDurationDays] = useState(4);
  const [error, setError] = useState<string | null>(null);
  const [generating, setGenerating] = useState(false);

  useEffect(() => {
    if (!accessToken || !tripId) return;
    apiClient
      .getTrip(accessToken, tripId)
      .then(setTrip)
      .catch((err) => setError(err instanceof ApiError ? err.message : "Unable to load trip."));
  }, [accessToken, tripId]);

  async function handleCancelTrip() {
    if (!accessToken || !trip) return;
    if (!window.confirm("Cancel this trip? You can still review its history later.")) return;
    setError(null);
    try {
      const updated = await apiClient.updateTrip(accessToken, trip.id, { status: "cancelled" });
      setTrip(updated);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unable to cancel trip.");
    }
  }

  async function handleGenerate() {
    if (!accessToken || !trip) return;
    setError(null);
    setGenerating(true);
    try {
      const destinations = trip.destination_city ? [trip.destination_city] : ["Marrakech"];
      const res = await apiClient.generateItinerary(accessToken, trip.id, destinations, durationDays);
      setItinerary(res);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unable to generate itinerary.");
    } finally {
      setGenerating(false);
    }
  }

  if (!isReady) return <div className={styles.page}>Loading trip...</div>;

  if (!user || !accessToken) {
    return (
      <div className={styles.page}>
        <div className={styles.box}>
          <h1>Sign in required</h1>
          <Link href="/login" className={styles.ctaBtn}>Sign in</Link>
        </div>
      </div>
    );
  }

  return (
    <div className={styles.page}>
      <Link href="/my-trips" className={styles.cardMeta}>← Back to My Trips</Link>
      {error ? (
        <div className={styles.box} style={{ background: "var(--color-danger-bg)", color: "var(--color-danger)", margin: "1rem 0" }}>
          {error}
        </div>
      ) : null}

      {trip ? (
        <>
          <header className={styles.header} style={{ marginTop: "0.75rem" }}>
            <h1 className={styles.title}>{trip.title}</h1>
            <p className={styles.subtitle}>
              {trip.destination_city || "Morocco"} · {trip.party_size} traveler(s) · Status: {trip.status}
              {trip.budget_amount != null ? ` · Budget: ${trip.budget_amount} ${trip.currency}` : ""}
            </p>
          </header>

          <div className={styles.detailGrid}>
            <div className={styles.box}>
              <h2>Itinerary Timeline</h2>
              {itinerary ? (
                <>
                  <p className={styles.cardMeta}>{itinerary.data_source_note}</p>
                  {itinerary.days.map((day) => (
                    <div key={day.day_number} style={{ borderTop: "1px solid var(--color-border)", paddingTop: "0.75rem" }}>
                      <h3>{day.theme}</h3>
                      <ul className={styles.list}>
                        {day.items.map((item, idx) => (
                          <li key={idx}>
                            <strong>{item.time_slot}:</strong> {item.title} — {item.notes}
                          </li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </>
              ) : (
                <p className={styles.cardDesc}>
                  No itinerary generated yet. Choose a duration and generate a draft timeline.
                </p>
              )}
            </div>

            <aside className={styles.box}>
              <h3>Generate Draft Itinerary</h3>
              <label className={styles.cardMeta}>
                Duration (days)
                <input
                  className={styles.input}
                  type="number"
                  min={1}
                  max={30}
                  value={durationDays}
                  onChange={(e) => setDurationDays(Number(e.target.value))}
                  style={{ width: "100%", marginTop: "0.35rem" }}
                />
              </label>
              <button
                type="button"
                className={styles.ctaBtn}
                style={{ border: "none", cursor: "pointer" }}
                onClick={() => void handleGenerate()}
                disabled={generating}
              >
                {generating ? "Generating..." : "Generate Draft Itinerary"}
              </button>
              <Link href="/concierge" className={styles.filterBtn} style={{ textAlign: "center" }}>
                Refine in AI Concierge
              </Link>
              {trip.status !== "cancelled" ? (
                <button
                  type="button"
                  className={styles.filterBtn}
                  style={{ color: "var(--color-danger)", borderColor: "var(--color-danger)" }}
                  onClick={() => void handleCancelTrip()}
                >
                  Cancel trip
                </button>
              ) : (
                <span className={styles.cardMeta} style={{ color: "var(--color-danger)" }}>
                  Trip cancelled
                </span>
              )}
            </aside>
          </div>
        </>
      ) : (
        <p className={styles.cardDesc}>Loading trip details...</p>
      )}
    </div>
  );
}
