import type React from 'react'
import { Link, Navigate, useParams } from 'react-router'
import { ApiError, api } from '../api/client'
import type { DeliverySummary, QuestionReport, ReportSummary } from '../api/types'
import { Alert, Badge, Button, Card, PageTitle } from '../components/ui'
import { difficultyLabel, styleLabel } from '../lib/labels'
import { ctaClass, ghostClass } from '../lib/styles'
import { useLoad } from '../lib/useLoad'

function formatDuration(seconds: number): string {
  const minutes = Math.round(seconds / 60)
  return minutes < 1 ? 'under a minute' : `${minutes} minute${minutes === 1 ? '' : 's'}`
}

function Bar({ percent }: { percent: number | null }) {
  const value = percent ?? 0
  const tone =
    value >= 70
      ? 'from-ok/60 to-ok shadow-[0_0_10px_#3dffb0]'
      : value >= 40
        ? 'from-warn/60 to-warn shadow-[0_0_10px_#ffbe55]'
        : 'from-err/60 to-err shadow-[0_0_10px_#ff5470]'
  return (
    <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/[0.06]">
      <div
        className={`h-full rounded-full bg-gradient-to-r transition-[width] duration-[1600ms] ease-[cubic-bezier(0.16,1,0.3,1)] starting:!w-0 ${tone}`}
        style={{ width: `${value}%` }}
      />
    </div>
  )
}

/** The overall score as a glowing ring that fills on arrival. */
function ScoreRing({ percent, children }: { percent: number; children: React.ReactNode }) {
  const r = 70
  const c = 2 * Math.PI * r
  return (
    <div className="relative flex h-48 w-48 shrink-0 items-center justify-center">
      <svg aria-hidden viewBox="0 0 180 180" className="absolute inset-0 -rotate-90">
        <defs>
          <linearGradient id="score-ring" x1="0" y1="0" x2="1" y2="1">
            <stop stopColor="#2de2ff" />
            <stop offset="0.6" stopColor="#8c5cff" />
            <stop offset="1" stopColor="#ff4fd8" />
          </linearGradient>
        </defs>
        <circle cx="90" cy="90" r="84" fill="none" stroke="rgb(148 178 255 / 0.12)" strokeDasharray="2 6" />
        <circle cx="90" cy="90" r={r} fill="none" stroke="rgb(148 178 255 / 0.08)" strokeWidth="10" />
        <circle
          cx="90"
          cy="90"
          r={r}
          fill="none"
          stroke="url(#score-ring)"
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={`${(c * percent) / 100} ${c}`}
          className="drop-shadow-[0_0_10px_rgba(45,226,255,0.7)] transition-[stroke-dasharray] duration-[1800ms] ease-[cubic-bezier(0.16,1,0.3,1)] starting:[stroke-dasharray:0_1000]"
        />
      </svg>
      <div className="relative text-center">{children}</div>
    </div>
  )
}

export default function ReportPage() {
  const { id = '' } = useParams()
  const loaded = useLoad((signal) => api.report(id, signal), id)

  if (loaded.loading) return <p className="text-ink-dim">Loading your report…</p>
  if (loaded.error instanceof ApiError && loaded.error.status === 409) {
    return <Navigate to={`/sessions/${id}/interview`} replace />
  }
  if (loaded.error || !loaded.data) {
    return (
      <Alert title="Could not load the report" action={<Button variant="secondary" onClick={loaded.reload}>Try again</Button>}>
        {loaded.error?.message}
      </Alert>
    )
  }
  return <Report summary={loaded.data.summary} />
}

