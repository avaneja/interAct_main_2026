import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { api } from '../api/client'
import type { CodingProblem } from '../api/types'
import type { MockedApi } from '../test/mockApi'
import { renderApp } from '../test/renderApp'

vi.mock('../api/client', async (importOriginal) =>
  (await import('../test/mockApi')).mockApiModule(importOriginal))
// No Web Workers or CodeMirror in the test DOM: a plain text box, and code that "runs" instantly.
vi.mock('../coding/runner', async (importOriginal) => ({
  ...(await importOriginal<typeof import('../coding/runner')>()),
  warmUpPython: () => {},
  createRunner: () => async (request: { tests: unknown[][] }) =>
    request.tests.map(() => ({ output: '3', error: null, ms: 1, printed: '' })),
}))
vi.mock('../coding/CodeEditor', () => ({
  default: ({ value, onChange, label }: { value: string; onChange: (v: string) => void; label: string }) => (
    <textarea aria-label={label} value={value} onChange={(event) => onChange(event.target.value)} />
  ),
}))

const mockedApi = api as unknown as MockedApi
const PROBLEM: CodingProblem & { topic: string } = {
  id: 'tree-max-depth', title: 'Maximum Depth of a Binary Tree', difficulty: 'beginner', topic: 'trees', tags: ['trees', 'dfs'],
  statement: 'Return the depth.', constraints: ['0 ≤ nodes'], kind: 'function', params: ['root'], types: ['tree'],
  returns: null, compare: 'exact', methods: [], function: { python: 'max_depth', javascript: 'maxDepth' },
  starter: { python: 'def max_depth(root):\n    pass\n', javascript: 'function maxDepth(root) {\n}\n' },
  examples: [{ args: [[3, 9, 20, null, null, 15, 7]], expected: 3, explanation: null }],
  hidden_inputs: [[[]], [[1]]], time_limit_ms: 10_000,
}

beforeEach(() => {
  localStorage.clear()
  mockedApi.practiceTopics.mockResolvedValue([
    { topic: 'trees', name: 'Trees', counts: { beginner: 5, intermediate: 5, advanced: 5 } },
    { topic: 'graphs', name: 'Graphs', counts: { beginner: 5, intermediate: 5, advanced: 5 } },
  ])
  mockedApi.practiceProblems.mockResolvedValue([
    { id: 'tree-max-depth', title: 'Maximum Depth of a Binary Tree', topic: 'trees', difficulty: 'beginner', tags: ['trees', 'dfs'] },
    { id: 'max-path-sum', title: 'Maximum Path Sum', topic: 'trees', difficulty: 'advanced', tags: ['trees', 'dfs'] },
  ])
  mockedApi.practiceProblem.mockResolvedValue(PROBLEM)
})

describe('practice', () => {
  it('lists a topic’s problems and filters them by level', async () => {
    const user = userEvent.setup()
    renderApp('/practice')

    await user.click(await screen.findByRole('button', { name: /Trees/ }))
    expect(await screen.findByRole('link', { name: /Maximum Path Sum/ })).toBeInTheDocument()
    expect(mockedApi.practiceProblems).toHaveBeenLastCalledWith('trees', expect.anything())

    await user.click(screen.getByRole('button', { name: 'Beginner' }))
    expect(screen.queryByRole('link', { name: /Maximum Path Sum/ })).not.toBeInTheDocument()
    expect(screen.getByRole('link', { name: /Maximum Depth/ })).toHaveAttribute('href', '/practice/tree-max-depth')
  })

  it('checks a solution against the hidden tests and shows the verdict', async () => {
    mockedApi.practiceCheck.mockResolvedValue({
      passed: 1, total: 2, results: [{ passed: true, error: null, ms: 1 }, { passed: false, error: null, ms: 1 }],
    })
    const user = userEvent.setup()
    renderApp('/practice/tree-max-depth')

    expect(await screen.findByRole('heading', { name: 'Maximum Depth of a Binary Tree' })).toBeInTheDocument()
    expect(screen.queryByLabelText(/about your approach/)).not.toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Check against hidden tests' }))

    await waitFor(() => expect(mockedApi.practiceCheck).toHaveBeenCalled())
    expect(mockedApi.practiceCheck.mock.calls[0]).toEqual(['tree-max-depth', {
      language: 'python', source: PROBLEM.starter.python,
      results: [{ output: '3', error: null, ms: 1 }, { output: '3', error: null, ms: 1 }],
    }])
    expect(await screen.findByText('Passed 1 of 2 hidden tests')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /All trees problems/ })).toHaveAttribute('href', '/practice?topic=trees')
  })
})
