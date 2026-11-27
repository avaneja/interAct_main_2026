import { afterEach, describe, expect, it, vi } from 'vitest'
import { createRunner, describeArgs, jsHarness, sameValue, type WorkerFactory } from './runner'

type Message = Parameters<Parameters<typeof jsHarness>[3]>[0]

function harness(code: string, name: string, tests: unknown[][]) {
  const messages: Message[] = []
  jsHarness(code, name, tests, (message) => messages.push(message), 2000)
  return messages
}

/** A worker that runs the JavaScript harness in this thread, or never answers (to test the time limit). */
function fakeWorkers(mode: 'run' | 'hang' = 'run'): { factory: WorkerFactory; terminated: () => number } {
  let terminated = 0
  const factory: WorkerFactory = () => {
    const worker = {
      onmessage: null as ((event: MessageEvent) => void) | null,
      onerror: null,
      postMessage({ code, functionName, tests }: { code: string; functionName: string; tests: unknown[][] }) {
        if (mode === 'hang') return
        queueMicrotask(() =>
          jsHarness(code, functionName, tests, (data) => worker.onmessage?.({ data } as MessageEvent), 2000),
        )
      },
      terminate: () => {
        terminated += 1
      },
    }
    return worker as unknown as Worker
  }
  return { factory, terminated: () => terminated }
}

afterEach(() => vi.useRealTimers())

describe('the JavaScript harness', () => {
  it('calls the function on each test and returns JSON', () => {
    const messages = harness('function add(a, b) { return a + b }', 'add', [[1, 2], [5, -5]])
    expect(messages[0]).toEqual({ kind: 'ready' })
    expect(messages.slice(1).map((m) => m.kind === 'result' && m.output)).toEqual(['3', '0'])
  })

  it('reports an error for one test without stopping the others', () => {
    const messages = harness('function f(x) { if (x < 0) throw new RangeError("negative"); return x }', 'f', [[-1], [2]])
    expect(messages[1]).toMatchObject({ kind: 'result', output: null, error: 'RangeError: negative' })
    expect(messages[2]).toMatchObject({ kind: 'result', output: '2', error: null })
  })

  it('says when the function is missing or the code does not parse', () => {
    expect(harness('const g = 1', 'f', [[1]])).toEqual([{ kind: 'fatal', error: 'Define a function called f.' }])
    expect(harness('function f( {', 'f', [[1]])[0]).toMatchObject({ kind: 'fatal' })
  })

  it('keeps what the code logs, and gives each test its own copy of the arguments', () => {
    const messages = harness('function f(xs) { console.log("got", xs); xs.push(9); return xs.length }', 'f', [[[1]], [[1]]])
    expect(messages[1]).toMatchObject({ output: '2', printed: 'got [1]\n' })
    expect(messages[2]).toMatchObject({ output: '2' })
  })

  it('turns undefined into null', () => {
    expect(harness('function f() {}', 'f', [[]])[1]).toMatchObject({ output: 'null' })
  })
})

describe('the runner', () => {
  it('collects every result and stops the JavaScript worker', async () => {
    const workers = fakeWorkers()
    const progress: number[] = []
    const results = await createRunner(workers.factory)({
      language: 'javascript', code: 'function sq(x) { return x * x }', functionName: 'sq', tests: [[2], [3]],
      timeLimitMs: 1000, onProgress: (done) => progress.push(done),
    })
    expect(results.map((r) => r.output)).toEqual(['4', '9'])
    expect(progress).toEqual([1, 2])
    expect(workers.terminated()).toBe(1)
  })

  it('stops code that runs past the time limit and marks the tests as timed out', async () => {
    vi.useFakeTimers()
    const workers = fakeWorkers('hang')
    const pending = createRunner(workers.factory)({
      language: 'javascript', code: 'while (true) {}', functionName: 'f', tests: [[1], [2]], timeLimitMs: 2000,
    })
    await vi.advanceTimersByTimeAsync(2001)
    const results = await pending
    expect(results.map((r) => r.error)).toEqual(['Time limit exceeded (2 s)', 'Time limit exceeded (2 s)'])
    expect(workers.terminated()).toBe(1)
  })

  it('fills every test with the reason when the code cannot run', async () => {
    const results = await createRunner(fakeWorkers().factory)({
      language: 'javascript', code: 'let x = 1', functionName: 'f', tests: [[1]], timeLimitMs: 1000,
    })
    expect(results).toEqual([{ output: null, error: 'Define a function called f.', ms: null, printed: '' }])
  })
})

describe('comparing results', () => {
  it('compares JSON values, not text', () => {
    expect(sameValue('[1, 2]', [1, 2])).toBe(true)
    expect(sameValue('2.0', 2)).toBe(true)
    expect(sameValue('{"b":1,"a":2}', { a: 2, b: 1 })).toBe(true)
    expect(sameValue('true', 1)).toBe(false)
    expect(sameValue(null, null)).toBe(false)
    expect(sameValue('not json', 'x')).toBe(false)
  })

  it('describes arguments by parameter name', () => {
    expect(describeArgs(['nums', 'target'], [[3, 8], 11])).toBe('nums = [3,8], target = 11')
  })
})

describe('trees, linked lists and design problems', () => {
  it('builds TreeNode arguments from lists and turns a returned tree back into a list', () => {
    const code = 'function mirror(root) { if (!root) return null; [root.left, root.right] = [mirror(root.right), mirror(root.left)]; return root }'
    const messages: Message[] = []
    jsHarness(code, 'mirror', [[[1, 2, 3, null, 4]], [[]]], (m) => messages.push(m), 2000,
      { kind: 'function', types: ['tree'], returns: 'tree' })
    expect(messages.slice(1).map((m) => m.kind === 'result' && m.output)).toEqual(['[1,3,2,null,null,4]', '[]'])
  })

  it('passes linked lists as ListNode chains, and the code can build its own nodes', () => {
    const code = 'function reverse(head) { let prev = null; while (head) { prev = new ListNode(head.val, prev); head = head.next } return prev }'
    const messages: Message[] = []
    jsHarness(code, 'reverse', [[[1, 2, 3]]], (m) => messages.push(m), 2000,
      { kind: 'function', types: ['linked_list'], returns: 'linked_list' })
    expect(messages[1]).toMatchObject({ output: '[3,2,1]' })
  })

  it('runs a design problem as a list of operations, with camelCase method names in JavaScript', () => {
    const code = 'class MinStack { constructor() { this.s = [] } push(v) { this.s.push(v) } getMin() { return Math.min(...this.s) } }'
    const messages: Message[] = []
    jsHarness(code, 'MinStack', [[['MinStack', 'push', 'push', 'get_min'], [[], [5], [2], []]]], (m) => messages.push(m), 2000,
      { kind: 'design', types: [], returns: null })
    expect(messages[1]).toMatchObject({ output: '[null,null,null,2]' })
  })

  it('compares answers in any order when the problem allows it', () => {
    expect(sameValue('[[2,1],[3]]', [[3], [1, 2]], 'any_order_nested')).toBe(true)
    expect(sameValue('[[2,1],[3]]', [[3], [1, 2]], 'any_order')).toBe(false)
    expect(sameValue('[3,1,2]', [1, 2, 3], 'any_order')).toBe(true)
  })
})
