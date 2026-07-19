/* Indonesian number and date formatting — shared across dashboard, radar, mitra, target, alerts.
   DESIGN.md: Rp 1.250.000, +12,5%, 15 Mar 2026, 14:30 WIB, mono font on prices. */

const IDR = new Intl.NumberFormat("id-ID", {
  style: "currency",
  currency: "IDR",
  minimumFractionDigits: 0,
  maximumFractionDigits: 0,
});

const PCT = new Intl.NumberFormat("id-ID", {
  style: "percent",
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
  signDisplay: "exceptZero",
});

const NUM = new Intl.NumberFormat("id-ID", {
  minimumFractionDigits: 0,
  maximumFractionDigits: 2,
});

const DATE_LONG = new Intl.DateTimeFormat("id-ID", {
  day: "numeric",
  month: "short",
  year: "numeric",
});

const DATE_SHORT = new Intl.DateTimeFormat("id-ID", {
  day: "numeric",
  month: "short",
});

const TIME = new Intl.DateTimeFormat("id-ID", {
  hour: "2-digit",
  minute: "2-digit",
  timeZone: "Asia/Jakarta",
});

/** Rp 12.500 (no decimal, Indonesian thousand separator) */
export function formatRupiah(value: number): string {
  return IDR.format(value);
}

/** +12,5% or -3,2% (always signed except zero, 1 decimal, Indonesian comma) */
export function formatPercent(value: number): string {
  return PCT.format(value / 100);
}

/** 1.250 or 0,5 (Indonesian formatting, up to 2 decimals) */
export function formatNumber(value: number): string {
  return NUM.format(value);
}

/** 15 Mar 2026 */
export function formatDate(date: Date | string): string {
  return DATE_LONG.format(typeof date === "string" ? new Date(date) : date);
}

/** 15 Mar (no year) */
export function formatDateShort(date: Date | string): string {
  return DATE_SHORT.format(typeof date === "string" ? new Date(date) : date);
}

/** 14:30 WIB */
export function formatTime(date: Date | string): string {
  return TIME.format(typeof date === "string" ? new Date(date) : date) + " WIB";
}

/** Relative: "2 jam lalu", "5 hari lalu", "1 minggu lalu" */
export function formatRelative(date: Date | string): string {
  const ms = Date.now() - (typeof date === "string" ? new Date(date) : date).getTime();
  const sec = Math.floor(ms / 1000);
  const min = Math.floor(sec / 60);
  const hr = Math.floor(min / 60);
  const day = Math.floor(hr / 24);
  const week = Math.floor(day / 7);

  if (week > 0) return `${week} minggu lalu`;
  if (day > 0) return `${day} hari lalu`;
  if (hr > 0) return `${hr} jam lalu`;
  if (min > 0) return `${min} menit lalu`;
  return "Baru saja";
}
