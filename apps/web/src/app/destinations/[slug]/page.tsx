import Link from "next/link";
import { notFound } from "next/navigation";
import { DESTINATIONS, findDestination } from "@/data/catalog";
import styles from "../../catalog.module.css";

export function generateStaticParams() {
  return DESTINATIONS.map((d) => ({ slug: d.slug }));
}

export default async function DestinationDetailPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const dest = findDestination(slug);
  if (!dest) notFound();

  return (
    <div className={styles.page}>
      <div className={styles.heroBanner}>
        <img src={dest.image} alt={dest.name} className={styles.heroBannerImg} />
        <div className={styles.heroBannerScrim} aria-hidden="true" />
        <div className={styles.heroBannerContent}>
          <span className={styles.tag}>{dest.category} · {dest.region}</span>
          <h1 className={styles.title} style={{ color: "#fff", marginTop: "0.9rem" }}>{dest.name}</h1>
          <p style={{ maxWidth: "56ch", opacity: 0.94 }}>{dest.tagline}</p>
        </div>
      </div>

      <div className={styles.detailGrid}>
        <div className={styles.box}>
          <h2>Overview</h2>
          <p className={styles.cardDesc}>{dest.overview}</p>
          <h3>Highlights</h3>
          <ul className={styles.list}>
            {dest.highlights.map((h) => (
              <li key={h}>{h}</li>
            ))}
          </ul>
          <h3>Things to do</h3>
          <ul className={styles.list}>
            {dest.thingsToDo.map((t) => (
              <li key={t}>{t}</li>
            ))}
          </ul>
        </div>

        <aside className={styles.box}>
          <h3>Suggested duration</h3>
          <p className={styles.cardMeta}>{dest.suggestedDuration}</p>
          <h3>Travel tips</h3>
          <ul className={styles.list}>
            {dest.travelTips.map((tip) => (
              <li key={tip}>{tip}</li>
            ))}
          </ul>
          <Link
            href={`/concierge?q=${encodeURIComponent(`Plan a trip to ${dest.name}`)}`}
            className={styles.ctaBtn}
          >
            Ask MOROOVA about {dest.name}
          </Link>
        </aside>
      </div>
    </div>
  );
}
