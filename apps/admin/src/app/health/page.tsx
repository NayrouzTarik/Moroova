"use client";

import { useEffect, useState } from "react";
import { adminApi } from "@/lib/adminApi";
import styles from "@/components/AdminShell.module.css";

export default function HealthPage() {
  const [data, setData] = useState<Record<string, unknown> | null>(null);

  useEffect(() => {
    adminApi.health().then(setData).catch(() => setData({ status: "error" }));
  }, []);

  const checks = (data?.checks as Record<string, { status: string; detail?: string }> | undefined) ?? {};

  return (
    <div>
      <div className={styles.pageHead}>
        <div>
          <h1 className={styles.pageTitle}>System Health</h1>
          <p className={styles.pageSub}>Live readiness probe from /api/v1/health/ready.</p>
        </div>
        <span className={`${styles.badge} ${data?.status === "ok" ? styles.badgeOk : styles.badgeWarn}`}>
          Overall: {String(data?.status ?? "checking")}
        </span>
      </div>

      <div className={styles.kpiGrid}>
        {Object.entries(checks).map(([name, info]) => (
          <div key={name} className={styles.card}>
            <div className={styles.kpiLabel}>{name}</div>
            <div className={styles.kpiValue} style={{ fontSize: "1.25rem" }}>{info.status.toUpperCase()}</div>
            <p className={styles.pageSub}>{info.detail}</p>
          </div>
        ))}
        <div className={styles.card}>
          <div className={styles.kpiLabel}>Live Voice Metrics</div>
          <div className={styles.kpiValue} style={{ fontSize: "1.1rem" }}>Phase 6</div>
          <p className={styles.pageSub}>Call duration &amp; audio latency activate with the voice media plane.</p>
        </div>
      </div>
    </div>
  );
}
