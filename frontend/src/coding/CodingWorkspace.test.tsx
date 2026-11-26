import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import type { CodingProblem } from '../api/types'
import type { CodeEditorProps } from './CodeEditor'
import CodingWorkspace from './CodingWorkspace'
import type { Runner } from './runner'

const PROBLEM: CodingProblem = {
  id: 'pair-with-sum',
  title: 'Pair With a Target Sum',
  difficulty: 'beginner',
  tags: ['arrays', 'hashing'],
  statement: 'Return the positions `[i, j]` of two numbers that add up to `target`.',
  constraints: ['2 ≤ len(nums)'],
  params: ['nums', 'target'],
  kind: 'function', types: [null, null], returns: null, compare: 'exact', methods: [],
  function: { python: 'pair_with_sum', javascript: 'pairWithSum' },
  starter: { python: 'def pair_with_sum(nums, target):\n    pass\n', javascript: 'function pairWithSum(nums, target) {\n}\n' },
  examples: [
    { args: [[3, 8, 11, 5], 13], expected: [1, 3], explanation: '8 + 5 = 13.' },
    { args: [[4, 4], 8], expected: [0, 1], explanation: null },
  ],
  hidden_inputs: [[[1, 2], 3], [[0, 0], 0], [[5, 6], 11]],
  time_limit_ms: 10_000,
}

/** A plain text box in place of CodeMirror, which needs a real browser layout. */
function TextEditor({ value, onChange, label }: CodeEditorProps) {
  return <textarea aria-label={label} value={value} onChange={(event) => onChange(event.target.value)} />
}

function setup(runner: Runner, onSubmit = vi.fn()) {
  render(
    <CodingWorkspace
      draftKey="q-3"
      problem={PROBLEM}
      label="Question 3 of 5"
      interviewerName="Maya"
      sending={false}
      onSubmit={onSubmit}
      runner={runner}
      Editor={TextEditor}
    />,
  )
  return { onSubmit, user: userEvent.setup() }
}

beforeEach(() => localStorage.clear())

describe('the coding workspace', () => {
  it('shows the problem, its examples and the starter code', () => {
    setup(vi.fn())
    expect(screen.getByRole('heading', { name: 'Pair With a Target Sum' })).toBeInTheDocument()
    expect(screen.getByText('nums = [3,8,11,5], target = 13')).toBeInTheDocument()
    expect(screen.getByText('8 + 5 = 13.')).toBeInTheDocument()
    expect(screen.getByLabelText('Python 3 code')).toHaveValue(PROBLEM.starter.python)
  })

  it('runs the examples and shows which passed', async () => {
    const runner = vi.fn<Runner>().mockResolvedValue([
      { output: '[1, 3]', error: null, ms: 0.4, printed: '' },
      { output: '[1, 0]', error: null, ms: 0.2, printed: '' },
    ])
    const { user } = setup(runner)

    await user.click(screen.getByRole('button', { name: 'Run examples' }))

    expect(runner).toHaveBeenCalledWith(expect.objectContaining({
      language: 'python', functionName: 'pair_with_sum', tests: [PROBLEM.examples[0].args, PROBLEM.examples[1].args],
    }))
    expect(await screen.findByText('1 of 2 examples passed')).toBeInTheDocument()
    expect(screen.getByText('Expected [0,1], got [1, 0]')).toBeInTheDocument()
  })

  it('submits the code with its hidden-test results and the explanation', async () => {
    const runner = vi.fn<Runner>().mockResolvedValue(
      PROBLEM.hidden_inputs.map(() => ({ output: '[0, 1]', error: null, ms: 1, printed: 'ignored' })),
    )
    const { user, onSubmit } = setup(runner)
    const editor = screen.getByLabelText('Python 3 code')
    await user.clear(editor)
    await user.click(editor)
    await user.paste('def pair_with_sum(nums, target): return [0, 1]')
    await user.type(screen.getByLabelText(/Tell Maya about your approach/), 'A hash map, O(n).')

    await user.click(screen.getByRole('button', { name: 'Submit solution' }))

    await waitFor(() => expect(onSubmit).toHaveBeenCalled())
    expect(runner).toHaveBeenCalledWith(expect.objectContaining({ tests: PROBLEM.hidden_inputs }))
    const [code, explanation] = onSubmit.mock.calls[0]
    expect(code).toEqual({
      language: 'python',
      source: 'def pair_with_sum(nums, target): return [0, 1]',
      results: PROBLEM.hidden_inputs.map(() => ({ output: '[0, 1]', error: null, ms: 1 })),
    })
    expect(explanation).toBe('A hash map, O(n).')
  })

  it('switches language with its own starter code, and keeps unsent code after a reload', async () => {
    const { user } = setup(vi.fn())
    await user.selectOptions(screen.getByLabelText('Language'), 'javascript')
    expect(screen.getByLabelText('JavaScript code')).toHaveValue(PROBLEM.starter.javascript)
    expect(screen.getByText('pairWithSum(nums, target)')).toBeInTheDocument()
    await user.type(screen.getByLabelText('JavaScript code'), '// mine')
    expect(localStorage.getItem('interact:draft:q-3:javascript')).toContain('// mine')
    expect(localStorage.getItem('interact:draft:q-3:language')).toBe('javascript')
  })
})
