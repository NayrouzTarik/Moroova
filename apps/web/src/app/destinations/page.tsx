"use client";

import { useState } from "react";
import Link from "next/link";
import { DESTINATIONS } from "@/data/catalog";
import styles from "../catalog.module.css";

const CATEGORIES = ["All", "Imperial Cities", "Desert", "Mountains", "Coast"] as const;

export default function DestinationsPage() {
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState<string>("All");

  const filtered = DESTINATIONS.filter((d) => {
    const matchesCat = category === "All" || d.category === category;
    const q = query.trim().toLowerCase();
    const matchesQ =
      !q ||
      d.name.toLowerCase().includes(q) ||
      d.region.toLowerCase().includes(q) ||
      d.tagline.toLowerCase().includes(q);
    return matchesCat && matchesQ;
  });

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <h1 className={styles.title}>Destinations across Morocco</h1>
        <p className={styles.subtitle}>
          Explore curated regions and ask MOROOVA to weave them into a tailored itinerary.
        </p>
      </header>

      <div className={styles.controls}>
        <input
          type="search"
          className={styles.input}
          placeholder="Search city or region..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          aria-label="Search destinations"
        />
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
        {filtered.map((dest) => (
          <Link key={dest.slug} href={`/destinations/${dest.slug}`} className={styles.card}>
            <div className={styles.media}>
              <img src={dest.image} alt={dest.name} className={styles.mediaImg} loading="lazy" />
              <span className={styles.tag}>{dest.category}</span>
            </div>
            <div className={styles.body}>
              <span className={styles.cardMeta}>{dest.region} · {dest.suggestedDuration}</span>
              <h2 className={styles.cardTitle}>{dest.name}</h2>
              <p className={styles.cardDesc}>{dest.tagline}</p>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}
