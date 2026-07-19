"use client";

import {
  Banknote,
  Bell,
  Globe,
  Handshake,
  LayoutDashboard,
  LineChart,
  LogOut,
  Package,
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
  { href: "/alerts", label: "Alerts", icon: Bell, ready: true },
];

export default function DashboardLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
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

  // Determine page title from pathname
  const pageTitle =
    pathname === "/dashboard"
      ? "Dashboard"
      : NAV.find((n) => pathname.startsWith(n.href))?.label ?? "PasokPintar";

  return (
    <div className="flex min-h-screen">
      {/* Sidebar (desktop) */}
      <aside className="fixed hidden h-full w-64 flex-col border-r border-slate-200 bg-white md:flex">
        <div className="flex h-16 items-center border-b border-slate-100 px-6">
          <Link href="/dashboard" className="flex items-center gap-2">
            <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-pasok-800">
              <Package className="h-4 w-4 text-white" aria-hidden />
            </div>
            <span className="text-lg font-bold">
              Pasok<span className="text-pasok-600">Pintar</span>
            </span>
          </Link>
        </div>
        <nav className="flex-1 space-y-1 px-4 py-6" aria-label="Navigasi utama">
          {NAV.map(({ href, label, icon: Icon, ready }) =>
            ready ? (
              <Link
                key={href}
                href={href}
                className={cn(
                  "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm",
                  pathname.startsWith(href)
                    ? "bg-pasok-50 text-pasok-700 font-semibold"
                    : "text-slate-600 hover:bg-slate-50",
                )}
              >
                <Icon className="h-5 w-5" aria-hidden />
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
                className="flex cursor-not-allowed items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-slate-400"
              >
                <Icon className="h-5 w-5" aria-hidden />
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

      {/* Main Content */}
      <div className="flex flex-1 flex-col md:ml-64">
        {/* Topbar */}
        <header className="sticky top-0 z-10 flex h-16 items-center justify-between border-b border-slate-200 bg-white px-4 md:px-8">
          <h1 className="text-lg font-bold">{pageTitle}</h1>
          <div className="flex items-center gap-4">
            <Link
              href="/alerts"
              className="relative text-slate-400 hover:text-slate-600"
              aria-label="Notifikasi"
            >
              <Bell className="h-5 w-5" aria-hidden />
              {unread > 0 && (
                <span className="absolute -right-1 -top-1 h-2 w-2 rounded-full bg-red-500" />
              )}
            </Link>
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-pasok-100 text-xs font-bold text-pasok-700">
              {user?.business_name?.slice(0, 2).toUpperCase() ??
                user?.email?.slice(0, 2).toUpperCase() ??
                "BW"}
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 md:p-8">{children}</main>
      </div>

      {/* Bottom Navigation (mobile) */}
      <nav
        className="fixed bottom-0 left-0 right-0 z-20 border-t border-slate-200 bg-white pb-safe md:hidden"
        aria-label="Navigasi mobile"
      >
        <div className="grid grid-cols-5 gap-1 px-2 py-2">
          {NAV.slice(0, 5).map(({ href, label, icon: Icon }) => (
            <Link
              key={href}
              href={href}
              className={cn(
                "flex flex-col items-center gap-1 rounded-lg px-2 py-2 text-xs",
                pathname.startsWith(href)
                  ? "text-pasok-700 font-semibold"
                  : "text-slate-500",
              )}
            >
              <Icon className="h-5 w-5" aria-hidden />
              <span className="truncate">{label.replace("Pasok", "")}</span>
            </Link>
          ))}
        </div>
      </nav>
    </div>
  );
}
