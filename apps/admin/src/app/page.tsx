import styles from "./page.module.css";

const SECTIONS = [
  "Overview",
  "AI Providers & Models",
  "Voice Management",
  "Agent Configuration",
  "Conversations",
  "Bookings",
  "Suppliers",
  "Integrations",
  "Monitoring & Logs",
  "Security & Access",
];

export default function AdminHomePage() {
  const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

  return (
    <div className={styles.shell}>
      <aside className={styles.sidebar}>
        <div className={styles.logo}>MOROOVA ADMIN</div>
        <ul className={styles.navList}>
          {SECTIONS.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      </aside>

      <main className={styles.main}>
        <header className={styles.header}>
          <h1 className={styles.title}>Platform Control Center</h1>
          <p className={styles.subtitle}>
            Phase 1 foundation shell. Full analytics, provider switching, and RBAC consoles arrive in Phases 2 &amp; 8.
          </p>
        </header>

        <section className={styles.grid}>
          <div className={styles.card}>
            <div className={styles.cardLabel}>Backend API</div>
            <div className={styles.cardValue}>{apiUrl}</div>
          </div>
          <div className={styles.card}>
            <div className={styles.cardLabel}>Auth Model</div>
            <div className={styles.cardValue}>JWT + RBAC</div>
          </div>
          <div className={styles.card}>
            <div className={styles.cardLabel}>Object Storage</div>
            <div className={styles.cardValue}>Cloudflare R2 (S3)</div>
          </div>
          <div className={styles.card}>
            <div className={styles.cardLabel}>Voice Gateway</div>
            <div className={styles.cardValue}>Go Adapter (Phase 5)</div>
          </div>
        </section>
      </main>
    </div>
  );
}
