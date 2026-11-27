import { useState, type FormEvent } from 'react'
import { Link, Navigate, useNavigate, useParams } from 'react-router'
import { ApiError, api } from '../api/client'
import type { Difficulty, InterviewConfig, QuestionCount, QuestionType, SessionView } from '../api/types'
import { Alert, Button, Card, PageTitle } from '../components/ui'
import { CODING_COUNTS, DIFFICULTIES, QUESTION_COUNTS, QUESTION_STYLES, looksLikeCoding } from '../lib/labels'
import { pathForSession } from '../lib/sessionRoutes'
import { quietLinkClass } from '../lib/styles'
import { useLoad } from '../lib/useLoad'

const DEFAULT_CONFIG: InterviewConfig = {
  question_type: 'MIXED',
  difficulty: 'intermediate',
  question_count: 5,
  adaptive: true,
  feedback_timing: 'END',
}

const optionClass = (selected: boolean) =>
  `relative flex h-full cursor-pointer flex-col overflow-hidden rounded-xl border p-4 text-left transition-all duration-300 focus-within:ring-2 focus-within:ring-neon ${
    selected
      ? 'border-neon/80 bg-gradient-to-br from-neon/[0.14] via-plasma/[0.08] to-transparent shadow-[0_0_0_1px_rgba(45,226,255,0.35),0_0_32px_-8px_rgba(45,226,255,0.55)]'
      : 'border-line bg-white/[0.02] hover:-translate-y-0.5 hover:border-neon/40 hover:bg-white/[0.04]'
  }`

/** The lock-on mark in the corner of a chosen option. */
function Chosen({ on }: { on: boolean }) {
  return (
    <span
      aria-hidden
      className={`absolute right-3 top-3 flex h-4 w-4 items-center justify-center rounded-sm border transition-all duration-300 ${
        on ? 'border-neon bg-neon shadow-[0_0_10px_#2de2ff]' : 'border-line-strong'
      }`}
    >
      {on && <span className="h-1.5 w-1.5 bg-void" />}
    </span>
  )
}

export default function ConfigurePage() {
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
  if (session.state !== 'CONFIGURING') return <Navigate to={pathForSession(session.id, session.state, session.input_model)} replace />
  return <ConfigureForm session={session} />
}

