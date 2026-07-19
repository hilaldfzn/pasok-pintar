import { Package } from "lucide-react";
import Link from "next/link";

export default function AuthLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <div className="flex min-h-screen">
      {/* Left Panel — Brand (desktop only) */}
      <div className="relative hidden flex-col justify-between overflow-hidden bg-pasok-800 p-12 text-white lg:flex lg:w-1/2">
        {/* Subtle teal gradient overlay */}
        <div className="absolute inset-0 bg-gradient-to-br from-pasok-900 to-pasok-700 opacity-60" />

        <div className="relative z-10">
          <Link href="/" className="mb-16 flex items-center gap-2">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-white/20">
              <Package className="h-5 w-5 text-white" aria-hidden />
            </div>
            <span className="text-xl font-bold">
              Pasok<span className="text-pasok-300">Pintar</span>
            </span>
          </Link>

          <h1 className="mb-4 text-4xl font-extrabold leading-tight">
            Dari Bahan Baku Sampai Ekspor, Semua Terpantau
          </h1>
          <p className="mb-10 text-lg leading-relaxed text-pasok-200">
            Platform AI yang membantu UMKM Indonesia mengoptimalkan rantai pasok dengan data
            alternatif dan predictive analytics.
          </p>

          {/* Stats Grid */}
          <div className="grid grid-cols-3 gap-6">
            <div>
              <p className="font-mono text-3xl font-extrabold">67%</p>
              <p className="mt-1 text-sm text-pasok-300">UMKM kesulitan bahan baku stabil</p>
            </div>
            <div>
              <p className="font-mono text-3xl font-extrabold">45%</p>
              <p className="mt-1 text-sm text-pasok-300">Rugi akibat salah prediksi stok</p>
            </div>
            <div>
              <p className="font-mono text-3xl font-extrabold">62%</p>
              <p className="mt-1 text-sm text-pasok-300">UMKM unbankable</p>
            </div>
          </div>
        </div>

        <div className="relative z-10">
          <p className="text-sm text-pasok-300">&copy; 2026 PasokPintar. All rights reserved.</p>
        </div>
      </div>

      {/* Right Panel — Auth Content */}
      <div className="flex flex-1 items-center justify-center p-8">
        <div className="w-full max-w-md">
          {/* Mobile Logo */}
          <Link href="/" className="mb-8 flex items-center gap-2 lg:hidden">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-pasok-800">
              <Package className="h-4 w-4 text-white" aria-hidden />
            </div>
            <span className="text-lg font-bold">
              Pasok<span className="text-pasok-600">Pintar</span>
            </span>
          </Link>

          {children}
        </div>
      </div>
    </div>
  );
}
