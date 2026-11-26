/**
 * Running the candidate's code, in their own browser: JavaScript in a Web Worker, Python with
 * Pyodide (CPython compiled to WebAssembly) in a Web Worker. Nothing runs on the server.
 *
 * Each run calls the problem's function once per test and reports what it returned, as JSON, or
 * the error. A worker that goes past the time limit is stopped (an endless loop cannot freeze the
 * call), and the tests it did not finish are reported as timed out.
 */
import type { CodingLanguage, TestRun } from '../api/types'

export const PYODIDE_URL = 'https://cdn.jsdelivr.net/pyodide/v314.0.7/full/'
const MAX_PRINTED = 2000
/** How long the first Python run may take to download and start Pyodide (about 10 MB). */
const LOAD_MS = 90_000

export interface RunOutcome extends TestRun {
  /** What the code printed while this test ran (print / console.log), shortened. */
  printed: string
}

export interface RunRequest {
  language: CodingLanguage
  code: string
  /** The function to call, in this language's naming. */
  functionName: string
  tests: unknown[][]
  timeLimitMs: number
  /** Called once Python is loaded and the tests start (the first Python run downloads it). */
  onStarted?: () => void
  onProgress?: (done: number) => void
}

export type Runner = (request: RunRequest) => Promise<RunOutcome[]>

type WorkerMessage =
  | { kind: 'loaded' }
  | { kind: 'ready' }
  | { kind: 'result'; index: number; output: string | null; error: string | null; ms: number; printed: string }
  | { kind: 'fatal'; error: string }

/**
 * The JavaScript harness. It runs inside the worker, so it must not use anything from this module:
 * its source text is copied into the worker as it is. Exported to be tested directly.
 */
export function jsHarness(
  code: string,
  functionName: string,
  tests: unknown[][],
  post: (message: WorkerMessage) => void,
  maxPrinted: number,
) {
  let printed = ''
  const keep = (...parts: unknown[]) => {
    const line = parts.map((part) => (typeof part === 'string' ? part : JSON.stringify(part))).join(' ')
    if (printed.length < maxPrinted) printed = (printed + line + '\n').slice(0, maxPrinted)
  }
  const sandboxConsole = { log: keep, info: keep, warn: keep, error: keep, debug: keep }
  let solve: unknown
  try {
    solve = new Function('console', `${code}\n;return typeof ${functionName} === 'function' ? ${functionName} : undefined;`)(
      sandboxConsole,
    )
  } catch (caught) {
    post({ kind: 'fatal', error: `${(caught as Error).name}: ${(caught as Error).message}` })
    return
  }
  if (typeof solve !== 'function') {
    post({ kind: 'fatal', error: `Define a function called ${functionName}.` })
    return
  }
  post({ kind: 'ready' })
  tests.forEach((args, index) => {
    printed = ''
    const started = performance.now()
    try {
      const value = (solve as (...a: unknown[]) => unknown)(...(JSON.parse(JSON.stringify(args)) as unknown[]))
      const output = JSON.stringify(value === undefined ? null : value)
      post({ kind: 'result', index, output, error: null, ms: performance.now() - started, printed })
    } catch (caught) {
      const error = caught instanceof Error ? `${caught.name}: ${caught.message}` : String(caught)
      post({ kind: 'result', index, output: null, error: error.slice(0, 400), ms: performance.now() - started, printed })
    }
  })
}

const JS_WORKER = `
const harness = ${jsHarness.toString()};
self.onmessage = (event) => {
  const { code, functionName, tests, maxPrinted } = event.data;
  harness(code, functionName, tests, (message) => self.postMessage(message), maxPrinted);
};
`

/** The Python harness, run by Pyodide: defines the code, then calls the function on each test. */
export const PY_HARNESS = `
import io, json, sys, time, traceback

def _run(code, name, tests_json, max_printed, post):
    space = {"__name__": "__main__"}
    try:
        exec(compile(code, "solution.py", "exec"), space)
    except BaseException as error:
        post(json.dumps({"kind": "fatal", "error": traceback.format_exception_only(type(error), error)[-1].strip()}))
        return
    solve = space.get(name)
    if not callable(solve):
        post(json.dumps({"kind": "fatal", "error": f"Define a function called {name}."}))
        return
    post(json.dumps({"kind": "ready"}))
    for index, args in enumerate(json.loads(tests_json)):
        printed = io.StringIO()
        sys.stdout = printed
        started = time.perf_counter()
        output, error = None, None
        try:
            output = json.dumps(solve(*args))
        except BaseException as caught:
            error = traceback.format_exception_only(type(caught), caught)[-1].strip()[:400]
        finally:
            sys.stdout = sys.__stdout__
        post(json.dumps({"kind": "result", "index": index, "output": output, "error": error,
                         "ms": (time.perf_counter() - started) * 1000, "printed": printed.getvalue()[:max_printed]}))
`

