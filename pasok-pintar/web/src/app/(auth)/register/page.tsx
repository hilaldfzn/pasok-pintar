"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Alert, Button, Card, Input } from "@/components/ui/primitives";
import { api, ApiError } from "@/lib/api";
import { type AuthUser, useAuthStore } from "@/stores/auth";

const schema = z.object({
  business_name: z.string().min(2, "Nama usaha minimal 2 karakter"),
  email: z.string().email("Format email tidak valid"),
  password: z.string().min(8, "Kata sandi minimal 8 karakter"),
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
        err instanceof ApiError ? err.message : "Tidak dapat terhubung ke server",
      );
    }
  };

  return (
    <main className="flex min-h-screen items-center justify-center px-4 py-10">
      <Card className="w-full max-w-md fade-up">
        <div className="mb-6 text-center">
          <p className="text-2xl font-extrabold text-pasok-700">PasokPintar</p>
          <h1 className="mt-2 text-lg font-semibold text-slate-800">
            Daftarkan usaha Anda
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Gratis — mulai pantau harga bahan baku hari ini.
          </p>
        </div>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
          {serverError && <Alert tone="error">{serverError}</Alert>}
          <Input
            label="Nama usaha"
            placeholder="cth: Keripik Singkong Bu Siti"
            error={errors.business_name?.message}
            {...register("business_name")}
          />
          <Input
            label="Email"
            type="email"
            autoComplete="email"
            placeholder="nama@usaha.id"
            error={errors.email?.message}
            {...register("email")}
          />
          <Input
            label="Kata sandi"
            type="password"
            autoComplete="new-password"
            placeholder="Minimal 8 karakter"
            error={errors.password?.message}
            {...register("password")}
          />
          <div className="grid grid-cols-2 gap-3">
            <Input label="Kota" placeholder="cth: Bandung" {...register("city")} />
            <Input
              label="Provinsi"
              placeholder="cth: Jawa Barat"
              {...register("province")}
            />
          </div>
          <Button type="submit" loading={isSubmitting} className="w-full">
            Daftar
          </Button>
        </form>
        <p className="mt-6 text-center text-sm text-slate-500">
          Sudah punya akun?{" "}
          <Link href="/login" className="font-semibold text-pasok-700 hover:underline">
            Masuk
          </Link>
        </p>
      </Card>
    </main>
  );
}
