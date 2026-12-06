"use client";

import Link from "next/link";
import { forwardRef, useId, useRef, type ButtonHTMLAttributes, type KeyboardEvent, type ReactNode } from "react";
import type { ApiError } from "@/lib/api";
import type { StatusLabel, Tone } from "@/lib/labels";

export function cx(...parts: (string | false | null | undefined)[]): string {
  return parts.filter(Boolean).join(" ");
}

const TONE_CLASS: Record<Tone, string> = {
  success: "bg-success-soft text-success border-success/30",
  danger: "bg-danger-soft text-danger border-danger/30",
  warning: "bg-warning-soft text-warning border-warning/30",
  info: "bg-info-soft text-info border-info/30",
  neutral: "bg-surface-2 text-muted border-border",
};

export function Badge({
  tone = "neutral",
  children,
  className,
  ...rest
}: { tone?: Tone; children: ReactNode; className?: string } & React.HTMLAttributes<HTMLSpanElement>) {
  return (
    <span
      className={cx(
        "inline-flex items-center gap-1 whitespace-nowrap rounded border px-1.5 py-px text-xs font-medium leading-5",
        TONE_CLASS[tone],
        className,
      )}
      {...rest}
    >
      {children}
    </span>
  );
}

const TONE_MARK: Record<Tone, string> = {
  success: "●",
  danger: "✕",
  warning: "!",
  info: "○",
  neutral: "–",
};

/** 상태 라벨. 색과 함께 기호·텍스트를 항상 표시한다. */
export function StatusBadge({ status, className, ...rest }: { status: StatusLabel; className?: string } & React.HTMLAttributes<HTMLSpanElement>) {
  return (
    <Badge tone={status.tone} className={className} {...rest}>
      <span aria-hidden="true" className="text-[10px] leading-none">
        {TONE_MARK[status.tone]}
      </span>
      {status.label}
    </Badge>
  );
}

export function PendingBadge({ className }: { className?: string }) {
  return (
    <Badge tone="neutral" className={className} data-testid="pending-badge">
      준비 중
    </Badge>
  );
}

type ButtonVariant = "primary" | "secondary" | "ghost" | "danger";
const BUTTON_CLASS: Record<ButtonVariant, string> = {
  primary: "bg-accent text-accent-fg border-accent hover:opacity-90",
  secondary: "bg-surface text-fg border-border-strong hover:bg-surface-2",
  ghost: "bg-transparent text-fg border-transparent hover:bg-surface-2",
  danger: "bg-surface text-danger border-danger/50 hover:bg-danger-soft",
};

export const Button = forwardRef<
  HTMLButtonElement,
  ButtonHTMLAttributes<HTMLButtonElement> & { variant?: ButtonVariant; size?: "sm" | "md"; busy?: boolean }
>(function Button({ variant = "secondary", size = "md", busy, className, children, disabled, type, ...rest }, ref) {
  return (
    <button
      ref={ref}
      type={type ?? "button"}
      disabled={disabled || busy}
      aria-busy={busy || undefined}
      className={cx(
        "inline-flex items-center justify-center gap-1.5 rounded-md border font-medium transition-colors disabled:cursor-not-allowed disabled:opacity-50",
        size === "sm" ? "h-7 px-2.5 text-[13px]" : "h-9 px-3.5 text-sm",
        BUTTON_CLASS[variant],
        className,
      )}
      {...rest}
    >
      {busy ? <Spinner small /> : null}
      {children}
    </button>
  );
});

export function Spinner({ small }: { small?: boolean }) {
  return (
    <span
      aria-hidden="true"
      className={cx(
        "inline-block animate-spin rounded-full border-2 border-current border-r-transparent",
        small ? "h-3 w-3" : "h-4 w-4",
      )}
    />
  );
}

export function Loading({ label = "불러오는 중" }: { label?: string }) {
  return (
    <div role="status" className="flex items-center gap-2 py-8 text-sm text-muted">
      <Spinner />
      {label}
    </div>
  );
}

export function ErrorBox({ error, title, onRetry }: { error: ApiError | Error | string; title?: string; onRetry?: () => void }) {
  const message = typeof error === "string" ? error : error.message;
  const code = typeof error === "object" && "code" in error ? (error as ApiError).code : null;
  return (
    <div role="alert" className="my-3 rounded-md border border-danger/40 bg-danger-soft px-4 py-3 text-sm text-danger" data-testid="error-box">
      <p className="font-semibold">{title ?? "오류가 발생했다"}</p>
      <p className="mt-1 whitespace-pre-wrap text-fg">{message}</p>
      {code ? <p className="mt-1 font-mono text-xs text-muted">코드: {code}</p> : null}
      {onRetry ? (
        <Button size="sm" className="mt-2" onClick={onRetry}>
          다시 시도
        </Button>
      ) : null}
    </div>
  );
}

export function Notice({ tone = "info", title, children }: { tone?: Tone; title?: string; children?: ReactNode }) {
  const toneClass =
    tone === "warning"
      ? "border-warning/40 bg-warning-soft"
      : tone === "danger"
        ? "border-danger/40 bg-danger-soft"
        : tone === "success"
          ? "border-success/40 bg-success-soft"
          : "border-border bg-surface-2";
  return (
    <div className={cx("my-3 rounded-md border px-4 py-3 text-sm", toneClass)} role={tone === "warning" || tone === "danger" ? "alert" : undefined}>
      {title ? <p className="font-semibold">{title}</p> : null}
      {children ? <div className={cx(title && "mt-1", "text-fg")}>{children}</div> : null}
    </div>
  );
}

