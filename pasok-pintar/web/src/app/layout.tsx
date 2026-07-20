import type { Metadata } from "next";
import { JetBrains_Mono, Plus_Jakarta_Sans } from "next/font/google";
import "./globals.css";
import { Providers } from "./providers";

const jakarta = Plus_Jakarta_Sans({
  variable: "--font-jakarta",
  subsets: ["latin"],
});

const jetbrains = JetBrains_Mono({
  variable: "--font-jetbrains",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "PasokPintar - Supply Chain Intelligence untuk UMKM",
  description:
    "Dari bahan baku sampai ekspor, semua terpantau & terprediksi. Prediksi harga, supplier matching, demand forecasting, dan skor kredit untuk UMKM Indonesia.",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="id" className="h-full">
      <body
        className={`${jakarta.variable} ${jetbrains.variable} font-sans min-h-full`}
      >
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
