import { Link } from 'react-router'
import { api } from '../api/client'
import type { SessionState, SessionView } from '../api/types'
import { Alert, Badge, Button, PageTitle } from '../components/ui'
import { STATE_LABELS, styleLabel } from '../lib/labels'
import { pathForSession } from '../lib/sessionRoutes'
import { ctaClass, ghostClass } from '../lib/styles'
import { useLoad } from '../lib/useLoad'

const ACTIONS: Record<SessionState, string> = {
  PREPARING: 'Continue setup',
  CONFIGURING: 'Continue setup',
  READY: 'Start',
  IN_PROGRESS: 'Resume',
  PAUSED: 'Resume',
  EVALUATING: 'Resume',
  COMPLETED: 'View report',
}

const TONES: Record<SessionState, 'slate' | 'violet' | 'green' | 'amber'> = {
  PREPARING: 'slate',
  CONFIGURING: 'slate',
  READY: 'violet',
  IN_PROGRESS: 'violet',
  PAUSED: 'amber',
  EVALUATING: 'amber',
  COMPLETED: 'green',
}

function formatDate(iso: string): string {
  return new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}

export default function HistoryPage() {
  const loaded = useLoad((signal) => api.listSessions(signal), 'history')

  return (
    <section className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <PageTitle kicker="archive · session log" title="Your interviews" subtitle="Newest first. Pick up any interview where you left off." />
        <Link to="/new" className={`${ctaClass} mb-9`}>
          New interview
        </Link>
      </div>
      {loaded.loading && <p className="text-ink-dim">Loading…</p>}
      {loaded.error && (
        <Alert title="Could not load your interviews" action={<Button variant="secondary" onClick={loaded.reload}>Try again</Button>}>
          {loaded.error.message}
        </Alert>
      )}
      {loaded.data?.length === 0 && (
        <div className="surface bg-grid flex flex-col items-center gap-3 p-12 text-center">
          <span aria-hidden className="hud-label text-ink-faint">no records found</span>
          <p className="text-ink-dim">
            No interviews yet. <Link to="/new" className="text-neon underline decoration-neon/40 underline-offset-4 hover:text-ink">Start your first one.</Link>
          </p>
        </div>
      )}
      {loaded.data && loaded.data.length > 0 && (
        <ul className="space-y-3">
          {loaded.data.map((session, index) => (
            <HistoryItem key={session.id} session={session} index={loaded.data!.length - index} />
          ))}
        </ul>
      )}
    </section>
  )
}

function HistoryItem({ session, index }: { session: SessionView; index: number }) {
  const planned = session.config?.question_count
  const progress = planned ? Math.min(100, Math.round((session.questions_answered / planned) * 100)) : 0
  return (
    <li className="surface group relative flex flex-wrap items-center justify-between gap-4 overflow-hidden px-5 py-4 transition-all duration-500 hover:-translate-y-0.5 hover:shadow-[0_0_40px_-12px_rgba(45,226,255,0.5)]">
      <span
        aria-hidden
        className="pointer-events-none absolute inset-y-0 -left-1/3 w-1/3 bg-gradient-to-r from-transparent via-neon/10 to-transparent opacity-0 transition-all duration-1000 group-hover:left-full group-hover:opacity-100"
      />
      <div className="flex min-w-0 items-center gap-4">
        <span aria-hidden className="hidden font-mono text-xs text-ink-faint sm:block">
          #{String(index).padStart(3, '0')}
        </span>
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <p className="font-display text-lg font-medium text-ink">{session.context?.topic ?? 'Untitled interview'}</p>
            <Badge tone={TONES[session.state]}>{STATE_LABELS[session.state]}</Badge>
          </div>
          <p className="mt-1 text-sm text-ink-dim">
            {formatDate(session.created_at)}
            {session.config && ` · ${styleLabel(session.config.question_type)}`}
            {planned !== undefined && ` · ${session.questions_answered} of ${planned} answered`}
          </p>
          {planned !== undefined && (
            <div aria-hidden className="mt-2 h-0.5 w-48 overflow-hidden rounded-full bg-white/[0.06]">
              <div className="h-full bg-gradient-to-r from-neon to-plasma shadow-[0_0_6px_#2de2ff]" style={{ width: `${progress}%` }} />
            </div>
          )}
        </div>
      </div>
      <Link to={pathForSession(session.id, session.state, session.input_model)} className={`${ghostClass} py-2`}>
        {ACTIONS[session.state]}
      </Link>
    </li>
  )
}
