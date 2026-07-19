/* Minimal UI primitives on the PasokPintar design system.
   TODO(M2+): adopt shadcn/ui for complex components (dialog, table, toast). */
"use client";

import { Loader2 } from "lucide-react";
import { forwardRef } from "react";

export function cn(...classes: (string | false | null | undefined)[]) {
  return classes.filter(Boolean).join(" ");
}

type ButtonProps = React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "ghost";
  loading?: boolean;
};

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = "primary", loading, children, disabled, ...props }, ref) => (
    <button
      ref={ref}
      disabled={disabled || loading}
      className={cn(
        "inline-flex items-center justify-center gap-2 rounded-lg px-4 py-2.5 text-sm font-semibold transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-pasok-600 disabled:opacity-60 disabled:cursor-not-allowed",
        variant === "primary" && "bg-pasok-600 text-white hover:bg-pasok-700",
        variant === "secondary" &&
          "bg-white text-pasok-700 border border-pasok-200 hover:bg-pasok-50",
        variant === "ghost" && "text-slate-600 hover:bg-slate-100",
        className,
      )}
      {...props}
    >
      {loading && <Loader2 className="h-4 w-4 animate-spin" aria-hidden />}
      {children}
    </button>
  ),
);
Button.displayName = "Button";

type InputProps = React.InputHTMLAttributes<HTMLInputElement> & {
  label: string;
  error?: string;
  icon?: React.ReactNode;
  labelAction?: React.ReactNode;
};

export const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ label, error, icon, labelAction, id, className, ...props }, ref) => {
    const inputId = id ?? label.toLowerCase().replace(/\s+/g, "-");
    return (
      <div className="space-y-1.5">
        <div className="flex items-center justify-between">
          <label htmlFor={inputId} className="block text-sm font-medium text-slate-700">
            {label}
          </label>
          {labelAction}
        </div>
        <div className="relative">
          {icon && (
            <span className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-400">
              {icon}
            </span>
          )}
          <input
            ref={ref}
            id={inputId}
            aria-invalid={!!error}
            className={cn(
              "w-full rounded-lg border bg-white py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus-visible:outline-2 focus-visible:outline-offset-1",
              icon ? "pl-10 pr-3.5" : "px-3.5",
              error
                ? "border-red-400 focus-visible:outline-red-500"
                : "border-slate-300 focus-visible:outline-pasok-600",
              className,
            )}
            {...props}
          />
        </div>
        {error && (
          <p role="alert" className="text-xs text-red-600">
            {error}
          </p>
        )}
      </div>
    );
  },
);
Input.displayName = "Input";

export function Card({
  className,
  children,
}: Readonly<{
  className?: string;
  children?: React.ReactNode;
}>) {
  return (
    <div
      className={cn(
        "rounded-xl border border-slate-200 bg-white p-6 shadow-sm",
        className,
      )}
    >
      {children}
    </div>
  );
}

export function Alert({
  tone = "info",
  children,
}: Readonly<{
  tone?: "info" | "error" | "warning" | "success";
  children: React.ReactNode;
}>) {
  const tones = {
    info: "border-blue-200 bg-blue-50 text-blue-800",
    success: "border-emerald-200 bg-emerald-50 text-emerald-800",
    error: "border-red-200 bg-red-50 text-red-800",
    warning: "border-amber-200 bg-amber-50 text-amber-800",
  };
  const isError = tone === "error";
  return (
    <div
      role={isError ? "alert" : "status"}
      className={cn("rounded-lg border px-4 py-3 text-sm", tones[tone])}
    >
      {children}
    </div>
  );
}

export function Badge({
  variant = "teal",
  children,
  className,
}: Readonly<{
  variant?: "teal" | "amber" | "emerald" | "red" | "slate";
  children: React.ReactNode;
  className?: string;
}>) {
  const variants = {
    teal: "bg-pasok-100 text-pasok-700",
    amber: "bg-amber-100 text-amber-700",
    emerald: "bg-emerald-100 text-emerald-700",
    red: "bg-red-100 text-red-700",
    slate: "bg-slate-100 text-slate-700",
  };
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold",
        variants[variant],
        className,
      )}
    >
      {children}
    </span>
  );
}

export function Skeleton({
  className,
}: Readonly<{
  className?: string;
}>) {
  return (
    <div
      className={cn(
        "animate-pulse rounded-lg bg-slate-100 motion-reduce:animate-none",
        className,
      )}
      aria-hidden
    />
  );
}
