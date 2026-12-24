import styles from "./page.module.css";

export default function HomePage() {
  const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

  return (
    <div className={styles.page}>
      <header className={styles.nav}>
        <span className={styles.brand}>MOROOVA</span>
        <nav className={styles.navLinks}>
          <a href="#destinations">Destinations</a>
          <a href="#experiences">Experiences</a>
          <a href="#concierge">Concierge</a>
        </nav>
      </header>

      <main className={styles.hero} id="concierge">
        <div className={styles.heroInner}>
          <span className={styles.eyebrow}>Phase 1 Foundation</span>
          <h1 className={styles.title}>Your Morocco. Your kind of adventure.</h1>
          <p className={styles.subtitle}>
            Meet your year-round, multilingual AI travel concierge across web and WhatsApp —
            from Marrakech riads and Atlas escapes to seamless private transfers.
          </p>
          <div className={styles.promptBar}>
            <input
              className={styles.promptInput}
              type="text"
              placeholder="Tell us what you want to experience in Morocco..."
              aria-label="Describe your Morocco trip"
              readOnly
            />
            <button className={styles.promptButton} type="button">
              Plan Trip
            </button>
          </div>
          <p className={styles.note}>
            Connected API target: <code>{apiUrl}</code> (AI chat &amp; workspace launch in Phases 3–4).
          </p>
        </div>
      </main>

      <footer className={styles.footer}>
        <span>MOROOVA — Morocco AI Travel Concierge</span>
        <span>English · Français · العربية</span>
      </footer>
    </div>
  );
}
