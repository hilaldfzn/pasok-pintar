import type { NextConfig } from "next";

const isDev = process.env.NODE_ENV === "development";

/**
 * Origin the browser is allowed to call (TanStack Query → FastAPI). Derived
 * from the same env var the client uses so CSP never drifts from the real API.
 */
function apiOrigin(): string {
  const url = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";
  try {
    return new URL(url).origin;
  } catch {
    return "http://localhost:8000";
  }
}

/**
 * Non-nonce CSP per Next.js docs (guides/content-security-policy §"Without
 * Nonces") — keeps every route statically rendered. 'unsafe-inline' is required
 * for Next's hydration bootstrap and the inline styles Tailwind/Recharts emit;
 * tightening to nonces would force all pages to dynamic rendering. Follow-up
 * (M8+): nonce or SRI-hash CSP once a live deploy exists to verify against.
 */
const csp = [
  "default-src 'self'",
  `script-src 'self' 'unsafe-inline'${isDev ? " 'unsafe-eval'" : ""}`,
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' blob: data:",
  "font-src 'self'",
  `connect-src 'self' ${apiOrigin()}${isDev ? " ws:" : ""}`,
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "frame-ancestors 'none'",
  // an http://localhost API in dev would break under a forced https upgrade
  ...(isDev ? [] : ["upgrade-insecure-requests"]),
].join("; ");

const securityHeaders = [
  { key: "Content-Security-Policy", value: csp },
  { key: "Strict-Transport-Security", value: "max-age=63072000; includeSubDomains; preload" },
  { key: "X-Frame-Options", value: "DENY" },
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
  { key: "X-DNS-Prefetch-Control", value: "on" },
];

const nextConfig: NextConfig = {
  poweredByHeader: false, // don't advertise the stack
  async headers() {
    return [{ source: "/(.*)", headers: securityHeaders }];
  },
};

export default nextConfig;
