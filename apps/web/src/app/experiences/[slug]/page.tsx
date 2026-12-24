import Link from "next/link";
import { notFound } from "next/navigation";
import { EXPERIENCES, findExperience } from "@/data/catalog";
import styles from "../../catalog.module.css";

export function generateStaticParams() {
  return EXPERIENCES.map((e) => ({ slug: e.slug }));
}

export default async function ExperienceDetailPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const exp = findExperience(slug);
  if (!exp) notFound();

  return (
    <div className={styles.page}>
      <div className={styles.heroBanner}>
        <img src={exp.image} alt={exp.title} className={styles.heroBannerImg} />
        <div className={styles.heroBannerScrim} aria-hidden="true" />
        <div className={styles.heroBannerContent}>
          <span className={styles.tag}>{exp.category} · {exp.city}</span>
          <h1 className={styles.title} style={{ color: "#fff", marginTop: "0.9rem" }}>{exp.title}</h1>
          <p style={{ maxWidth: "56ch", opacity: 0.94 }}>{exp.summary}</p>
        </div>
      </div>

      <div className={styles.detailGrid}>
        <div className={styles.box}>
          <h2>About this experience</h2>
          <p className={styles.cardDesc}>{exp.description}</p>
          <p className={styles.cardMeta}>Duration: {exp.duration}</p>
        </div>

        <aside className={styles.box}>
          <h3>Booking status</h3>
          <p className={styles.cardMeta}>{exp.bookingMode}</p>
          <p className={styles.cardDesc}>{exp.indicativeNote}</p>
          <Link
            href={`/concierge?q=${encodeURIComponent(`Tell me about "${exp.title}" in ${exp.city}`)}`}
            className={styles.ctaBtn}
          >
            Add to trip conversation
          </Link>
        </aside>
      </div>
    </div>
  );
}
