import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "MOROOVA Admin — Operations Dashboard",
  description: "Internal administration, AI provider registry, voice monitoring, and booking operations.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
