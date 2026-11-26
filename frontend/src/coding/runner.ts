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
  shape?: ProblemShape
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

/** How a problem's arguments and answer are shaped (see backend app/coding/structures.py). */
export interface ProblemShape {
  kind: 'function' | 'design'
  /** Per parameter: 'tree' or 'linked_list' (passed as TreeNode / ListNode), or null for a plain value. */
  types: (string | null)[]
  returns: string | null
}

export const PLAIN: ProblemShape = { kind: 'function', types: [], returns: null }

/**
 * The JavaScript harness. It runs inside the worker, so it must not use anything from this module:
 * its source text is copied into the worker as it is. Exported to be tested directly.
 *
 * Trees and linked lists arrive as lists and are built into TreeNode / ListNode objects (the same
 * classes the candidate's code can use); a returned tree or list is turned back into a list. A
 * design problem's test is [operations, arguments]: the class is built with the first arguments,
 * then each operation is called in turn, and the results are collected (null for the constructor).
 */
export function jsHarness(
  code: string,
  functionName: string,
  tests: unknown[][],
  post: (message: WorkerMessage) => void,
  maxPrinted: number,
  shape: ProblemShape = { kind: 'function', types: [], returns: null },
) {
  class TreeNode {
    val: unknown
    left: TreeNode | null
    right: TreeNode | null
    constructor(val: unknown = 0, left: TreeNode | null = null, right: TreeNode | null = null) {
      this.val = val
      this.left = left
      this.right = right
    }
  }
  class ListNode {
    val: unknown
    next: ListNode | null
    constructor(val: unknown = 0, next: ListNode | null = null) {
      this.val = val
      this.next = next
    }
  }
  const MAX_NODES = 100_000
  const buildTree = (values: unknown[] | null): TreeNode | null => {
    if (!values || values.length === 0 || values[0] === null) return null
    const root = new TreeNode(values[0])
    const queue: TreeNode[] = [root]
    let index = 1
    for (let head = 0; head < queue.length && index < values.length; head += 1) {
      const node = queue[head]
      for (const side of ['left', 'right'] as const) {
        if (index < values.length && values[index] !== null) {
          node[side] = new TreeNode(values[index])
          queue.push(node[side] as TreeNode)
        }
        index += 1
      }
    }
    return root
  }
  const treeValues = (root: TreeNode | null): unknown[] => {
    const out: unknown[] = []
    const queue: (TreeNode | null)[] = [root]
    let count = 0
    for (let head = 0; head < queue.length; head += 1) {
      const node = queue[head]
      if (node === null || node === undefined) {
        out.push(null)
        continue
      }
      count += 1
      if (count > MAX_NODES) throw new Error('the returned tree is too large')
      out.push(node.val)
      queue.push(node.left ?? null, node.right ?? null)
    }
    while (out.length && out[out.length - 1] === null) out.pop()
    return out
  }
  const buildList = (values: unknown[] | null): ListNode | null => {
    let head: ListNode | null = null
    for (const value of [...(values ?? [])].reverse()) head = new ListNode(value, head)
    return head
  }
  const listValues = (head: ListNode | null): unknown[] => {
    const out: unknown[] = []
    for (let node = head; node; node = node.next) {
      out.push(node.val)
      if (out.length > MAX_NODES) throw new Error('the returned list is too long, or has a cycle')
    }
    return out
  }
  const toArg = (value: unknown, kind: string | null) =>
    kind === 'tree' ? buildTree(value as unknown[])
    : kind === 'linked_list' ? buildList(value as unknown[])
    : kind === 'linked_lists' ? (value as unknown[][]).map(buildList)
    : value
  const fromResult = (value: unknown, kind: string | null) =>
    kind === 'tree' ? treeValues(value as TreeNode | null)
    : kind === 'linked_list' ? listValues(value as ListNode | null)
    : value === undefined ? null
    : value
  const camel = (name: string) => name.replace(/_([a-z])/g, (_, letter: string) => letter.toUpperCase())

  let printed = ''
  const keep = (...parts: unknown[]) => {
    const line = parts.map((part) => (typeof part === 'string' ? part : JSON.stringify(part))).join(' ')
    if (printed.length < maxPrinted) printed = (printed + line + '\n').slice(0, maxPrinted)
  }
  const sandboxConsole = { log: keep, info: keep, warn: keep, error: keep, debug: keep }
  let solve: unknown
  try {
    solve = new Function(
      'console',
      'TreeNode',
      'ListNode',
      `${code}\n;return typeof ${functionName} === 'function' ? ${functionName} : undefined;`,
    )(sandboxConsole, TreeNode, ListNode)
  } catch (caught) {
    post({ kind: 'fatal', error: `${(caught as Error).name}: ${(caught as Error).message}` })
    return
  }
  if (typeof solve !== 'function') {
    const what = shape.kind === 'design' ? 'a class' : 'a function'
    post({ kind: 'fatal', error: `Define ${what} called ${functionName}.` })
    return
  }
  post({ kind: 'ready' })
  tests.forEach((args, index) => {
    printed = ''
    const started = performance.now()
    try {
      const copied = JSON.parse(JSON.stringify(args)) as unknown[]
      let value: unknown
      if (shape.kind === 'design') {
        const [operations, values] = copied as [string[], unknown[][]]
        const Made = solve as new (...a: unknown[]) => Record<string, (...a: unknown[]) => unknown>
        const instance = new Made(...values[0])
        const out: unknown[] = [null]
        operations.slice(1).forEach((name, step) => {
          const method = instance[camel(name)]
          if (typeof method !== 'function') throw new TypeError(`${functionName} has no method ${camel(name)}`)
          const result = method.apply(instance, values[step + 1])
          out.push(result === undefined ? null : result)
        })
        value = out
      } else {
        const call = solve as (...a: unknown[]) => unknown
        value = fromResult(call(...copied.map((arg, i) => toArg(arg, shape.types[i] ?? null))), shape.returns)
      }
      post({ kind: 'result', index, output: JSON.stringify(value), error: null, ms: performance.now() - started, printed })
    } catch (caught) {
      const error = caught instanceof Error ? `${caught.name}: ${caught.message}` : String(caught)
      post({ kind: 'result', index, output: null, error: error.slice(0, 400), ms: performance.now() - started, printed })
    }
  })
}

