"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAdminAuth } from "@/components/AdminAuthProvider";
import styles from "./AdminShell.module.css";

const NAV_ITEMS = [
  { href: "/", label: "Overview", short: "OV" },
  { href: "/customers", label: "Customers", short: "CU" },
  { href: "/conversations", label: "Conversations", short: "CV" },
  { href: "/providers", label: "AI & Providers", short: "AI" },
  { href: "/trips", label: "Trips & Itineraries", short: "TR" },
  { href: "/suppliers", label: "Suppliers", short: "SU" },
  { href: "/bookings", label: "Bookings", short: "BK" },
  { href: "/analytics", label: "Analytics", short: "AN" },
  { href: "/health", label: "System Health", short: "SH" },
  { href: "/settings", label: "Settings", short: "ST" },
];

export function AdminShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { user, logout } = useAdminAuth();
  const [collapsed, setCollapsed] = useState(false);

  if (pathname === "/login") return <>{children}</>;

  const active = NAV_ITEMS.find((i) => i.href === pathname)?.label ?? "Back Office";

  return (
    <div className={`${styles.shell} ${collapsed ? styles.shellCollapsed : ""}`}>
      <aside className={styles.sidebar}>
        <div className={styles.brandRow}>
          <Link href="/" className={styles.brand}>
            <img src="/brand/moroova-logo.png" alt="MOROOVA" className={styles.brandImg} />
            {!collapsed ? <span>MOROOVA</span> : null}
          </Link>
          <button
            type="button"
            className={styles.collapseBtn}
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
            onClick={() => setCollapsed((v) => !v)}
          >
            {collapsed ? "›" : "‹"}
          </button>
        </div>

        <nav className={styles.nav} aria-label="Back office navigation">
          {NAV_ITEMS.map((item) => {
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`${styles.navLink} ${isActive ? styles.navActive : ""}`}
                title={item.label}
              >
                <span style={{ fontSize: "0.72rem", opacity: 0.7, width: 22 }}>{item.short}</span>
                {!collapsed ? <span>{item.label}</span> : null}
              </Link>
            );
          })}
        </nav>
      </aside>

      <div className={styles.mainWrap}>
        <header className={styles.topBar}>
          <span className={styles.crumb}>MOROOVA Ops / {active}</span>
          <div className={styles.topRight}>
            {user ? (
              <>
                <span>{user.full_name} ({user.roles.join(", ") || "user"})</span>
                <button type="button" className={styles.signOutBtn} onClick={logout}>
                  Sign out
                </button>
              </>
            ) : (
              <Link href="/login" className={styles.btnPrimary}>Sign in</Link>
            )}
          </div>
        </header>

        <main className={styles.content}>{children}</main>
      </div>
    </div>
  );
}