function Report({ summary }: { summary: ReportSummary }) {
  const competencies = Object.entries(summary.competencies)
  return (
    <section className="space-y-6">
      <PageTitle
        kicker="analysis · debrief"
        title={summary.topic ? `Your report: ${summary.topic}` : 'Your report'}
        subtitle={`${summary.answered_questions} of ${summary.planned_questions ?? summary.answered_questions} questions answered in ${formatDuration(summary.duration_seconds)}.`}
      />

      <Card className="flex flex-wrap items-center gap-8">
        <ScoreRing percent={summary.percent ?? 0}>
          <p className="font-display text-5xl font-semibold tabular-nums text-ink">{summary.percent ?? 0}%</p>
          <p aria-hidden className="hud-label mt-1 text-ink-faint">overall</p>
        </ScoreRing>
        <div className="min-w-48 flex-1 space-y-3">
          <p className="hud-label">rubric result</p>
          <p className="font-display text-2xl font-semibold text-ink">
            {summary.score} of {summary.max_score} rubric points
          </p>
          <Bar percent={summary.percent} />
          <p className="text-xs text-ink-faint">{summary.label}. This is a practice estimate, not a hiring decision.</p>
        </div>
      </Card>

      {summary.notices.length > 0 && (
        <Alert kind="warning" title="Notes about this report">
          <ul className="list-disc space-y-1 pl-5">
            {summary.notices.map((notice) => (
              <li key={notice}>{notice}</li>
            ))}
          </ul>
        </Alert>
      )}

      {summary.grounding && (
        <Card>
          <h2 className="font-display text-lg font-semibold text-ink">Grounded in your document</h2>
          <p className="mt-1 text-sm text-ink-dim">
            {summary.grounding.verified} of {summary.grounding.questions} questions were checked against your document: each
            one's quote was found on the page it cites ({summary.grounding.pass_rate ?? 0}%).
          </p>
        </Card>
      )}

      <div className="grid gap-6 md:grid-cols-2">
        <Card>
          <h2 className="font-display text-lg font-semibold text-ink">By competency</h2>
          <ul className="mt-3 space-y-3">
            {competencies.map(([name, totals]) => (
              <li key={name}>
                <div className="flex justify-between text-sm">
                  <span className="text-ink-soft">{name}</span>
                  <span className="text-ink-dim">
                    {totals.percent ?? 0}% · {totals.questions} question{totals.questions === 1 ? '' : 's'}
                  </span>
                </div>
                <div className="mt-1">
                  <Bar percent={totals.percent} />
                </div>
              </li>
            ))}
            {competencies.length === 0 && <li className="text-sm text-ink-dim">No answers were scored.</li>}
          </ul>
        </Card>

        <Card className="space-y-4">
          <div>
            <h2 className="font-display text-lg font-semibold text-ink">Coverage</h2>
            <p className="mt-1 text-sm text-ink-dim">
              {summary.coverage.covered.length} of {summary.coverage.planned.length} planned areas assessed
              {summary.coverage.percent !== null ? ` (${summary.coverage.percent}%)` : ''}.
            </p>
            {summary.coverage.not_covered.length > 0 && (
              <p className="mt-1 text-sm text-ink-dim">Not assessed: {summary.coverage.not_covered.join(', ')}.</p>
            )}
          </div>
          <div>
            <h2 className="font-display text-lg font-semibold text-ink">Areas to revise</h2>
            {summary.areas_to_revise.length ? (
              <div className="mt-2 flex flex-wrap gap-1.5">
                {summary.areas_to_revise.map((area) => (
                  <Badge key={area} tone="amber">{area}</Badge>
                ))}
              </div>
            ) : (
              <p className="mt-1 text-sm text-ink-dim">Nothing stood out as weak.</p>
            )}
          </div>
          {summary.missing_concepts.length > 0 && (
            <div>
              <h2 className="font-display text-lg font-semibold text-ink">Concepts you missed</h2>
              <p className="mt-1 text-sm text-ink-dim">{summary.missing_concepts.join(', ')}</p>
            </div>
          )}
        </Card>
      </div>

      {summary.delivery && <DeliverySection delivery={summary.delivery} />}

      <div className="space-y-3">
        <h2 className="font-display text-2xl font-semibold text-ink">Question by question</h2>
        {summary.questions.map((question) => (
          <QuestionDetails key={question.sequence} question={question} />
        ))}
      </div>

      <div className="flex gap-3">
        <Link to="/new" className={ctaClass}>
          Start another interview
        </Link>
        <Link to="/history" className={ghostClass}>
          Your interviews
        </Link>
      </div>
    </section>
  )
}

