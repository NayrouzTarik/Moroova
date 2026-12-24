"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useAuth } from "@/components/AuthProvider";
import styles from "./SiteNav.module.css";

export function SiteNav() {
  const { user, logout } = useAuth();
  const [open, setOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    function onDocClick(e: MouseEvent) {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    }
    document.addEventListener("mousedown", onDocClick);
    return () => document.removeEventListener("mousedown", onDocClick);
  }, []);

  const firstName = user?.full_name.split(" ")[0] ?? "";
  const initial = (user?.full_name || user?.email || "M").slice(0, 1).toUpperCase();

  return (
    <header className={styles.header}>
      <Link href="/" className={styles.brand} aria-label="MOROOVA Home">
        <img
          src="/brand/moroova-logo.png"
          alt="MOROOVA logo"
          className={styles.brandLogo}
          width={44}
          height={44}
        />
        MOROOVA
      </Link>

      <nav className={styles.links} aria-label="Primary navigation">
        <Link href="/">Home</Link>
        <Link href="/destinations">Destinations</Link>
        <Link href="/experiences">Experiences</Link>
        <Link href="/concierge">AI Concierge</Link>
        {user ? <Link href="/my-trips">My Trips</Link> : null}
      </nav>

      <div className={styles.actions}>
        {user ? (
          <div className={styles.userMenu} ref={menuRef}>
            <button
              type="button"
              className={styles.userTrigger}
              aria-haspopup="menu"
              aria-expanded={open}
              onClick={() => setOpen((v) => !v)}
            >
              <span className={styles.avatar} aria-hidden="true">{initial}</span>
              <span>{firstName}</span>
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <polyline points="6 9 12 15 18 9" />
              </svg>
            </button>

            {open ? (
              <div className={styles.dropdown} role="menu">
                <div className={styles.dropdownHead}>
                  <div className={styles.dropdownName}>{user.full_name}</div>
                  <div className={styles.dropdownEmail}>{user.email}</div>
                </div>
                <Link href="/account" className={styles.dropdownItem} role="menuitem" onClick={() => setOpen(false)}>
                  Account &amp; settings
                </Link>
                <Link href="/my-trips" className={styles.dropdownItem} role="menuitem" onClick={() => setOpen(false)}>
                  My trips
                </Link>
                <div className={styles.dropdownSignout}>
                  <button
                    type="button"
                    className={styles.dropdownItem}
                    role="menuitem"
                    onClick={() => {
                      setOpen(false);
                      void logout();
                    }}
                  >
                    Sign out
                  </button>
                </div>
              </div>
            ) : null}
          </div>
        ) : (
          <>
            <Link href="/login" className={styles.ghostBtn}>
              Sign in
            </Link>
            <Link href="/concierge" className={styles.primaryBtn}>
              Plan Trip
            </Link>
          </>
        )}
      </div>
    </header>
  );
}
