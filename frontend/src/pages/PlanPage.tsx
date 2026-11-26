import { useState } from 'react'
import { Link, Navigate, useNavigate, useParams } from 'react-router'
import { ApiError, api } from '../api/client'
import type { SessionView } from '../api/types'
import { Alert, Badge, Button, Card, PageTitle } from '../components/ui'
import WaitingNotice from '../components/WaitingNotice'
import { difficultyLabel, styleLabel } from '../lib/labels'
import { pathForSession } from '../lib/sessionRoutes'
import { quietLinkClass } from '../lib/styles'
import { useLoad } from '../lib/useLoad'

export default function PlanPage() {
  const { id = '' } = useParams()
  const loaded = useLoad((signal) => api.getSession(id, signal), id)

  if (loaded.loading) return <p className="text-ink-dim">Loading…</p>
  if (loaded.error || !loaded.data) {
    return (
      <Alert title="Could not load this interview" action={<Button variant="secondary" onClick={loaded.reload}>Try again</Button>}>
        {loaded.error?.message}
      </Alert>
    )
  }
  const session = loaded.data
  if (!['CONFIGURING', 'READY'].includes(session.state) || !session.config) {
    return <Navigate to={pathForSession(session.id, session.state, session.input_model)} replace />
  }
  return <PlanReview session={session} />
}

function PlanReview({ session }: { session: SessionView }) {
  const navigate = useNavigate()
  const [phase, setPhase] = useState<'idle' | 'confirming' | 'starting'>('idle')
  const [startedAt, setStartedAt] = useState(0)
  const [error, setError] = useState<string | null>(null)
  // A confirmed plan is fixed, even if starting then fails: only "Start" remains.
  const [confirmed, setConfirmed] = useState(session.state === 'READY')
  const context = session.context!
  const config = session.config!

  async function begin() {
    setError(null)
    try {
      if (!confirmed) {
        setPhase('confirming')
        await api.confirmPlan(session.id)
        setConfirmed(true)
      }
      setPhase('starting')
      setStartedAt(Date.now())
      await api.start(session.id)
      navigate(`/sessions/${session.id}/interview`)
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : 'Something went wrong. Try again.')
      setPhase('idle')
    }
  }

  return (
    <section className="mx-auto max-w-3xl space-y-6">
      <PageTitle
        kicker="review · step 3 of 3"
        title={confirmed ? 'Your plan is confirmed' : 'Review your interview plan'}
        subtitle={confirmed ? 'Start whenever you are ready.' : 'Check everything below. Once you start, the plan is fixed.'}
      />

      <Card className="grid gap-4 sm:grid-cols-2">
        <div>
          <h2 className="hud-label">Topic</h2>
          <p className="mt-2 font-display text-2xl font-semibold text-ink">{context.topic}</p>
          {context.goal && <p className="text-sm text-ink-dim">Goal: {context.goal}</p>}
          {context.level && <p className="text-sm text-ink-dim">Your level: {difficultyLabel(context.level)}</p>}
          {context.subtopics.length > 0 && (
            <div className="mt-2 flex flex-wrap gap-1.5">
              {context.subtopics.map((s) => (
                <Badge key={s}>{s}</Badge>
              ))}
            </div>
          )}
        </div>
        <div>
          <h2 className="hud-label">Settings</h2>
          <dl className="mt-2 space-y-1.5 text-sm text-ink-soft">
            <div>
              <dt className="inline text-ink-dim">Style: </dt>
              <dd className="inline">{styleLabel(config.question_type)}</dd>
            </div>
            <div>
              <dt className="inline text-ink-dim">Difficulty: </dt>
              <dd className="inline">{difficultyLabel(config.difficulty)}</dd>
            </div>
            <div>
              <dt className="inline text-ink-dim">Questions: </dt>
              <dd className="inline">{config.question_count}</dd>
            </div>
            {(config.coding_questions ?? 0) > 0 && (
              <div>
                <dt className="inline text-ink-dim">Coding problems: </dt>
                <dd className="inline">{config.coding_questions}, solved in a code editor during the call</dd>
              </div>
            )}
            <div>
              <dt className="inline text-ink-dim">Mode: </dt>
              <dd className="inline">{config.adaptive ? 'Adaptive (follow-ups, revisits weak areas, paces the difficulty)' : 'Fixed order and level, no follow-ups'}</dd>
            </div>
            <div>
              <dt className="inline text-ink-dim">Feedback: </dt>
              <dd className="inline">At the end</dd>
            </div>
          </dl>
        </div>
      </Card>

      {session.plan && (
        <Card>
          <h2 className="font-display text-lg font-semibold text-ink">Questions you will be asked</h2>
          <ol className="relative mt-5 space-y-1 before:absolute before:bottom-3 before:left-[0.95rem] before:top-3 before:w-px before:bg-gradient-to-b before:from-neon before:via-plasma before:to-flare before:opacity-50 before:content-['']">
            {session.plan.map((planned) => (
              <li
                key={planned.sequence}
                className="group relative flex items-center justify-between gap-3 rounded-lg py-2 pl-11 pr-2 text-sm transition-colors hover:bg-white/[0.03]"
              >
                <span
                  aria-hidden
                  className="absolute left-2 flex h-4 w-4 items-center justify-center rounded-full border border-neon/60 bg-void shadow-[0_0_10px_rgba(45,226,255,0.5)] transition-transform group-hover:scale-125"
                >
                  <span className="h-1.5 w-1.5 rounded-full bg-neon" />
                </span>
                <span className="text-ink-soft">
                  <span className="mr-2 font-mono text-xs text-ink-faint">{planned.sequence}.</span>
                  {planned.competency}
                </span>
                <Badge tone="violet">{styleLabel(planned.question_type)}</Badge>
              </li>
            ))}
          </ol>
        </Card>
      )}

      {error && <Alert title="Could not start the interview">{error}</Alert>}
      {phase === 'starting' && <WaitingNotice message="Preparing your first question…" startedAt={startedAt} />}

      <div className="flex flex-wrap items-center justify-between gap-3">
        {confirmed ? (
          <span />
        ) : (
          <Link to={`/sessions/${session.id}/configure`} className={quietLinkClass}>
            ← Change settings
          </Link>
        )}
        <Button onClick={begin} busy={phase !== 'idle'}>
          {phase === 'confirming' ? 'Confirming…' : phase === 'starting' ? 'Preparing…' : confirmed ? 'Start interview' : 'Confirm and start'}
        </Button>
      </div>
    </section>
  )
}