const JS_WORKER = `
const harness = ${jsHarness.toString()};
self.onmessage = (event) => {
  const { code, functionName, tests, maxPrinted, shape } = event.data;
  harness(code, functionName, tests, (message) => self.postMessage(message), maxPrinted, shape);
};
`

/** The Python harness, run by Pyodide: defines the code, then calls the function on each test. */
export const PY_HARNESS = `
import io, json, sys, time, traceback
from collections import deque

MAX_NODES = 100000
# Every node built from a test or read back from a result. Unlinked after each test: Python frees a long
# chain of nodes recursively, which overflows WebAssembly's small stack (from about 1,200 nodes).
_nodes = []


def _unlink():
    for node in _nodes:
        for name in ("next", "left", "right"):
            if hasattr(node, name):
                setattr(node, name, None)
    _nodes.clear()


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right


class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next


def _build_tree(values):
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    _nodes.append(root)
    queue, index = deque([root]), 1
    while queue and index < len(values):
        node = queue.popleft()
        for side in ("left", "right"):
            if index < len(values) and values[index] is not None:
                child = TreeNode(values[index])
                _nodes.append(child)
                setattr(node, side, child)
                queue.append(child)
            index += 1
    return root


def _tree_values(root):
    out, queue, count = [], deque([root]), 0
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)
            continue
        count += 1
        if count > MAX_NODES:
            raise ValueError("the returned tree is too large")
        _nodes.append(node)
        out.append(node.val)
        queue.append(node.left)
        queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


def _build_list(values):
    head = None
    for value in reversed(values or []):
        head = ListNode(value, head)
        _nodes.append(head)
    return head


def _list_values(head):
    out = []
    while head is not None:
        _nodes.append(head)
        out.append(head.val)
        if len(out) > MAX_NODES:
            raise ValueError("the returned list is too long, or has a cycle")
        head = head.next
    return out


def _to_arg(value, kind):
    if kind == "linked_lists":
        return [_build_list(item) for item in value]
    return _build_tree(value) if kind == "tree" else _build_list(value) if kind == "linked_list" else value


def _from_result(value, kind):
    return _tree_values(value) if kind == "tree" else _list_values(value) if kind == "linked_list" else value


def _run(code, name, tests_json, max_printed, post, shape_json):
    shape = json.loads(shape_json)
    space = {"__name__": "__main__", "TreeNode": TreeNode, "ListNode": ListNode}
    try:
        exec(compile(code, "solution.py", "exec"), space)
    except BaseException as error:
        post(json.dumps({"kind": "fatal", "error": traceback.format_exception_only(type(error), error)[-1].strip()}))
        return
    solve = space.get(name)
    if not callable(solve):
        what = "a class" if shape["kind"] == "design" else "a function"
        post(json.dumps({"kind": "fatal", "error": f"Define {what} called {name}."}))
        return
    post(json.dumps({"kind": "ready"}))
    types = shape.get("types") or []
    for index, args in enumerate(json.loads(tests_json)):
        printed = io.StringIO()
        sys.stdout = printed
        started = time.perf_counter()
        output, error = None, None
        try:
            if shape["kind"] == "design":
                operations, values = args
                instance = solve(*values[0])
                result = [None]
                for op, call in zip(operations[1:], values[1:]):
                    result.append(getattr(instance, op)(*call))
            else:
                kinds = [types[i] if i < len(types) else None for i in range(len(args))]
                result = _from_result(solve(*[_to_arg(a, k) for a, k in zip(args, kinds)]), shape.get("returns"))
            output = json.dumps(result)
        except BaseException as caught:
            error = traceback.format_exception_only(type(caught), caught)[-1].strip()[:400]
        finally:
            sys.stdout = sys.__stdout__
            result = args = None
            _unlink()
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
  const { code, functionName, tests, maxPrinted, shape } = event.data;
  let pyodide;
  try {
    pyodide = await ready;
  } catch (error) {
    self.postMessage({ kind: 'fatal', error: 'Python could not be loaded. Check your connection and try again.' });
    return;
  }
  const post = (text) => self.postMessage(JSON.parse(text));
  pyodide.globals.get('_run')(code, functionName, JSON.stringify(tests), maxPrinted, post, JSON.stringify(shape));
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
  return ({ language, code, functionName, tests, timeLimitMs, shape = PLAIN, onStarted, onProgress }) =>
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
      worker.postMessage({ code, functionName, tests, maxPrinted: MAX_PRINTED, shape })
    })
}

export type Compare = 'exact' | 'any_order' | 'any_order_nested'

/** Whether a returned value matches the expected one, comparing JSON values (2.0 equals 2), and
 * ignoring order where the problem allows it (as the server does). */
export function sameValue(output: string | null, expected: unknown, compare: Compare = 'exact'): boolean {
  if (output === null) return false
  try {
    return canonical(JSON.parse(output), compare) === canonical(expected, compare)
  } catch {
    return false
  }
}

function canonical(value: unknown, compare: Compare): string {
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
  let normal = norm(value)
  if (compare !== 'exact' && Array.isArray(normal)) {
    const key = (item: unknown) => JSON.stringify(item)
    let items = normal
    if (compare === 'any_order_nested') {
      items = items.map((item) => (Array.isArray(item) ? [...item].sort((a, b) => (key(a) < key(b) ? -1 : key(a) > key(b) ? 1 : 0)) : item))
    }
    normal = [...items].sort((a, b) => (key(a) < key(b) ? -1 : key(a) > key(b) ? 1 : 0))
  }
  return JSON.stringify(normal)
}

/** How a list of arguments reads to a person, for example `nums = [3, 8], target = 11`. */
export function describeArgs(params: string[], args: unknown[]): string {
  return args.map((arg, index) => `${params[index] ?? `arg${index + 1}`} = ${JSON.stringify(arg)}`).join(', ')
}
