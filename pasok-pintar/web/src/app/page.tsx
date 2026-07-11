import { ArrowRight, Banknote, Handshake, LineChart, Target } from "lucide-react";
import Link from "next/link";

const FEATURES = [
  {
    icon: LineChart,
    name: "PasokRadar",
    desc: "Prediksi harga bahan baku 7–30 hari dari data resmi PIHPS Bank Indonesia, lengkap dengan rekomendasi waktu beli.",
  },
  {
    icon: Handshake,
    name: "PasokMitra",
    desc: "Temukan supplier terbaik lewat skor transparan: jarak, harga, rating, ketersediaan, dan reliabilitas.",
  },
  {
    icon: Target,
    name: "PasokTarget",
    desc: "Unggah data penjualan, dapatkan prediksi permintaan mingguan dan kalkulasi kebutuhan bahan baku otomatis.",
  },
  {
    icon: Banknote,
    name: "PasokModal",
    desc: "Simulasi skor kredit self-assessment dari rekam jejak operasional — langkah awal menuju pembiayaan formal.",
  },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white">
      <header className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
        <p className="text-xl font-extrabold text-pasok-700">PasokPintar</p>
        <nav className="flex items-center gap-3">
          <Link
            href="/login"
            className="rounded-lg px-4 py-2 text-sm font-semibold text-slate-600 hover:bg-slate-100"
          >
            Masuk
          </Link>
          <Link
            href="/register"
            className="rounded-lg bg-pasok-600 px-4 py-2 text-sm font-semibold text-white hover:bg-pasok-700"
          >
            Daftar Gratis
          </Link>
        </nav>
      </header>

      <main>
        <section className="mx-auto max-w-6xl px-6 py-20 text-center">
          <p className="fade-up mx-auto inline-block rounded-full bg-pasok-50 px-4 py-1.5 text-sm font-semibold text-pasok-800">
            AI Supply Chain Intelligence untuk UMKM Indonesia
          </p>
          <h1 className="fade-up fade-up-1 mx-auto mt-6 max-w-3xl text-4xl font-extrabold leading-tight text-slate-900 md:text-5xl">
            Dari Bahan Baku Sampai Ekspor,{" "}
            <span className="text-pasok-700">Semua Terpantau &amp; Terprediksi</span>
          </h1>
          <p className="fade-up fade-up-2 mx-auto mt-6 max-w-2xl text-lg text-slate-500">
            Berhenti menebak. PasokPintar mengubah keputusan pengadaan, produksi,
            dan permodalan UMKM menjadi keputusan berbasis data.
          </p>
          <div className="fade-up fade-up-3 mt-8">
            <Link
              href="/register"
              className="inline-flex items-center gap-2 rounded-lg bg-pasok-600 px-6 py-3 text-base font-semibold text-white hover:bg-pasok-700"
            >
              Mulai Sekarang — Gratis
              <ArrowRight className="h-5 w-5" aria-hidden />
            </Link>
          </div>
        </section>

        <section aria-label="Fitur" className="border-t border-slate-100 bg-slate-50">
          <div className="mx-auto grid max-w-6xl gap-6 px-6 py-16 sm:grid-cols-2">
            {FEATURES.map(({ icon: Icon, name, desc }) => (
              <div
                key={name}
                className="rounded-xl border border-slate-200 bg-white p-6"
              >
                <span className="inline-block rounded-lg bg-pasok-50 p-2.5">
                  <Icon className="h-6 w-6 text-pasok-700" aria-hidden />
                </span>
                <h2 className="mt-4 text-lg font-bold text-slate-900">{name}</h2>
                <p className="mt-2 text-sm leading-relaxed text-slate-500">{desc}</p>
              </div>
            ))}
          </div>
        </section>
      </main>

      <footer className="mx-auto max-w-6xl px-6 py-8 text-center text-sm text-slate-400">
        PasokPintar — Tim S0197 · PIDI-DIGDAYA X Hackathon 2026 (Bank Indonesia × OJK)
      </footer>
    </div>
  );
}
