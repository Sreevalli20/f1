import { cva } from 'class-variance-authority'
import { AlertTriangle, Inbox, Loader2, RefreshCw, SearchX } from 'lucide-react'
import type { ReactNode } from 'react'
import { cx } from '../lib/utils'

export function Card({ children, className }: { children: ReactNode; className?: string }) {
  return <section className={cx('glass-card p-5', className)}>{children}</section>
}

export function PageHeader({
  eyebrow,
  title,
  subtitle,
  actions,
}: {
  eyebrow: string
  title: string
  subtitle?: string
  actions?: ReactNode
}) {
  return (
    <div className="mb-6 flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
      <div>
        <div className="mb-2 flex items-center gap-3">
          <span className="h-2 w-10 rounded-full bg-pit-accent" />
          <span className="text-xs font-bold uppercase tracking-[0.32em] text-pit-muted">{eyebrow}</span>
        </div>
        <h1 className="font-display text-4xl font-bold tracking-tight text-white md:text-5xl">{title}</h1>
        {subtitle && <p className="mt-2 max-w-3xl text-sm text-pit-muted">{subtitle}</p>}
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2">{actions}</div>}
    </div>
  )
}

export function KpiCard({
  label,
  value,
  hint,
  accent = false,
}: {
  label: string
  value: ReactNode
  hint?: string
  accent?: boolean
}) {
  return (
    <div className="glass-card relative overflow-hidden p-4">
      <div className="absolute inset-x-0 top-0 h-1 bg-gradient-to-r from-pit-accent to-transparent" />
      <div className="text-[11px] font-semibold uppercase tracking-[0.18em] text-pit-muted">{label}</div>
      <div className={cx('font-display mt-2 text-3xl font-bold', accent ? 'text-pit-accent' : 'text-white')}>
        {value}
      </div>
      {hint && <div className="mt-1 text-xs text-pit-muted">{hint}</div>}
    </div>
  )
}

export function Badge({ children, tone = 'muted' }: { children: ReactNode; tone?: 'muted' | 'red' | 'green' | 'blue' | 'yellow' }) {
  const tones = {
    muted: 'border-pit-border bg-white/5 text-pit-muted',
    red: 'border-pit-accent/50 bg-pit-accent/10 text-red-200',
    green: 'border-emerald-500/40 bg-emerald-500/10 text-emerald-200',
    blue: 'border-sky-500/40 bg-sky-500/10 text-sky-200',
    yellow: 'border-amber-400/40 bg-amber-400/10 text-amber-100',
  }
  return <span className={cx('inline-flex items-center rounded-full border px-2.5 py-1 text-[11px] font-semibold uppercase tracking-wide', tones[tone])}>{children}</span>
}

const buttonVariants = cva(
  'inline-flex items-center justify-center gap-2 rounded-lg px-3.5 py-2 text-sm font-semibold transition disabled:cursor-not-allowed disabled:opacity-50',
  {
    variants: {
      variant: {
        primary: 'bg-pit-accent text-white hover:bg-red-700',
        secondary: 'border border-pit-border bg-white/5 text-pit-text hover:bg-white/10',
        ghost: 'text-pit-muted hover:bg-white/5 hover:text-white',
      },
    },
    defaultVariants: { variant: 'secondary' },
  },
)

export function Button({
  children,
  onClick,
  variant = 'secondary',
  className,
  disabled,
}: {
  children: ReactNode
  onClick?: () => void
  variant?: 'primary' | 'secondary' | 'ghost'
  className?: string
  disabled?: boolean
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      className={cx(buttonVariants({ variant }), className)}
    >
      {children}
    </button>
  )
}

export function Input(props: React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      {...props}
      className={cx('w-full rounded-lg border border-pit-border bg-pit-surface px-3 py-2 text-sm text-white outline-none transition placeholder:text-pit-muted/70 focus:border-pit-accent/70 focus:ring-2 focus:ring-pit-accent/20', props.className)}
    />
  )
}

export function Select(props: React.SelectHTMLAttributes<HTMLSelectElement>) {
  return (
    <select
      {...props}
      className={cx('w-full rounded-lg border border-pit-border bg-pit-surface px-3 py-2 text-sm text-white outline-none transition focus:border-pit-accent/70 focus:ring-2 focus:ring-pit-accent/20', props.className)}
    />
  )
}

export function LoadingState({ label = 'Loading verified data' }: { label?: string }) {
  return (
    <div className="glass-card flex min-h-[220px] items-center justify-center gap-3 p-8 text-pit-muted">
      <Loader2 className="h-5 w-5 animate-spin text-pit-accent" />
      <span className="text-sm font-medium">{label}…</span>
    </div>
  )
}

export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="glass-card flex min-h-[220px] flex-col items-center justify-center gap-4 p-8 text-center">
      <div className="rounded-2xl bg-pit-accent/10 p-4 text-pit-accent">
        <AlertTriangle className="h-7 w-7" />
      </div>
      <div>
        <div className="font-display text-xl font-bold text-white">Data unavailable</div>
        <p className="mt-1 max-w-xl text-sm text-pit-muted">{message}</p>
      </div>
      {onRetry && <Button onClick={onRetry}><RefreshCw className="h-4 w-4" /> Retry</Button>}
    </div>
  )
}

export function EmptyState({ title = 'No records found', message = 'The database returned no rows for this selection.' }: { title?: string; message?: string }) {
  return (
    <div className="glass-card flex min-h-[180px] flex-col items-center justify-center gap-3 p-8 text-center">
      <SearchX className="h-7 w-7 text-pit-muted" />
      <div className="font-display text-lg font-bold text-white">{title}</div>
      <p className="max-w-md text-sm text-pit-muted">{message}</p>
      <Inbox className="hidden" />
    </div>
  )
}
