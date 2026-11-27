import { lazy, Suspense, useEffect, useMemo, useState, type ComponentType, type ReactNode } from 'react'
import type { CodeSubmission, CodingLanguage, CodingProblem } from '../api/types'
import { Alert, Badge, Button } from '../components/ui'
import { loadDraft, saveDraft } from '../lib/drafts'
import { inputClass } from '../lib/styles'
import type { CodeEditorProps } from './CodeEditor'
import { createRunner, describeArgs, sameValue, warmUpPython, type RunOutcome, type Runner } from './runner'

const LazyEditor = lazy(() => import('./CodeEditor'))

const LANGUAGES: { value: CodingLanguage; label: string }[] = [
  { value: 'python', label: 'Python 3' },
  { value: 'javascript', label: 'JavaScript' },
]

const LEVEL: Record<string, string> = { beginner: 'Beginner', intermediate: 'Intermediate', advanced: 'Advanced' }

/** Text with `backticks` shown as code. */
function Prose({ text }: { text: string }) {
  return (
    <>
      {text.split(/(`[^`]+`)/).map((part, index) =>
        part.startsWith('`') && part.endsWith('`') ? (
          <code key={index} className="rounded bg-white/[0.06] px-1 py-0.5 font-mono text-[0.85em] text-neon">
            {part.slice(1, -1)}
          </code>
        ) : (
          part
        ),
      )}
    </>
  )
}

function Box({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="rounded-lg border border-line bg-white/[0.02] p-3">
      <p className="font-mono text-[0.68rem] uppercase tracking-[0.16em] text-ink-faint">{title}</p>
      <div className="mt-1.5 space-y-1 text-sm text-ink-soft">{children}</div>
    </div>
  )
}

export interface CodingWorkspaceProps {
  /** Where the unsent code and explanation are kept in the browser: the question's id. */
  draftKey: string
  problem: CodingProblem
  /** For example "Question 3 of 5". */
  label: string
  interviewerName: string
  sending: boolean
  error?: string | null
  onSubmit: (code: CodeSubmission, explanation: string) => void
  /** Show the box for explaining the approach (interviews only). */
  explain?: boolean
  submitLabel?: string
  /** Shown under the results, for example the hidden-test verdict in practice. */
  footer?: ReactNode
  runner?: Runner
  Editor?: ComponentType<CodeEditorProps>
}

type Running = { what: 'examples' | 'tests'; done: number; total: number; loading: boolean }

/**
 * A coding problem in the call: the statement and examples, a code editor (Python or
 * JavaScript), "Run examples" to try the code, and "Submit" to run the hidden tests and send the
 * solution with an optional explanation. The code runs in this browser; the server only checks
 * what it returned.
 */
export default function CodingWorkspace({
  draftKey,
  problem,
  label,
  interviewerName,
  sending,
  error = null,
  onSubmit,
  explain = true,
  submitLabel = 'Submit solution',
  footer,
  runner,
  Editor = LazyEditor,
}: CodingWorkspaceProps) {
  const run = useMemo(() => runner ?? createRunner(), [runner])
  const [language, setLanguage] = useState<CodingLanguage>(() => (loadDraft(`${draftKey}:language`) as CodingLanguage) || 'python')
  const [sources, setSources] = useState<Record<CodingLanguage, string>>(() => ({
    python: loadDraft(`${draftKey}:python`) || problem.starter.python,
    javascript: loadDraft(`${draftKey}:javascript`) || problem.starter.javascript,
  }))
  const [explanation, setExplanation] = useState(() => loadDraft(`${draftKey}:explanation`))
  const [running, setRunning] = useState<Running | null>(null)
  const [results, setResults] = useState<RunOutcome[] | null>(null)

  // Python takes a few seconds to download the first time: start while the problem is read.
  useEffect(() => {
    if (!runner && language === 'python') warmUpPython()
  }, [runner, language])

  const source = sources[language]
  const busy = running !== null || sending

  const changeSource = (value: string) => {
    setSources((all) => ({ ...all, [language]: value }))
    saveDraft(`${draftKey}:${language}`, value === problem.starter[language] ? '' : value)
  }
  const changeLanguage = (value: CodingLanguage) => {
    setLanguage(value)
    setResults(null)
    saveDraft(`${draftKey}:language`, value === 'python' ? '' : value)
  }

  const execute = (what: Running['what'], tests: unknown[][]) => {
    setRunning({ what, done: 0, total: tests.length, loading: language === 'python' })
    return run({
      language,
      code: source,
      functionName: problem.function[language],
      tests,
      timeLimitMs: problem.time_limit_ms,
      shape: { kind: problem.kind, types: problem.types, returns: problem.returns },
      onStarted: () => setRunning((now) => now && { ...now, loading: false }),
      onProgress: (done) => setRunning((now) => now && { ...now, done }),
    }).finally(() => setRunning(null))
  }

  const runExamples = async () => {
    setResults(await execute('examples', problem.examples.map((example) => example.args)))
  }

  const submit = async () => {
    const outcomes = await execute('tests', problem.hidden_inputs)
    onSubmit(
      { language, source, results: outcomes.map(({ output, error: failed, ms }) => ({ output, error: failed, ms })) },
      explanation.trim(),
    )
  }

  const matches = (output: string | null, index: number) => sameValue(output, problem.examples[index]?.expected, problem.compare)
  const passedExamples = results?.filter((result, index) => matches(result.output, index)).length
  const camel = (name: string) => name.replace(/_([a-z])/g, (_, letter: string) => letter.toUpperCase())
  const methodName = (name: string) => (language === 'javascript' ? camel(name) : name)
  const structured = problem.types.some(Boolean) || problem.returns !== null

  return (
    <section className="surface flex h-full min-h-0 flex-col gap-3 p-3 sm:p-4" aria-label={`Coding problem: ${problem.title}`}>
      <header className="flex flex-wrap items-center gap-2">
        <span className="font-mono text-xs uppercase tracking-[0.16em] text-neon">{label} · Coding problem</span>
        <h2 className="w-full font-display text-xl font-semibold text-ink sm:w-auto sm:flex-1">{problem.title}</h2>
        <Badge tone="violet">{LEVEL[problem.difficulty] ?? problem.difficulty}</Badge>
        {problem.tags.map((tag) => (
          <Badge key={tag}>{tag}</Badge>
        ))}
      </header>

      <div className="grid min-h-0 flex-1 gap-4 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]">
        <div className="min-h-0 space-y-3 overflow-y-auto pr-1 lg:max-h-[calc(100vh-14rem)]">
          <p className="text-[0.95rem] leading-relaxed text-ink">
            <Prose text={problem.statement} />
          </p>
          {problem.kind === 'design' ? (
            <p className="text-sm text-ink-dim">
              Write the class <code className="font-mono text-neon">{problem.function[language]}</code> with the methods{' '}
              {problem.methods.map((method, index) => (
                <span key={method.name}>
                  {index > 0 && ', '}
                  <code className="font-mono text-neon">
                    {methodName(method.name)}({method.params.join(', ')})
                  </code>
                </span>
              ))}
              . Each example lists the operations called in order and their arguments; the output lists what each one
              returns (null for the constructor and for methods that return nothing).
            </p>
          ) : (
            <p className="text-sm text-ink-dim">
              Write the function{' '}
              <code className="font-mono text-neon">
                {problem.function[language]}({problem.params.join(', ')})
              </code>{' '}
              and return the answer. Don't read input or print it.
              {structured && ' Trees and linked lists are shown as lists, but your function receives (and returns) TreeNode and ListNode objects, as described in the starter code.'}
              {problem.compare !== 'exact' && ' The answer can be in any order.'}
            </p>
          )}
          {problem.examples.map((example, index) => (
            <Box key={index} title={`Example ${index + 1}`}>
              <p>
                <span className="text-ink-faint">Input: </span>
                <code className="font-mono text-ink">
                  {problem.kind === 'design' ? describeArgs(['operations', 'arguments'], example.args) : describeArgs(problem.params, example.args)}
                </code>
              </p>
              <p>
                <span className="text-ink-faint">Output: </span>
                <code className="font-mono text-ink">{JSON.stringify(example.expected)}</code>
              </p>
              {example.explanation && <p className="text-ink-dim">{example.explanation}</p>}
            </Box>
          ))}
          <Box title="Constraints">
            <ul className="list-disc space-y-0.5 pl-5">
              {problem.constraints.map((constraint) => (
                <li key={constraint}>
                  <Prose text={constraint} />
                </li>
              ))}
            </ul>
          </Box>
        </div>

        <div className="flex min-h-0 flex-col gap-3">
          <div className="flex flex-wrap items-center gap-2">
            <label className="flex items-center gap-2 text-sm text-ink-dim">
              Language
              <select
                className={`${inputClass} w-auto py-1.5`}
                value={language}
                disabled={busy}
                onChange={(event) => changeLanguage(event.target.value as CodingLanguage)}
              >
                {LANGUAGES.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </label>
            <span className="flex-1" />
            <Button variant="secondary" disabled={busy} busy={running?.what === 'examples'} onClick={() => void runExamples()}>
              Run examples
            </Button>
            <Button disabled={busy} busy={running?.what === 'tests' || sending} onClick={() => void submit()}>
              {sending ? 'Sending…' : submitLabel}
            </Button>
          </div>

          <div className="min-h-[18rem] flex-1">
            <Suspense fallback={<p className="p-4 text-sm text-ink-dim">Loading the editor…</p>}>
              <Editor value={source} language={language} onChange={changeSource} label={`${LANGUAGES.find((l) => l.value === language)?.label} code`} />
            </Suspense>
          </div>

          <div aria-live="polite">
            {running && (
              <p className="text-sm text-ink-dim">
                {running.loading
                  ? 'Loading Python (the first run takes a few seconds)…'
                  : running.what === 'examples'
                    ? `Running the examples… ${running.done} of ${running.total}`
                    : `Running the hidden tests… ${running.done} of ${running.total}`}
              </p>
            )}
            {!running && results && (
              <div className="space-y-2">
                <p className={`text-sm font-medium ${passedExamples === results.length ? 'text-ok' : 'text-warn'}`}>
                  {passedExamples} of {results.length} examples passed
                </p>
                <ul className="max-h-40 space-y-1.5 overflow-y-auto">
                  {results.map((result, index) => {
                    const ok = matches(result.output, index)
                    return (
                      <li key={index} className="rounded border border-line px-2.5 py-1.5 font-mono text-xs text-ink-soft">
                        <span className={ok ? 'text-ok' : 'text-err'}>{ok ? '✓ Passed' : '✗ Failed'}</span> · Example {index + 1}
                        {result.ms !== null && <span className="text-ink-faint"> · {result.ms} ms</span>}
                        {!ok && !result.error && (
                          <span className="block text-ink-dim">
                            Expected {JSON.stringify(problem.examples[index]?.expected)}, got {result.output ?? 'nothing'}
                          </span>
                        )}
                        {result.error && <span className="block whitespace-pre-wrap text-err">{result.error}</span>}
                        {result.printed && <span className="block whitespace-pre-wrap text-ink-faint">Printed: {result.printed}</span>}
                      </li>
                    )
                  })}
                </ul>
              </div>
            )}
          </div>

          {footer}
          {explain && (
          <label className="block">
            <span className="text-sm text-ink-dim">
              Tell {interviewerName} about your approach (optional): the idea, its time and space complexity, edge cases.
            </span>
            <textarea
              className={`${inputClass} mt-1 min-h-[4.5rem]`}
              value={explanation}
              maxLength={10_000}
              disabled={sending}
              onChange={(event) => {
                setExplanation(event.target.value)
                saveDraft(`${draftKey}:explanation`, event.target.value)
              }}
            />
          </label>
          )}
          {error && <Alert title="Could not send your solution">{error}</Alert>}
        </div>
      </div>
    </section>
  )
}
