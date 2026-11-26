import type { ButtonHTMLAttributes, ReactNode } from 'react'
import DecryptText from '../fx/DecryptText'

type Variant = 'primary' | 'secondary' | 'danger'

const VARIANTS: Record<Variant, string> = {
  primary: 'btn-primary',
  secondary:
    'border border-line-strong bg-white/[0.03] text-ink backdrop-blur hover:border-neon/60 hover:bg-neon/10 hover:text-white hover:shadow-[0_0_24px_-6px_rgba(45,226,255,0.55)] disabled:border-line disabled:bg-transparent disabled:text-ink-faint disabled:shadow-none',
  danger:
    'border border-err/40 bg-err/10 text-[#ffc2cd] hover:border-err/80 hover:bg-err/20 hover:shadow-[0_0_24px_-6px_rgba(255,84,112,0.6)] disabled:opacity-50',
}

export function Button({
  variant = 'primary',
  busy = false,
  className = '',
  children,
  disabled,
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: Variant; busy?: boolean }) {
  return (
    <button
      className={`relative inline-flex items-center justify-center gap-2 rounded-lg px-5 py-2.5 text-sm font-semibold transition-all duration-300 focus:outline-none focus-visible:ring-2 focus-visible:ring-neon focus-visible:ring-offset-2 focus-visible:ring-offset-void active:scale-[0.97] disabled:cursor-not-allowed ${VARIANTS[variant]} ${className}`}
      disabled={disabled || busy}
      aria-busy={busy || undefined}
      {...props}
    >
      {busy && <Spinner />}
      {children}
    </button>
  )
}

/** A loading indicator: two counter-rotating arcs. */
export function Spinner() {
  return (
    <span className="relative inline-block h-4 w-4 shrink-0" role="status" aria-label="Loading">
      <span className="absolute inset-0 animate-spin rounded-full border-2 border-current border-r-transparent border-b-transparent" />
      <span className="absolute inset-[3px] animate-spin rounded-full border border-current border-l-transparent border-t-transparent opacity-60 [animation-direction:reverse] [animation-duration:0.6s]" />
    </span>
  )
}

export function Card({ children, className = '' }: { children: ReactNode; className?: string }) {
  return <div className={`surface p-6 ${className}`}>{children}</div>
}

/**
 * A page heading: an optional system label above ("// 02 · calibrate"), the
 * title decoding itself from glyphs, and a subtitle.
 */
export function PageTitle({ title, subtitle, kicker }: { title: string; subtitle?: string; kicker?: string }) {
  return (
    <div className="mb-9">
      {kicker && (
        <p className="hud-label mb-4 flex items-center gap-3" aria-hidden>
          <span className="h-px w-10 bg-gradient-to-r from-transparent to-neon" />
          {kicker}
          <span className="h-1 w-1 animate-blink bg-neon" />
        </p>
      )}
      <h1 className="font-display text-3xl font-semibold leading-[1.08] tracking-tight text-ink sm:text-5xl">
        <DecryptText text={title} className="text-brand" />
      </h1>
      {subtitle && <p className="mt-4 max-w-2xl text-base leading-relaxed text-ink-dim sm:text-lg">{subtitle}</p>}
    </div>
  )
}

export function Field({
  id,
  label,
  hint,
  error,
  children,
}: {
  id: string
  label: string
  hint?: string
  error?: string
  children: ReactNode
}) {
  return (
    <div className="space-y-1.5">
      <label htmlFor={id} className="flex items-center gap-2 text-sm font-medium text-ink-soft">
        <span aria-hidden className="h-1 w-1 rotate-45 bg-neon" />
        {label}
      </label>
      {children}
      {hint && !error && <p className="text-xs text-ink-faint">{hint}</p>}
      {error && (
        <p className="text-xs font-medium text-err" role="alert">
          {error}
        </p>
      )}
    </div>
  )
}

export function Alert({
  kind = 'error',
  title,
  children,
  action,
}: {
  kind?: 'error' | 'info' | 'warning'
  title?: string
  children: ReactNode
  action?: ReactNode
}) {
  const styles = {
    error: { box: 'border-err/35 bg-err/[0.07] text-[#ffd0d8]', bar: 'bg-err shadow-[0_0_12px_#ff5470]' },
    warning: { box: 'border-warn/35 bg-warn/[0.07] text-[#ffe5bd]', bar: 'bg-warn shadow-[0_0_12px_#ffbe55]' },
    info: { box: 'border-neon/30 bg-neon/[0.06] text-[#cdf6ff]', bar: 'bg-neon shadow-[0_0_12px_#2de2ff]' },
  }[kind]
  return (
    <div
      className={`relative overflow-hidden rounded-xl border py-3 pl-5 pr-4 text-sm backdrop-blur-md ${styles.box}`}
      role={kind === 'error' ? 'alert' : 'status'}
    >
      <span aria-hidden className={`absolute inset-y-0 left-0 w-[3px] ${styles.bar}`} />
      {title && <p className="font-semibold text-white">{title}</p>}
      <div className={title ? 'mt-1 opacity-90' : ''}>{children}</div>
      {action && <div className="mt-3">{action}</div>}
    </div>
  )
}

export function Badge({ children, tone = 'slate' }: { children: ReactNode; tone?: 'slate' | 'violet' | 'green' | 'amber' }) {
  const tones = {
    slate: 'border-line-strong bg-white/[0.04] text-ink-soft before:bg-ink-dim',
    violet: 'border-neon/35 bg-neon/[0.08] text-[#bff4ff] before:bg-neon before:shadow-[0_0_6px_#2de2ff]',
    green: 'border-ok/35 bg-ok/[0.08] text-[#c4ffe6] before:bg-ok before:shadow-[0_0_6px_#3dffb0]',
    amber: 'border-warn/35 bg-warn/[0.08] text-[#ffe3b3] before:bg-warn before:shadow-[0_0_6px_#ffbe55]',
  }
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-md border px-2 py-0.5 font-mono text-[0.7rem] font-medium tracking-wide before:h-1 before:w-1 before:rounded-full before:content-[''] ${tones[tone]}`}
    >
      {children}
    </span>
  )
}
