import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "MOROOVA — Your Morocco. Your kind of adventure.",
  description:
    "AI-powered multilingual travel concierge for discovering, planning, and booking Morocco seamlessly across web and WhatsApp.",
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
