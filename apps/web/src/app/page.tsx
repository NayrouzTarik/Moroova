import Link from "next/link";
import { DESTINATIONS, EXPERIENCES, SAMPLE_ITINERARIES } from "@/data/catalog";
import styles from "./page.module.css";

export default function HomePage() {
  const featuredDestinations = DESTINATIONS.slice(0, 5);

  return (
    <>
      <section className={styles.hero}>
        <img
          src="/images/hero-morocco.jpg"
          alt="Panoramic twilight view across Moroccan medina rooftops and the Atlas Mountains"
          className={styles.heroBg}
        />
        <div className={styles.heroScrim} aria-hidden="true" />

        <div className={styles.heroInner}>
          <div>
            <span className={styles.eyebrow}>MOROOVA · AI Travel Concierge</span>
            <h1 className={styles.title}>Morocco, waiting to be discovered.</h1>
            <p className={styles.subtitle}>
              Your personal AI travel companion. Discover hidden riads, craft multi-city journeys,
              and experience Morocco in English, French, Arabic, or Darija.
            </p>
            <form action="/concierge" className={styles.searchBar}>
              <input
                name="q"
                className={styles.searchInput}
                type="text"
                placeholder="Where do you want to wander in Morocco?"
                aria-label="Describe your Morocco trip"
              />
              <button type="submit" className={styles.searchBtn}>
                Plan My Trip
              </button>
            </form>
          </div>

          <aside className={styles.heroCard} aria-label="Quick trip prompts">
            <span className={styles.heroCardTitle}>Start with one click</span>
            <div className={styles.chipGroup}>
              <Link href="/concierge?q=Weekend+in+Marrakech+with+a+riad" className={styles.chip}>
                Marrakech Riad Weekend
              </Link>
              <Link href="/concierge?q=7-day+imperial+cities+and+Sahara+trip" className={styles.chip}>
                7-Day Sahara Route
              </Link>
              <Link href="/concierge?q=Food+and+artisan+experiences+in+Fes" className={styles.chip}>
                Fes Gastronomy
              </Link>
              <Link href="/concierge?q=Salam+bghit+trip+l+Chefchaouen" className={styles.chip}>
                Plan in Darija
              </Link>
            </div>
            <p style={{ color: "rgba(250, 246, 239, 0.78)", fontSize: "0.84rem" }}>
              AI chat &amp; structured trip planning are live. Streaming voice gateway arrives in Phase 5.
            </p>
          </aside>
        </div>
      </section>

      <section className={styles.section}>
        <div className={styles.sectionHead}>
          <div>
            <div className={styles.sectionKicker}>Signature Regions</div>
            <h2 className={styles.sectionTitle}>Explore Morocco</h2>
          </div>
          <Link href="/destinations" className={styles.sectionLink}>
            View all 7 destinations →
          </Link>
        </div>

        <div className={styles.bento}>
          {featuredDestinations.map((dest, idx) => (
            <Link
              key={dest.slug}
              href={`/destinations/${dest.slug}`}
              className={`${styles.photoCard} ${idx === 0 ? styles.bentoFeatured : ""}`}
            >
              <img src={dest.image} alt={dest.name} className={styles.photoImg} loading="lazy" />
              <div className={styles.photoOverlay} aria-hidden="true" />
              <div className={styles.photoContent}>
                <span className={styles.photoTag}>{dest.category}</span>
                <h3 className={styles.photoTitle}>{dest.name}</h3>
                <p className={styles.photoMeta}>{dest.tagline}</p>
              </div>
            </Link>
          ))}
        </div>
      </section>

      <div className={styles.sectionDark}>
        <section className={styles.section}>
          <div className={styles.sectionHead}>
            <div>
              <div className={styles.sectionKicker} style={{ color: "var(--color-gold)" }}>
                Intelligent Concierge
              </div>
              <h2 className={styles.sectionTitle} style={{ color: "#ffffff" }}>
                How MOROOVA works
              </h2>
            </div>
          </div>
          <div className={styles.stepsGrid}>
            <div className={styles.stepCard}>
              <div className={styles.stepNum}>01</div>
              <h3 className={styles.stepTitle}>Speak or type naturally</h3>
              <p className={styles.stepDesc}>
                Tell us your travel style, dates, or budget in English, French, Arabic, or Darija —
                switching languages anytime without losing context.
              </p>
            </div>
            <div className={styles.stepCard}>
              <div className={styles.stepNum}>02</div>
              <h3 className={styles.stepTitle}>Build structured journeys</h3>
              <p className={styles.stepDesc}>
                Every idea becomes a living trip plan with destinations, pacing, and saved preferences
                stored cleanly in your account.
              </p>
            </div>
            <div className={styles.stepCard}>
              <div className={styles.stepNum}>03</div>
              <h3 className={styles.stepTitle}>Verified booking &amp; real support</h3>
              <p className={styles.stepDesc}>
                No booking is ever confirmed without your explicit approval and supplier confirmation.
                Escalate to a human specialist anytime.
              </p>
            </div>
          </div>
        </section>
      </div>

      <section className={styles.section}>
        <div className={styles.sectionHead}>
          <div>
            <div className={styles.sectionKicker}>Curated Ideas</div>
            <h2 className={styles.sectionTitle}>Discover experiences</h2>
          </div>
          <Link href="/experiences" className={styles.sectionLink}>
            Browse all experiences →
          </Link>
        </div>

        <div className={styles.expGrid}>
          {EXPERIENCES.slice(0, 3).map((exp) => (
            <Link key={exp.slug} href={`/experiences/${exp.slug}`} className={styles.expCard}>
              <div className={styles.expMedia}>
                <img src={exp.image} alt={exp.title} className={styles.expImg} loading="lazy" />
                <span className={styles.expBadge}>{exp.category}</span>
              </div>
              <div className={styles.expBody}>
                <h3 className={styles.expTitle}>{exp.title}</h3>
                <p className={styles.sectionSub} style={{ fontSize: "0.88rem" }}>
                  {exp.city} · {exp.duration}
                </p>
                <p className={styles.sectionSub} style={{ fontSize: "0.88rem" }}>
                  {exp.summary}
                </p>
              </div>
            </Link>
          ))}
        </div>
      </section>

      <div className={styles.sectionAlt}>
        <section className={styles.section}>
          <div className={styles.sectionHead}>
            <div>
              <div className={styles.sectionKicker}>Inspiration Routes</div>
              <h2 className={styles.sectionTitle}>Featured sample itineraries</h2>
            </div>
          </div>
          <div className={styles.stepsGrid}>
            {SAMPLE_ITINERARIES.map((it) => (
              <div key={it.id} className={styles.itineraryCard}>
                <span className={styles.badgeSample}>Curated Sample</span>
                <h3 className={styles.expTitle}>{it.title}</h3>
                <p className={styles.sectionSub} style={{ fontSize: "0.9rem" }}>
                  <strong>{it.duration}</strong> · {it.profile}
                </p>
                <p style={{ fontSize: "0.88rem", color: "var(--color-turquoise)", fontWeight: 600 }}>
                  {it.route.join(" → ")}
                </p>
                <p className={styles.sectionSub} style={{ fontSize: "0.88rem" }}>
                  {it.summary}
                </p>
                <Link
                  href={`/concierge?q=${encodeURIComponent(`Customize the "${it.title}" itinerary`)}`}
                  className={styles.sectionLink}
                  style={{ marginTop: "0.35rem" }}
                >
                  Adapt with AI Concierge →
                </Link>
              </div>
            ))}
          </div>
        </section>
      </div>
    </>
  );
}
