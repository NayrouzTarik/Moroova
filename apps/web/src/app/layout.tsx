import type { Metadata } from "next";
import { Plus_Jakarta_Sans, Playfair_Display } from "next/font/google";
import { AuthProvider } from "@/components/AuthProvider";
import { ConditionalFooter } from "@/components/ConditionalFooter";
import { SiteNav } from "@/components/SiteNav";
import "./globals.css";

const jakarta = Plus_Jakarta_Sans({
  subsets: ["latin"],
  weight: ["400", "500", "600", "700", "800"],
  variable: "--font-jakarta",
  display: "swap",
});

const playfair = Playfair_Display({
  subsets: ["latin"],
  weight: ["500", "600", "700"],
  variable: "--font-playfair",
  display: "swap",
});

export const metadata: Metadata = {
  title: "MOROOVA — Morocco, waiting to be discovered.",
  description:
    "Your personal AI travel companion. Discover places, plan unforgettable journeys, and experience Morocco your way.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${jakarta.variable} ${playfair.variable}`}>
      <body>
        <AuthProvider>
          <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
            <SiteNav />
            <main style={{ flex: 1, minHeight: 0 }}>{children}</main>
            <ConditionalFooter />
          </div>
        </AuthProvider>
      </body>
    </html>
  );
}
