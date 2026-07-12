"use client";

import {
  Banknote,
  Bell,
  Globe,
  Handshake,
  LayoutDashboard,
  LineChart,
  LogOut,
  Target,
} from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";

import { cn } from "@/components/ui/primitives";
import { useAlertSummary } from "@/lib/queries/siaga";
import { useAuthStore } from "@/stores/auth";

const NAV = [
  { href: "/dashboard", label: "Ringkasan", icon: LayoutDashboard, ready: true },
  { href: "/radar", label: "PasokRadar", icon: LineChart, ready: true },
  { href: "/mitra", label: "PasokMitra", icon: Handshake, ready: true },
  { href: "/target", label: "PasokTarget", icon: Target, ready: true },
  { href: "/modal", label: "PasokModal", icon: Banknote, ready: true },
  { href: "/ekspor", label: "Kesiapan Ekspor", icon: Globe, ready: true },
  { href: "/alerts", label: "PasokSiaga", icon: Bell, ready: true },
];

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const router = useRouter();
  const pathname = usePathname();
  const { accessToken, user, hasHydrated, clear } = useAuthStore();
  const summary = useAlertSummary(hasHydrated && !!accessToken);
  const unread = summary.data?.unread ?? 0;

  useEffect(() => {
    if (hasHydrated && !accessToken) router.replace("/login");
  }, [hasHydrated, accessToken, router]);

  if (!hasHydrated || !accessToken) {
    return (
      <div className="flex min-h-screen items-center justify-center text-sm text-slate-400">
        Memuat…
      </div>
    );
  }

  return (
    <div className="flex min-h-screen">
      <aside className="hidden w-64 shrink-0 flex-col border-r border-slate-200 bg-white md:flex">
        <div className="px-6 py-5">
          <Link href="/dashboard" className="text-xl font-extrabold text-pasok-700">
            PasokPintar
          </Link>
        </div>
        <nav className="flex-1 space-y-1 px-3" aria-label="Navigasi utama">
          {NAV.map(({ href, label, icon: Icon, ready }) =>
            ready ? (
              <Link
                key={href}
                href={href}
                className={cn(
                  "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium",
                  pathname.startsWith(href)
                    ? "bg-pasok-50 text-pasok-800"
                    : "text-slate-600 hover:bg-slate-100",
                )}
              >
                <Icon className="h-4.5 w-4.5" aria-hidden />
                {label}
                {href === "/alerts" && unread > 0 && (
                  <span
                    className="ml-auto flex h-5 min-w-5 items-center justify-center rounded-full bg-red-500 px-1.5 text-xs font-bold text-white"
                    aria-label={`${unread} notifikasi belum dibaca`}
                  >
                    {unread > 99 ? "99+" : unread}
                  </span>
                )}
              </Link>
            ) : (
              <div
                key={href}
                aria-disabled
                title="Dalam pengembangan"
                className="flex cursor-not-allowed items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium text-slate-400"
              >
                <Icon className="h-4.5 w-4.5" aria-hidden />
                {label}
                <span className="ml-auto rounded-full bg-amber-100 px-2 py-0.5 text-[10px] font-semibold text-amber-700">
                  Segera
                </span>
              </div>
            ),
          )}
        </nav>
        <div className="border-t border-slate-200 p-4">
          <p className="truncate text-sm font-semibold text-slate-700">
            {user?.business_name ?? user?.email}
          </p>
          <p className="truncate text-xs text-slate-500">{user?.email}</p>
          <button
            onClick={() => {
              clear();
              router.replace("/login");
            }}
            className="mt-3 flex items-center gap-2 text-sm font-medium text-slate-500 hover:text-red-600"
          >
            <LogOut className="h-4 w-4" aria-hidden /> Keluar
          </button>
        </div>
      </aside>
      <main className="flex-1 px-4 py-6 md:px-8">{children}</main>
    </div>
  );
}