function ConfigureForm({ session }: { session: SessionView }) {
  const navigate = useNavigate()
  const [config, setConfig] = useState<InterviewConfig>(
    () => session.config ?? { ...DEFAULT_CONFIG, coding_questions: looksLikeCoding(session.context?.topic ?? '') ? 1 : 0 },
  )
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function submit(event: FormEvent) {
    event.preventDefault()
    setSaving(true)
    setError(null)
    try {
      await api.setConfig(session.id, config)
      navigate(`/sessions/${session.id}/plan`)
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : 'Something went wrong. Try again.')
      setSaving(false)
    }
  }

  return (
    <section className="mx-auto max-w-3xl">
      <PageTitle kicker="calibrate · step 2 of 3" title="Interview settings" subtitle={`Topic: ${session.context?.topic ?? ''}`} />
      <form className="space-y-6" onSubmit={submit}>
        <Card>
          <fieldset>
            <legend className="font-display text-lg font-semibold text-ink">Question style</legend>
            <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {QUESTION_STYLES.map((style) => (
                <label key={style.value} className={optionClass(config.question_type === style.value)}>
                  <input
                    type="radio"
                    name="question_type"
                    value={style.value}
                    className="sr-only"
                    checked={config.question_type === style.value}
                    onChange={() => setConfig((c) => ({ ...c, question_type: style.value as QuestionType }))}
                  />
                  <Chosen on={config.question_type === style.value} />
                  <span className="font-medium text-ink">{style.label}</span>
                  <span className="mt-1 text-sm text-ink-dim">{style.description}</span>
                  <span className="mt-3 border-l border-neon/40 pl-2 font-mono text-[0.7rem] text-ink-faint">“{style.example}”</span>
                </label>
              ))}
            </div>
          </fieldset>
        </Card>

        <Card>
          <fieldset>
            <legend className="font-display text-lg font-semibold text-ink">Difficulty</legend>
            <div className="mt-3 grid gap-3 sm:grid-cols-3">
              {DIFFICULTIES.map((difficulty) => (
                <label key={difficulty.value} className={optionClass(config.difficulty === difficulty.value)}>
                  <input
                    type="radio"
                    name="difficulty"
                    value={difficulty.value}
                    className="sr-only"
                    checked={config.difficulty === difficulty.value}
                    onChange={() => setConfig((c) => ({ ...c, difficulty: difficulty.value as Difficulty }))}
                  />
                  <Chosen on={config.difficulty === difficulty.value} />
                  <span className="font-medium text-ink">{difficulty.label}</span>
                  <span className="mt-1 text-sm text-ink-dim">{difficulty.description}</span>
                </label>
              ))}
            </div>
          </fieldset>
        </Card>

        <Card className="grid gap-6 sm:grid-cols-2">
          <fieldset>
            <legend className="font-display text-lg font-semibold text-ink">Number of questions</legend>
            <div className="mt-3 flex gap-2">
              {QUESTION_COUNTS.map((count) => (
                <label key={count} className={`${optionClass(config.question_count === count)} items-center px-5`}>
                  <input
                    type="radio"
                    name="question_count"
                    value={count}
                    className="sr-only"
                    checked={config.question_count === count}
                    onChange={() => setConfig((c) => ({ ...c, question_count: count as QuestionCount }))}
                  />
                  <span className="font-display text-2xl font-semibold text-ink">{count}</span>
                </label>
              ))}
            </div>
          </fieldset>
          <div>
            <p className="font-display text-lg font-semibold text-ink">Adaptive interview</p>
            <label className="mt-3 flex cursor-pointer items-start gap-3">
              <input
                type="checkbox"
                className="mt-1 h-4 w-4 shrink-0 accent-[#2de2ff]"
                checked={config.adaptive}
                onChange={(e) => setConfig((c) => ({ ...c, adaptive: e.target.checked }))}
              />
              <span className="text-sm text-ink-dim">
                The interviewer follows up when an answer is thin or incomplete (up to two per question), comes back to
                areas you answered weakly, and makes the next question a level harder after two strong answers or easier
                after two weak ones. Turn it off to get the planned questions in order, at your level, with no follow-ups.
              </span>
            </label>
          </div>
        </Card>

        <Card>
          <fieldset>
            <legend className="font-display text-lg font-semibold text-ink">Coding problems</legend>
            <p className="mt-1 text-sm text-ink-dim">
              Some questions can be coding problems. A code editor opens during the call with the problem and its
              examples. Write a solution in Python or JavaScript and talk through your approach. Your code runs in your
              browser and is checked against hidden tests.
            </p>
            <div className="mt-3 flex flex-wrap gap-2">
              {CODING_COUNTS.map((count) => (
                <label key={count} className={`${optionClass((config.coding_questions ?? 0) === count)} items-center px-5`}>
                  <input
                    type="radio"
                    name="coding_questions"
                    value={count}
                    className="sr-only"
                    checked={(config.coding_questions ?? 0) === count}
                    onChange={() => setConfig((c) => ({ ...c, coding_questions: count }))}
                  />
                  <span className="font-display text-lg font-semibold text-ink">{count === 0 ? 'None' : count}</span>
                </label>
              ))}
            </div>
          </fieldset>
        </Card>

        {error && <Alert title="Could not save your settings">{error}</Alert>}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <Link
            to={session.input_model === 'DOCUMENT' ? `/sessions/${session.id}/document` : `/sessions/${session.id}/topic`}
            className={quietLinkClass}
          >
            {session.input_model === 'DOCUMENT' ? '← Change topics' : '← Edit topic'}
          </Link>
          <Button type="submit" busy={saving}>
            {saving ? 'Saving…' : 'Review the plan'}
          </Button>
        </div>
      </form>
    </section>
  )
}