// A module worker: Pyodide no longer runs in classic workers.
const PY_WORKER = `
import { loadPyodide } from '${PYODIDE_URL}pyodide.mjs';
const ready = loadPyodide({ indexURL: '${PYODIDE_URL}' }).then(async (pyodide) => {
  pyodide.runPython(${JSON.stringify(PY_HARNESS)});
  self.postMessage({ kind: 'loaded' });
  return pyodide;
});
self.onmessage = async (event) => {
  const { code, functionName, tests, maxPrinted } = event.data;
  let pyodide;
  try {
    pyodide = await ready;
  } catch (error) {
    self.postMessage({ kind: 'fatal', error: 'Python could not be loaded. Check your connection and try again.' });
    return;
  }
  const post = (text) => self.postMessage(JSON.parse(text));
  pyodide.globals.get('_run')(code, functionName, JSON.stringify(tests), maxPrinted, post);
};
`

export type WorkerFactory = (language: CodingLanguage) => Worker

function workerFor(source: string, type: WorkerType): Worker {
  const url = URL.createObjectURL(new Blob([source], { type: 'text/javascript' }))
  const worker = new Worker(url, { type })
  URL.revokeObjectURL(url)
  return worker
}

const defaultFactory: WorkerFactory = (language) =>
  language === 'python' ? workerFor(PY_WORKER, 'module') : workerFor(JS_WORKER, 'classic')

/** Python takes seconds to load, so its worker is kept between runs (until a time-out stops it). */
let pythonWorker: Worker | null = null
/** Whether that worker has finished loading Python: until then, a run allows for the download. */
let pythonLoaded = false

function startPython(factory: WorkerFactory): Worker {
  const worker = factory('python')
  pythonWorker = worker
  pythonLoaded = false
  worker.addEventListener?.('message', (event: MessageEvent<WorkerMessage>) => {
    if (event.data?.kind === 'loaded' && worker === pythonWorker) pythonLoaded = true
  })
  return worker
}

/** Load Python ahead of time, so the first run does not wait for the download. */
export function warmUpPython(factory: WorkerFactory = defaultFactory) {
  if (!pythonWorker && typeof Worker !== 'undefined') startPython(factory)
}

export function createRunner(factory: WorkerFactory = defaultFactory): Runner {
  return ({ language, code, functionName, tests, timeLimitMs, onStarted, onProgress }) =>
    new Promise((resolve) => {
      const worker = language === 'python' ? (pythonWorker ?? startPython(factory)) : factory(language)
      const loading = language === 'python' && !pythonLoaded
      const results: (RunOutcome | null)[] = tests.map(() => null)
      let done = 0
      let timer: number | undefined

      const finish = (fill: string) => {
        window.clearTimeout(timer)
        worker.onmessage = null
        worker.onerror = null
        resolve(results.map((result) => result ?? { output: null, error: fill, ms: null, printed: '' }))
      }
      const stop = (fill: string) => {
        worker.terminate()
        if (worker === pythonWorker) pythonWorker = null
        finish(fill)
      }

      const limit = `Time limit exceeded (${Math.round(timeLimitMs / 1000)} s)`
      // Until the tests start: room for the first Python download, and a guard against code that
      // loops forever before the function is even defined.
      timer = window.setTimeout(() => stop(limit), timeLimitMs + (loading ? LOAD_MS : 0))

      worker.onmessage = (event: MessageEvent<WorkerMessage>) => {
        const message = event.data
        if (message.kind === 'loaded') return
        if (message.kind === 'fatal') {
          if (language === 'javascript') worker.terminate()
          finish(message.error)
        } else if (message.kind === 'ready') {
          onStarted?.()
          // The time limit counts from when the tests start, not while Python downloads.
          window.clearTimeout(timer)
          timer = window.setTimeout(() => stop(limit), timeLimitMs)
          if (tests.length === 0) finish('')
        } else {
          results[message.index] = {
            output: message.output,
            error: message.error,
            ms: Math.round(message.ms * 10) / 10,
            printed: message.printed,
          }
          done += 1
          onProgress?.(done)
          if (done === tests.length) {
            if (language === 'javascript') worker.terminate()
            finish('')
          }
        }
      }
      worker.onerror = (event) => {
        event.preventDefault?.()
        stop(event.message || 'The code could not run.')
      }
      worker.postMessage({ code, functionName, tests, maxPrinted: MAX_PRINTED })
    })
}

/** Whether a returned value matches the expected one, comparing JSON values (2.0 equals 2). */
export function sameValue(output: string | null, expected: unknown): boolean {
  if (output === null) return false
  try {
    return canonical(JSON.parse(output)) === canonical(expected)
  } catch {
    return false
  }
}

function canonical(value: unknown): string {
  const norm = (v: unknown): unknown => {
    if (typeof v === 'number') return Number.isInteger(v) ? v : Math.round(v * 1e6) / 1e6
    if (Array.isArray(v)) return v.map(norm)
    if (v && typeof v === 'object') {
      return Object.fromEntries(
        Object.keys(v as object)
          .sort()
          .map((key) => [key, norm((v as Record<string, unknown>)[key])]),
      )
    }
    return v
  }
  return JSON.stringify(norm(value))
}

/** How a list of arguments reads to a person, for example `nums = [3, 8], target = 11`. */
export function describeArgs(params: string[], args: unknown[]): string {
  return args.map((arg, index) => `${params[index] ?? `arg${index + 1}`} = ${JSON.stringify(arg)}`).join(', ')
}
