import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Stardust Atlas — Main-Belt Asteroids",
  description:
    "An interactive atlas of main-belt asteroids, powered by NASA/JPL's Small-Body Database.",
  openGraph: {
    title: "Stardust Atlas",
    description:
      "Explore the orbits, sizes, and stories of minor worlds between Mars and Jupiter.",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen font-sans antialiased">
        {children}
      </body>
    </html>
  );
}
