import { Link, useSearchParams } from 'react-router'
import { api } from '../api/client'
import type { Difficulty } from '../api/types'
import { Alert, Badge, Button, Card, PageTitle } from '../components/ui'
import { DIFFICULTIES } from '../lib/labels'
import { useLoad } from '../lib/useLoad'

const TONE: Record<Difficulty, 'green' | 'violet' | 'amber'> = { beginner: 'green', intermediate: 'violet', advanced: 'amber' }
const LEVEL_NAME: Record<Difficulty, string> = { beginner: 'Beginner', intermediate: 'Intermediate', advanced: 'Advanced' }

/**
 * Practice coding problems outside an interview: choose a topic and level, then solve a problem in the
 * same editor the interview uses. The hidden tests are checked by the server; nothing is saved.
 */
export default function PracticePage() {
  const [params, setParams] = useSearchParams()
  const topic = params.get('topic')
  const level = (params.get('level') as Difficulty | null) ?? null
  const topics = useLoad((signal) => api.practiceTopics(signal), 'practice-topics')
  const problems = useLoad((signal) => api.practiceProblems(topic, signal), `practice-${topic ?? 'none'}`)

  const choose = (next: { topic?: string | null; level?: Difficulty | null }) => {
    const merged = { topic, level, ...next }
    const search = new URLSearchParams()
    if (merged.topic) search.set('topic', merged.topic)
    if (merged.level) search.set('level', merged.level)
    setParams(search)
  }

  if (topics.error) {
    return (
      <Alert title="Could not load the practice problems" action={<Button variant="secondary" onClick={topics.reload}>Try again</Button>}>
        {topics.error.message}
      </Alert>
    )
  }

  const shown = (problems.data ?? []).filter((p) => !level || p.difficulty === level)
  const current = topics.data?.find((t) => t.topic === topic)

  return (
    <section className="space-y-6">
      <PageTitle
        kicker="training ground · coding"
        title="Practice coding problems"
        subtitle="Pick a topic and a level, write a solution in Python or JavaScript, and check it against hidden tests. Nothing here is scored or saved."
      />

      <Card>
        <h2 className="font-display text-lg font-semibold text-ink">Topics</h2>
        {topics.loading ? (
          <p className="mt-3 text-ink-dim">Loading…</p>
        ) : (
          <div className="mt-3 flex flex-wrap gap-2">
            {topics.data?.map((t) => (
              <button
                key={t.topic}
                type="button"
                aria-pressed={t.topic === topic}
                onClick={() => choose({ topic: t.topic === topic ? null : t.topic })}
                className={`rounded-lg border px-3 py-1.5 text-sm transition-colors ${
                  t.topic === topic ? 'border-neon bg-neon/15 text-neon' : 'border-line text-ink-soft hover:border-neon/50'
                }`}
              >
                {t.name}
                <span className="ml-2 font-mono text-xs text-ink-faint">{t.counts.beginner + t.counts.intermediate + t.counts.advanced}</span>
              </button>
            ))}
          </div>
        )}
      </Card>

      {topic && (
        <Card>
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 className="font-display text-lg font-semibold text-ink">{current?.name ?? topic}</h2>
            <div className="flex flex-wrap gap-2" role="group" aria-label="Level">
              {[null, ...DIFFICULTIES.map((d) => d.value)].map((value) => (
                <button
                  key={value ?? 'all'}
                  type="button"
                  aria-pressed={level === value}
                  onClick={() => choose({ level: value })}
                  className={`rounded-lg border px-3 py-1 text-sm ${level === value ? 'border-neon bg-neon/15 text-neon' : 'border-line text-ink-dim hover:border-neon/50'}`}
                >
                  {value ? LEVEL_NAME[value] : 'All levels'}
                </button>
              ))}
            </div>
          </div>
          {problems.loading ? (
            <p className="mt-3 text-ink-dim">Loading…</p>
          ) : (
            <ul className="mt-3 divide-y divide-line">
              {shown.map((p) => (
                <li key={p.id}>
                  <Link
                    to={`/practice/${p.id}`}
                    className="flex flex-wrap items-center gap-3 px-1 py-3 text-ink transition-colors hover:text-neon focus:outline-none focus-visible:ring-2 focus-visible:ring-neon"
                  >
                    <span className="flex-1 font-medium">{p.title}</span>
                    <Badge tone={TONE[p.difficulty]}>{LEVEL_NAME[p.difficulty]}</Badge>
                    <span className="hidden font-mono text-xs text-ink-faint sm:inline">{p.tags.slice(1, 3).join(' · ')}</span>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </Card>
      )}
      {!topic && !topics.loading && <p className="text-ink-dim">Choose a topic to see its problems.</p>}
    </section>
  )
}
