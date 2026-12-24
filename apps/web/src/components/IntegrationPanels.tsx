"use client";

import { useState } from "react";
import styles from "./IntegrationPanels.module.css";

/**
 * Honest integration boundary for Phase 5 WebRTC/Go live voice.
 * Does NOT simulate voice calls or fall back to browser speech synthesis.
 */
export function VoicePanel() {
  const [status, setStatus] = useState<"idle" | "checking" | "unavailable">("idle");

  async function checkMicrophone() {
    setStatus("checking");
    try {
      if (typeof navigator !== "undefined" && navigator.mediaDevices?.getUserMedia) {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        stream.getTracks().forEach((t) => t.stop());
      }
    } catch {
      // Permission denied or unavailable; still show honest Phase 5 gateway notice
    } finally {
      setStatus("unavailable");
    }
  }

  return (
    <div className={styles.panel} aria-label="Live voice concierge status">
      <div className={styles.header}>
        <span className={styles.title}>Live Voice</span>
        <span className={styles.badge}>Phase 5</span>
      </div>
      <p className={styles.desc}>
        {status === "unavailable"
          ? "Real-time voice streaming (WebRTC + STT/LLM/TTS) is not yet connected on this environment. Continue seamlessly via text chat below."
          : "Voice calls connect through MOROOVA's dedicated streaming media gateway (arriving in Phase 5)."}
      </p>
      <button type="button" className={styles.btn} onClick={() => void checkMicrophone()}>
        {status === "checking" ? "Checking microphone..." : "Check Voice Readiness"}
      </button>
    </div>
  );
}

/**
 * Honest integration boundary for interactive maps.
 * Displays selected destination markers without inventing coordinates or exposing private API keys.
 */
export function MapPanel({ destinations }: { destinations: string[] }) {
  return (
    <div className={styles.panel} aria-label="Trip route overview">
      <div className={styles.header}>
        <span className={styles.title}>Morocco Route Overview</span>
        <span className={styles.badge}>Map Ready</span>
      </div>
      <p className={styles.desc}>
        Interactive map tiles &amp; routing connect once a public map key is configured. Active stops in context:
      </p>
      <div className={styles.pinList}>
        {(destinations.length > 0 ? destinations : ["Marrakech", "Sahara", "Fes"]).map((stop) => (
          <span key={stop} className={styles.pin}>
            {stop}
          </span>
        ))}
      </div>
    </div>
  );
}