export function EmptyState({ children }: { children: ReactNode }) {
  return <p className="rounded-md border border-dashed border-border px-4 py-6 text-center text-sm text-muted">{children}</p>;
}

export function ProgressBar({ value, max, label }: { value: number; max: number; label: string }) {
  const pct = max > 0 ? Math.min(100, Math.round((value / max) * 100)) : 0;
  return (
    <div className="flex items-center gap-2">
      <div
        role="progressbar"
        aria-label={label}
        aria-valuemin={0}
        aria-valuemax={max}
        aria-valuenow={value}
        className="h-1.5 flex-1 overflow-hidden rounded-full bg-surface-2"
      >
        <div className="h-full rounded-full bg-accent" style={{ width: `${pct}%` }} />
      </div>
      <span className="w-14 shrink-0 text-right font-mono text-xs text-muted">
        {value}/{max}
      </span>
    </div>
  );
}

export function PageHeader({ eyebrow, title, children }: { eyebrow?: ReactNode; title: ReactNode; children?: ReactNode }) {
  return (
    <header className="mb-6">
      {eyebrow ? <div className="mb-1 text-sm text-muted">{eyebrow}</div> : null}
      <h1 className="text-2xl font-bold tracking-tight">{title}</h1>
      {children ? <div className="mt-2 text-muted">{children}</div> : null}
    </header>
  );
}

export function Section({ title, children, actions, id, className }: { title: ReactNode; children: ReactNode; actions?: ReactNode; id?: string; className?: string }) {
  return (
    <section className={cx("mb-8", className)} aria-labelledby={id ? `${id}-title` : undefined}>
      <div className="mb-3 flex items-baseline justify-between gap-3 border-b border-border pb-1.5">
        <h2 id={id ? `${id}-title` : undefined} className="text-base font-semibold">
          {title}
        </h2>
        {actions}
      </div>
      {children}
    </section>
  );
}

/** 가용 여부에 따라 링크 또는 "준비 중" 표시를 그린다. */
export function ContentLink({ href, available, children, className, ...rest }: { href: string; available: boolean; children: ReactNode; className?: string } & Omit<React.AnchorHTMLAttributes<HTMLAnchorElement>, "href">) {
  if (!available) {
    return (
      <span className={cx("inline-flex items-center gap-1.5 text-muted", className)}>
        <span>{children}</span>
        <PendingBadge />
      </span>
    );
  }
  return (
    <Link href={href} className={cx("text-accent hover:underline", className)} {...rest}>
      {children}
    </Link>
  );
}

export type TabDef = { id: string; label: ReactNode; disabled?: boolean; testId?: string };

/** WAI-ARIA 탭 목록. 좌우 화살표, Home/End로 이동한다. */
export function Tabs({ tabs, active, onChange, label, className, size = "md" }: { tabs: TabDef[]; active: string; onChange: (id: string) => void; label: string; className?: string; size?: "sm" | "md" }) {
  const baseId = useId();
  const refs = useRef<(HTMLButtonElement | null)[]>([]);
  const onKey = (e: KeyboardEvent<HTMLButtonElement>, idx: number) => {
    const enabled = tabs.map((t, i) => (t.disabled ? -1 : i)).filter((i) => i >= 0);
    const pos = enabled.indexOf(idx);
    let next: number | null = null;
    if (e.key === "ArrowRight") next = enabled[(pos + 1) % enabled.length];
    else if (e.key === "ArrowLeft") next = enabled[(pos - 1 + enabled.length) % enabled.length];
    else if (e.key === "Home") next = enabled[0];
    else if (e.key === "End") next = enabled[enabled.length - 1];
    if (next !== null && next !== undefined) {
      e.preventDefault();
      onChange(tabs[next].id);
      refs.current[next]?.focus();
    }
  };
  return (
    <div role="tablist" aria-label={label} className={cx("flex gap-0.5 overflow-x-auto border-b border-border", className)}>
      {tabs.map((t, i) => {
        const selected = t.id === active;
        return (
          <button
            key={t.id}
            ref={(el) => {
              refs.current[i] = el;
            }}
            id={`${baseId}-tab-${t.id}`}
            role="tab"
            type="button"
            aria-selected={selected}
            tabIndex={selected ? 0 : -1}
            disabled={t.disabled}
            data-testid={t.testId}
            onClick={() => onChange(t.id)}
            onKeyDown={(e) => onKey(e, i)}
            className={cx(
              "-mb-px whitespace-nowrap border-b-2 font-medium transition-colors disabled:opacity-40",
              size === "sm" ? "px-2.5 py-1.5 text-[13px]" : "px-3 py-2 text-sm",
              selected ? "border-accent text-fg" : "border-transparent text-muted hover:text-fg",
            )}
          >
            {t.label}
          </button>
        );
      })}
    </div>
  );
}

export function TabPanel({ children, className, label }: { children: ReactNode; className?: string; label?: string }) {
  return (
    <div role="tabpanel" aria-label={label} className={className}>
      {children}
    </div>
  );
}

export function KeyValue({ items }: { items: [ReactNode, ReactNode][] }) {
  return (
    <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm">
      {items.map(([k, v], i) => (
        <div key={i} className="contents">
          <dt className="text-muted">{k}</dt>
          <dd className="min-w-0">{v}</dd>
        </div>
      ))}
    </dl>
  );
}
