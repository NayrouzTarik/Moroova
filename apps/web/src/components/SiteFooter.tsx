import Link from "next/link";
import styles from "./SiteFooter.module.css";

export function SiteFooter() {
  return (
    <footer className={styles.footer}>
      <div className={styles.inner}>
        <div>
          <img
            src="/brand/moroova-logo.png"
            alt="MOROOVA"
            width={64}
            height={64}
            style={{
              background: "#faf6ef",
              borderRadius: "10px",
              padding: "4px",
              marginBottom: "0.75rem",
              objectFit: "contain",
            }}
          />
          <div className={styles.brand}>MOROOVA</div>
          <p className={styles.desc}>
            Your year-round, multilingual AI travel concierge for discovering and planning Morocco.
          </p>
        </div>

        <div>
          <h3 className={styles.heading}>Explore</h3>
          <div className={styles.colLinks}>
            <Link href="/destinations">Destinations</Link>
            <Link href="/experiences">Experiences</Link>
            <Link href="/concierge">AI Concierge</Link>
          </div>
        </div>

        <div>
          <h3 className={styles.heading}>Traveler</h3>
          <div className={styles.colLinks}>
            <Link href="/my-trips">My Trips</Link>
            <Link href="/login">Sign in</Link>
            <Link href="/register">Create account</Link>
          </div>
        </div>

        <div>
          <h3 className={styles.heading}>Languages</h3>
          <div className={styles.colLinks}>
            <span>English</span>
            <span>Français</span>
            <span>العربية / Darija</span>
          </div>
        </div>
      </div>

      <div className={styles.bottom}>
        <span>© {new Date().getFullYear()} MOROOVA. Year-round Morocco travel concierge.</span>
        <span>Discovery previews are clearly labeled; bookings require explicit confirmation.</span>
      </div>
    </footer>
  );
}
