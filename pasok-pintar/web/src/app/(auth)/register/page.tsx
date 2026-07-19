"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { Briefcase, Lock, Mail, MapPin } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Alert, Button, Input } from "@/components/ui/primitives";
import { api, ApiError } from "@/lib/api";
import { type AuthUser, useAuthStore } from "@/stores/auth";

const schema = z.object({
  business_name: z.string().min(2, "Nama usaha minimal 2 karakter"),
  email: z.string().email("Format email tidak valid"),
  password: z.string().min(8, "Password minimal 8 karakter"),
  city: z.string().optional(),
  province: z.string().optional(),
});
type FormValues = z.infer<typeof schema>;

interface TokenResponse {
  access_token: string;
  refresh_token: string;
  user: AuthUser;
}

export default function RegisterPage() {
  const router = useRouter();
  const setSession = useAuthStore((s) => s.setSession);
  const [serverError, setServerError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<FormValues>({ resolver: zodResolver(schema) });

  const onSubmit = async (values: FormValues) => {
    setServerError(null);
    try {
      const session = await api<TokenResponse>("/auth/register", {
        method: "POST",
        body: JSON.stringify(values),
      });
      setSession(session);
      router.replace("/dashboard");
    } catch (err) {
      setServerError(
        err instanceof ApiError
          ? err.message
          : "Tidak dapat terhubung ke server. Periksa koneksi Anda lalu coba lagi.",
      );
    }
  };

  return (
    <>
      {/* Tab Switcher */}
      <div className="mb-8 flex rounded-xl bg-slate-100 p-1 fade-up">
        <Link
          href="/login"
          className="flex-1 rounded-lg py-2.5 text-center text-sm font-semibold text-slate-500 transition-colors hover:text-slate-700"
        >
          Masuk
        </Link>
        <Link
          href="/register"
          className="flex-1 rounded-lg bg-white py-2.5 text-center text-sm font-semibold text-slate-900 shadow-sm"
          aria-current="page"
        >
          Daftar
        </Link>
      </div>

      {/* Register Form */}
      <div className="fade-up fade-up-1">
        <h2 className="mb-1 text-2xl font-bold">Daftarkan usaha Anda</h2>
        <p className="mb-6 text-sm text-slate-500">
          Gratis — mulai pantau harga bahan baku hari ini
        </p>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
          {serverError && <Alert tone="error">{serverError}</Alert>}

          <Input
            label="Nama Usaha"
            placeholder="cth: Keripik Singkong Bu Siti"
            icon={<Briefcase className="h-4 w-4" />}
            error={errors.business_name?.message}
            {...register("business_name")}
          />

          <Input
            label="Email"
            type="email"
            autoComplete="email"
            spellCheck={false}
            placeholder="nama@email.com"
            icon={<Mail className="h-4 w-4" />}
            error={errors.email?.message}
            {...register("email")}
          />

          <Input
            label="Password"
            type="password"
            autoComplete="new-password"
            placeholder="Minimal 8 karakter"
            icon={<Lock className="h-4 w-4" />}
            error={errors.password?.message}
            {...register("password")}
          />

          <div className="grid grid-cols-2 gap-3">
            <Input
              label="Kota"
              placeholder="cth: Bandung"
              icon={<MapPin className="h-4 w-4" />}
              error={errors.city?.message}
              {...register("city")}
            />
            <Input
              label="Provinsi"
              placeholder="cth: Jawa Barat"
              icon={<MapPin className="h-4 w-4" />}
              error={errors.province?.message}
              {...register("province")}
            />
          </div>

          <div className="flex items-start gap-2 py-1">
            <input
              type="checkbox"
              id="terms"
              required
              className="mt-0.5 h-4 w-4 rounded border-slate-300 text-pasok-600 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-pasok-600"
            />
            <label htmlFor="terms" className="text-sm text-slate-600">
              Saya setuju dengan{" "}
              <button
                type="button"
                className="font-medium text-pasok-600 hover:underline"
                onClick={() => alert("Lihat syarat & ketentuan di dokumentasi")}
              >
                syarat & ketentuan
              </button>
            </label>
          </div>

          <Button type="submit" loading={isSubmitting} className="w-full">
            {isSubmitting ? "Memproses…" : "Daftar Sekarang"}
          </Button>
        </form>

        <p className="mt-6 text-center text-sm text-slate-500">
          Sudah punya akun?{" "}
          <Link href="/login" className="font-semibold text-pasok-700 hover:underline">
            Masuk di sini
          </Link>
        </p>
      </div>
    </>
  );
}

