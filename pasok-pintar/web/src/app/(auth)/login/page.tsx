"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { Lock, Mail } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Alert, Button, Input } from "@/components/ui/primitives";
import { api, ApiError } from "@/lib/api";
import { type AuthUser, useAuthStore } from "@/stores/auth";

const schema = z.object({
  email: z.string().email("Format email tidak valid"),
  password: z.string().min(1, "Password wajib diisi"),
});
type FormValues = z.infer<typeof schema>;

interface TokenResponse {
  access_token: string;
  refresh_token: string;
  user: AuthUser;
}

export default function LoginPage() {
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
      const session = await api<TokenResponse>("/auth/login", {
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
          className="flex-1 rounded-lg bg-white py-2.5 text-center text-sm font-semibold text-slate-900 shadow-sm"
          aria-current="page"
        >
          Masuk
        </Link>
        <Link
          href="/register"
          className="flex-1 rounded-lg py-2.5 text-center text-sm font-semibold text-slate-500 transition-colors hover:text-slate-700"
        >
          Daftar
        </Link>
      </div>

      {/* Login Form */}
      <div className="fade-up fade-up-1">
        <h2 className="mb-1 text-2xl font-bold">Selamat datang kembali</h2>
        <p className="mb-6 text-sm text-slate-500">Masuk ke akun PasokPintar Anda</p>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
          {serverError && <Alert tone="error">{serverError}</Alert>}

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
            autoComplete="current-password"
            placeholder="Masukkan password"
            icon={<Lock className="h-4 w-4" />}
            labelAction={
              <button
                type="button"
                onClick={() => alert("Fitur reset password belum tersedia. Hubungi admin.")}
                className="text-xs font-medium text-pasok-600 hover:text-pasok-700"
              >
                Lupa password?
              </button>
            }
            error={errors.password?.message}
            {...register("password")}
          />

          <div className="flex items-center gap-2 py-1">
            <input
              type="checkbox"
              id="remember"
              className="h-4 w-4 rounded border-slate-300 text-pasok-600 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-pasok-600"
            />
            <label htmlFor="remember" className="text-sm text-slate-600">
              Ingat saya
            </label>
          </div>

          <Button type="submit" loading={isSubmitting} className="w-full">
            {isSubmitting ? "Memproses…" : "Masuk"}
          </Button>
        </form>

        {/* Social Login */}
        <div className="relative my-6">
          <div className="absolute inset-0 flex items-center">
            <div className="w-full border-t border-slate-200" />
          </div>
          <div className="relative flex justify-center">
            <span className="bg-white px-4 text-xs text-slate-500">atau masuk dengan</span>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-3">
          <button
            type="button"
            disabled
            className="flex items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white py-2.5 text-sm font-medium text-slate-400 cursor-not-allowed"
            title="Segera hadir"
          >
            <svg className="h-4 w-4" viewBox="0 0 24 24">
              <path
                fill="currentColor"
                d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
              />
              <path
                fill="currentColor"
                d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"
              />
              <path
                fill="currentColor"
                d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"
              />
              <path
                fill="currentColor"
                d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"
              />
            </svg>
            Google
          </button>
          <button
            type="button"
            disabled
            className="flex items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white py-2.5 text-sm font-medium text-slate-400 cursor-not-allowed"
            title="Segera hadir"
          >
            <svg className="h-4 w-4" fill="currentColor" viewBox="0 0 24 24">
              <path d="M3.516 3.516c.58-.58 1.265-.919 2.055-1.02.79-.1 1.574.103 2.353.608l11.724 7.526c.71.456 1.159.969 1.347 1.539.188.57.125 1.14-.19 1.712l-5.934 10.78c-.362.658-.814 1.108-1.357 1.35-.543.242-1.117.242-1.722 0-.605-.242-1.2-.683-1.786-1.324L3.516 17.97c-.58-.641-.897-1.297-.95-1.968-.053-.67.146-1.309.597-1.916L8.97 6.36c.451-.607.995-1.013 1.632-1.22.637-.208 1.29-.208 1.96 0 .67.208 1.322.61 1.956 1.208l9.482 8.974-1.414 1.414-9.482-8.974c-.451-.427-.856-.641-1.215-.641-.359 0-.718.214-1.077.641L5.105 14.086c-.265.393-.378.753-.339 1.08.04.326.213.606.52.838l6.49 6.717c.306.317.605.51.897.578.292.068.574.034.846-.102.272-.136.51-.385.714-.747l5.934-10.78c.153-.278.187-.532.102-.763-.085-.231-.289-.427-.612-.588L7.933 3.793c-.451-.29-.874-.387-1.269-.29-.395.097-.713.339-.954.727L.776 10.545c-.24.388-.306.79-.198 1.208.108.418.39.794.846 1.127L9.9 20.354l-1.414 1.414-8.476-7.474c-.7-.617-1.147-1.339-1.34-2.167-.193-.828-.086-1.652.322-2.474L4.926 3.338z" />
            </svg>
            WhatsApp OTP
          </button>
        </div>
      </div>
    </>
  );
}

