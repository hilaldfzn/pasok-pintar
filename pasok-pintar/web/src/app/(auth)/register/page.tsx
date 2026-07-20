"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { Building2, Lock, Mail, Phone, Store, Truck, User } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Alert, Button, Input, cn } from "@/components/ui/primitives";
import { api, ApiError } from "@/lib/api";
import { type AuthUser, useAuthStore } from "@/stores/auth";

const schema = z.object({
  role: z.enum(["umkm", "supplier"]),
  full_name: z.string().min(2, "Nama lengkap minimal 2 karakter"),
  phone: z.string().min(10, "Nomor telepon minimal 10 digit"),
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
    watch,
    formState: { errors, isSubmitting },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { role: "umkm" },
  });

  const selectedRole = watch("role");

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
        <h2 className="mb-1 text-2xl font-bold">Buat akun baru</h2>
        <p className="mb-6 text-sm text-slate-500">
          Daftarkan bisnis Anda di PasokPintar
        </p>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
          {serverError && <Alert tone="error">{serverError}</Alert>}

          {/* Role Selector */}
          <div className="grid grid-cols-2 gap-3">
            <label className="cursor-pointer">
              <input type="radio" value="umkm" {...register("role")} className="peer hidden" />
              <div className={cn(
                "rounded-xl border-2 p-4 text-center transition-all",
                selectedRole === "umkm"
                  ? "border-pasok-500 bg-pasok-50"
                  : "border-slate-200 bg-white hover:border-slate-300"
              )}>
                <div className={cn(
                  "mx-auto mb-2 flex h-10 w-10 items-center justify-center rounded-lg",
                  selectedRole === "umkm" ? "bg-pasok-100" : "bg-slate-100"
                )}>
                  <Store className={cn("h-5 w-5", selectedRole === "umkm" ? "text-pasok-600" : "text-slate-500")} aria-hidden />
                </div>
                <p className="text-sm font-semibold">Pelaku UMKM</p>
                <p className="mt-0.5 text-xs text-slate-500">Cari bahan baku & analisis</p>
              </div>
            </label>
            <label className="cursor-pointer">
              <input type="radio" value="supplier" {...register("role")} className="peer hidden" />
              <div className={cn(
                "rounded-xl border-2 p-4 text-center transition-all",
                selectedRole === "supplier"
                  ? "border-pasok-500 bg-pasok-50"
                  : "border-slate-200 bg-white hover:border-slate-300"
              )}>
                <div className={cn(
                  "mx-auto mb-2 flex h-10 w-10 items-center justify-center rounded-lg",
                  selectedRole === "supplier" ? "bg-amber-100" : "bg-slate-100"
                )}>
                  <Truck className={cn("h-5 w-5", selectedRole === "supplier" ? "text-amber-600" : "text-slate-500")} aria-hidden />
                </div>
                <p className="text-sm font-semibold">Supplier</p>
                <p className="mt-0.5 text-xs text-slate-500">Jual bahan baku ke UMKM</p>
              </div>
            </label>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <Input
              label="Nama Lengkap"
              placeholder="Budi Wijaya"
              error={errors.full_name?.message}
              {...register("full_name")}
            />
            <Input
              label="No. Telepon"
              type="tel"
              placeholder="08123456789"
              error={errors.phone?.message}
              {...register("phone")}
            />
          </div>

          <Input
            label="Nama Usaha"
            placeholder="CV Rotan Indah Cirebon"
            icon={<Building2 className="h-4 w-4" />}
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
            placeholder="Min. 8 karakter"
            icon={<Lock className="h-4 w-4" />}
            error={errors.password?.message}
            {...register("password")}
          />

          <div className="flex items-start gap-2 py-1">
            <input
              type="checkbox"
              id="terms"
              required
              className="mt-0.5 h-4 w-4 rounded border-slate-300 text-pasok-600 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-pasok-600"
            />
            <label htmlFor="terms" className="text-xs text-slate-500">
              Saya setuju dengan{" "}
              <span className="font-medium text-pasok-600">Syarat & Ketentuan</span> dan{" "}
              <span className="font-medium text-pasok-600">Kebijakan Privasi</span>
            </label>
          </div>

          <Button type="submit" loading={isSubmitting} className="w-full">
            {isSubmitting ? "Memproses…" : "Daftar Sekarang"}
          </Button>
        </form>
      </div>
    </>
  );
}