function QuestionDetails({ question }: { question: QuestionReport }) {
  const evaluation = question.evaluation
  return (
    <details className="group surface overflow-hidden transition-shadow duration-500 open:shadow-[0_0_50px_-20px_rgba(45,226,255,0.6)]">
      <summary className="flex cursor-pointer list-none items-start justify-between gap-4 p-5 transition-colors hover:bg-white/[0.02]">
        <div>
          <p className="font-mono text-[0.7rem] tracking-wide text-ink-dim">
            Question {question.sequence} · {styleLabel(question.type)} · {question.competency} · {difficultyLabel(question.difficulty)}
          </p>
          <p className="mt-1 text-ink">{question.coding ? question.coding.problem.title : question.prompt}</p>
        </div>
        <span className="flex shrink-0 items-center gap-3">
          <span className="rounded-md border border-neon/30 bg-neon/[0.08] px-2 py-0.5 font-mono text-sm font-semibold text-neon">
            {evaluation ? `${evaluation.score}/${evaluation.max_score}` : 'Not answered'}
          </span>
          <span aria-hidden className="text-ink-faint transition-transform duration-300 group-open:rotate-45">
            ＋
          </span>
        </span>
      </summary>
      <div className="space-y-4 border-t border-line p-5 text-sm">
        {question.grounding && <SourceNote grounding={question.grounding} />}
        {question.coding ? (
          <CodingAnswer coding={question.coding} explanation={question.answer} />
        ) : (
          <div>
            <h3 className="font-semibold text-ink-soft">Your answer</h3>
            <p className="mt-1 whitespace-pre-wrap text-ink-dim">{question.answer ?? 'You did not answer this question.'}</p>
          </div>
        )}
        {question.follow_ups.length > 0 && (
          <div className="space-y-3 border-l-2 border-line pl-3">
            {question.follow_ups.map((followUp, index) => (
              <div key={index}>
                <h3 className="font-semibold text-ink-soft">Follow-up: {followUp.prompt}</h3>
                <p className="mt-1 whitespace-pre-wrap text-ink-dim">{followUp.answer ?? 'Not answered.'}</p>
              </div>
            ))}
            <p className="text-xs text-ink-faint">Your replies to follow-ups are scored together with your answer.</p>
          </div>
        )}
        {evaluation?.insufficient_evidence && (
          <Alert kind="warning">This answer could not be graded with confidence: {evaluation.insufficient_reason ?? 'the evaluator flagged it'}.</Alert>
        )}
        {evaluation && (
          <div>
            <h3 className="font-semibold text-ink-soft">Scores</h3>
            <ul className="mt-2 space-y-2">
              {evaluation.criteria.map((criterion) => (
                <li key={criterion.name} className="rounded-lg border border-line bg-white/[0.03] p-3">
                  <div className="flex justify-between">
                    <span className="font-medium capitalize text-ink">{criterion.name.replace(/_/g, ' ')}</span>
                    <span className="text-ink-dim">
                      {criterion.score}/{criterion.max_score}
                    </span>
                  </div>
                  <p className="mt-1 text-ink-dim">{criterion.reason}</p>
                  {criterion.evidence_quote && (
                    <blockquote className="mt-2 border-l-2 border-neon pl-3 italic text-ink-dim">
                      “{criterion.evidence_quote}”
                    </blockquote>
                  )}
                </li>
              ))}
            </ul>
          </div>
        )}
        {question.document_points && <DocumentPoints points={question.document_points} />}
        {question.better_answer_outline.length > 0 && (
          <div>
            <h3 className="font-semibold text-ink-soft">A stronger answer would cover</h3>
            <ul className="mt-1 list-disc space-y-1 pl-5 text-ink-dim">
              {question.better_answer_outline.map((point) => (
                <li key={point}>{point}</li>
              ))}
            </ul>
          </div>
        )}
        {evaluation && evaluation.missing_concepts.length > 0 && (
          <p className="text-ink-dim">Missing: {evaluation.missing_concepts.join(', ')}</p>
        )}
        {question.answer_key && (
          <div>
            <h3 className="font-semibold text-ink-soft">Key points from the source</h3>
            <ul className="mt-1 list-disc space-y-1 pl-5 text-ink-dim">
              {question.answer_key.key_points.map((point) => (
                <li key={point}>{point}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </details>
  )
}

function CodingAnswer({ coding, explanation }: { coding: NonNullable<QuestionReport['coding']>; explanation: string | null }) {
  const allPassed = coding.tests_total > 0 && coding.tests_passed === coding.tests_total
  return (
    <div className="space-y-3">
      <div>
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <h3 className="font-semibold text-ink-soft">
            Your code{coding.language ? ` (${coding.language === 'python' ? 'Python' : 'JavaScript'})` : ''}
          </h3>
          <span className={`font-mono text-xs ${allPassed ? 'text-ok' : 'text-warn'}`}>
            Passed {coding.tests_passed} of {coding.tests_total} hidden tests
          </span>
        </div>
        {coding.source ? (
          <pre className="mt-1 max-h-80 overflow-auto rounded-lg border border-line bg-black/40 p-3 font-mono text-xs leading-relaxed text-ink-soft">
            {coding.source}
          </pre>
        ) : (
          <p className="mt-1 text-ink-dim">You did not submit code for this problem.</p>
        )}
      </div>
      <div>
        <h3 className="font-semibold text-ink-soft">Your explanation</h3>
        <p className="mt-1 whitespace-pre-wrap text-ink-dim">{explanation || 'You did not explain your approach.'}</p>
      </div>
      {coding.practice.length > 0 && (
        <div>
          <h3 className="font-semibold text-ink-soft">Practise similar problems on Codeforces</h3>
          <ul className="mt-1 space-y-1">
            {coding.practice.map((link) => (
              <li key={link.url}>
                <a className="text-neon underline-offset-2 hover:underline" href={link.url} target="_blank" rel="noreferrer">
                  {link.name}
                </a>{' '}
                <span className="font-mono text-xs text-ink-faint">rating {link.rating}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

const percent = (ratio: number | null) => (ratio === null ? '–' : `${Math.round(ratio * 100)}%`)

function sourcePages(sources: NonNullable<QuestionReport['grounding']>['sources']): string {
  const labels = sources.map(({ page, page_end }) =>
    page === null ? 'your document' : page_end && page_end !== page ? `pages ${page}–${page_end}` : `page ${page}`,
  )
  return [...new Set(labels)].join(', ')
}

function SourceNote({ grounding }: { grounding: NonNullable<QuestionReport['grounding']> }) {
  return (
    <div className="rounded-lg bg-white/[0.03] p-3">
      <p className="text-xs font-medium uppercase tracking-wide text-ink-dim">
        {grounding.sources.length > 0 ? `From your document, ${sourcePages(grounding.sources)}` : 'From your document'}
      </p>
      {grounding.supporting_quote && (
        <blockquote className="mt-2 border-l-2 border-ok pl-3 italic text-ink-dim">“{grounding.supporting_quote}”</blockquote>
      )}
      {grounding.status === 'FLAGGED' && (
        <p className="mt-2 text-warn">Not verified: {grounding.note ?? 'the source could not be checked'}. Check it against your notes.</p>
      )}
    </div>
  )
}

function DocumentPoints({ points }: { points: NonNullable<QuestionReport['document_points']> }) {
  if (points.supported.length === 0 && points.outside.length === 0) return null
  const list = (items: typeof points.supported) => (
    <ul className="mt-1 space-y-1.5">
      {items.map((item) => (
        <li key={item.quote} className="text-ink-dim">
          {item.point} <span className="italic text-ink-faint">(you said “{item.quote}”)</span>
        </li>
      ))}
    </ul>
  )
  return (
    <div className="grid gap-4 md:grid-cols-2">
      <div>
        <h3 className="font-semibold text-ok">Supported by your document</h3>
        {points.supported.length ? list(points.supported) : <p className="mt-1 text-ink-faint">Nothing from the document.</p>}
      </div>
      <div>
        <h3 className="font-semibold text-neon">Beyond your document</h3>
        <p className="text-xs text-ink-faint">Outside knowledge: not wrong for that reason, but not in your notes.</p>
        {points.outside.length ? list(points.outside) : <p className="mt-1 text-ink-faint">Nothing beyond it.</p>}
      </div>
    </div>
  )
}

function Stat({ label, value, hint }: { label: string; value: string; hint?: string }) {
  return (
    <div>
      <dt className="font-mono text-[0.68rem] uppercase tracking-[0.14em] text-ink-dim">{label}</dt>
      <dd className="mt-0.5 font-display text-2xl font-semibold tabular-nums text-ink">{value}</dd>
      {hint && <dd className="text-xs text-ink-faint">{hint}</dd>}
    </div>
  )
}

/** How the answers were given: pace, fillers and, with consent, focus. Shown apart from the score. */
function DeliverySection({ delivery }: { delivery: DeliverySummary }) {
  const minutes = Math.floor(delivery.speaking_seconds / 60)
  const seconds = delivery.speaking_seconds % 60
  return (
    <Card>
      <h2 className="font-display text-lg font-semibold text-ink">Delivery and focus</h2>
      <p className="mt-1 text-sm text-ink-dim">{delivery.note}</p>
      <dl className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4">
        <Stat label="Answering time" value={`${minutes}:${String(seconds).padStart(2, '0')}`} hint={`${delivery.answers_measured} answers`} />
        <Stat
          label="Speaking pace"
          value={delivery.words_per_minute === null ? '–' : `${delivery.words_per_minute} wpm`}
          hint={delivery.words_per_minute === null ? 'Only for spoken answers' : 'About 120–160 is easy to follow'}
        />
        <Stat
          label="Filler words"
          value={String(delivery.filler_words)}
          hint={delivery.fillers_per_100_words === null ? undefined : `${delivery.fillers_per_100_words} per 100 words`}
        />
        <Stat
          label="Left the interview"
          value={`${delivery.tab_switches}×`}
          hint={`${delivery.seconds_away}s away${delivery.fullscreen_exits ? `, ${delivery.fullscreen_exits} full-screen exits` : ''}`}
        />
        {delivery.camera && (
          <>
            <Stat label="Looking away" value={percent(delivery.camera.looking_away_ratio)} hint="Of answering time, estimated" />
            <Stat label="Long look-aways" value={String(delivery.camera.look_aways)} hint="1.5 seconds or more" />
            <Stat label="Face not visible" value={percent(delivery.camera.face_missing_ratio)} />
            <Stat label="More than one face" value={percent(delivery.camera.multiple_faces_ratio)} />
          </>
        )}
      </dl>
    </Card>
  )
}
