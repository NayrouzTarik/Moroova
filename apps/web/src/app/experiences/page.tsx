"use client";

import { useState } from "react";
import Link from "next/link";
import { EXPERIENCES } from "@/data/catalog";
import styles from "../catalog.module.css";

const CATEGORIES = ["All", "Culture & Heritage", "Adventure", "Desert", "Gastronomy", "Nature", "Wellness"] as const;

export default function ExperiencesPage() {
  const [category, setCategory] = useState<string>("All");
  const filtered = EXPERIENCES.filter((e) => category === "All" || e.category === category);

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <h1 className={styles.title}>Morocco Experiences</h1>
        <p className={styles.subtitle}>
          Discovery previews across heritage, desert, culinary, wellness, and nature. Live pricing and
          booking verification arrive with supplier integrations in Phases 6–7.
        </p>
      </header>

      <div className={styles.controls}>
        {CATEGORIES.map((cat) => (
          <button
            key={cat}
            type="button"
            className={`${styles.filterBtn} ${category === cat ? styles.filterBtnActive : ""}`}
            onClick={() => setCategory(cat)}
          >
            {cat}
          </button>
        ))}
      </div>

      <div className={styles.grid}>
        {filtered.map((exp) => (
          <Link key={exp.slug} href={`/experiences/${exp.slug}`} className={styles.card}>
            <div className={styles.media}>
              <img src={exp.image} alt={exp.title} className={styles.mediaImg} loading="lazy" />
              <span className={styles.tag}>{exp.category}</span>
            </div>
            <div className={styles.body}>
              <span className={styles.cardMeta}>{exp.city} · {exp.duration}</span>
              <h2 className={styles.cardTitle}>{exp.title}</h2>
              <p className={styles.cardDesc}>{exp.summary}</p>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}
