import { useState } from 'react'
import { Link, useParams } from 'react-router'
import { ApiError, api } from '../api/client'
import type { CodeSubmission, PracticeCheck } from '../api/types'
import CodingWorkspace from '../coding/CodingWorkspace'
import { Alert, Button } from '../components/ui'
import { quietLinkClass } from '../lib/styles'
import { useLoad } from '../lib/useLoad'

function Verdict({ check }: { check: PracticeCheck }) {
  const all = check.passed === check.total
  return (
    <div className={`rounded-lg border p-3 ${all ? 'border-ok/50 bg-ok/10' : 'border-warn/50 bg-warn/10'}`} aria-live="polite">
      <p className={`font-medium ${all ? 'text-ok' : 'text-warn'}`}>
        {all ? 'Accepted: ' : ''}Passed {check.passed} of {check.total} hidden tests
      </p>
      <ul className="mt-2 flex flex-wrap gap-1.5">
        {check.results.map((r, i) => (
          <li
            key={i}
            title={r.error ?? (r.passed ? 'Passed' : 'Wrong answer')}
            className={`rounded px-2 py-0.5 font-mono text-xs ${r.passed ? 'bg-ok/20 text-ok' : 'bg-err/20 text-err'}`}
          >
            {r.passed ? '✓' : '✗'} Test {i + 1}
          </li>
        ))}
      </ul>
      {check.results.find((r) => r.error) && (
        <p className="mt-2 whitespace-pre-wrap font-mono text-xs text-err">{check.results.find((r) => r.error)?.error}</p>
      )}
    </div>
  )
}

/** One practice problem in the editor, checked against its hidden tests on the server. */
export default function PracticeProblemPage() {
  const { id = '' } = useParams()
  const loaded = useLoad((signal) => api.practiceProblem(id, signal), id)
  const [check, setCheck] = useState<PracticeCheck | null>(null)
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<string | null>(null)

  if (loaded.loading) return <p className="text-ink-dim">Loading…</p>
  if (loaded.error || !loaded.data) {
    return (
      <Alert title="Could not load this problem" action={<Button variant="secondary" onClick={loaded.reload}>Try again</Button>}>
        {loaded.error?.message}
      </Alert>
    )
  }
  const problem = loaded.data

  const submit = async (code: CodeSubmission) => {
    setSending(true)
    setError(null)
    try {
      setCheck(await api.practiceCheck(problem.id, code))
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : 'Something went wrong. Try again.')
    } finally {
      setSending(false)
    }
  }

  return (
    <section className="flex flex-col gap-3">
      <Link to={`/practice?topic=${encodeURIComponent(problem.topic)}`} className={quietLinkClass}>
        ← All {problem.topic.replace(/-/g, ' ')} problems
      </Link>
      <div className="min-h-[70vh]">
        <CodingWorkspace
          key={problem.id}
          draftKey={`practice-${problem.id}`}
          problem={problem}
          label="Practice"
          interviewerName="the interviewer"
          sending={sending}
          error={error}
          explain={false}
          submitLabel="Check against hidden tests"
          footer={check && <Verdict check={check} />}
          onSubmit={(code) => void submit(code)}
        />
      </div>
    </section>
  )
}
