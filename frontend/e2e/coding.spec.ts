import { expect, test, type Page } from '@playwright/test'

// A coding problem inside the call, in real Chrome: the editor (CodeMirror) opens, JavaScript runs in
// a Web Worker and Python in Pyodide (downloaded from its CDN on the first run), and the server grades
// the hidden tests. The rest of the interview uses the fake LLM.

const WRONG_JS = 'function pairWithSum(nums, target) {\n  return [0, 0];\n}\n'
const RIGHT_PY = [
  'def pair_with_sum(nums, target):',
  '    seen = {}',
  '    for i, n in enumerate(nums):',
  '        if target - n in seen:',
  '            return [seen[target - n], i]',
  '        seen[n] = i',
  '',
].join('\n')
const ANSWER = 'A detailed answer that covers the idea, an example, and one trade-off worth weighing.'

async function startInterview(page: Page): Promise<string> {
  await page.goto('/')
  expect((await page.request.post('/api/v1/auth/dev/login')).status()).toBe(204)
  const api = page.request
  const session = await (await api.post('/api/v1/sessions', { data: { input_model: 'TOPIC' } })).json()
  const base = `/api/v1/sessions/${session.id}`
  // Arrays and hashing at beginner level, naming the problem: the bank's best match is "Pair With a Target Sum".
  await api.put(`${base}/context`, {
    data: { input_model: 'TOPIC', topic: 'Arrays and hashing', subtopics: ['pair with a target sum'] },
  })
  await api.put(`${base}/config`, {
    data: { question_type: 'DIRECT', difficulty: 'beginner', question_count: 5, adaptive: false, coding_questions: 1 },
  })
  expect((await api.post(`${base}/confirm`)).ok()).toBe(true)
  expect((await api.post(`${base}/start`)).ok()).toBe(true)
  return session.id
}

async function replaceCode(page: Page, code: string) {
  const editor = page.locator('.cm-content')
  await editor.click()
  await page.keyboard.press('ControlOrMeta+A')
  // Inserted in one go, as a paste would be: no auto-indent or auto-closed brackets.
  await page.keyboard.insertText(code)
}

async function sendTyped(page: Page, text: string) {
  await page.getByLabel('Your answer').fill(text)
  await page.getByRole('button', { name: 'Send answer' }).click()
}

test('a coding problem: run the examples in JavaScript and Python, submit, and see it in the report', async ({ page }) => {
  test.setTimeout(180_000)
  const id = await startInterview(page)
  await page.goto(`/sessions/${id}/interview`)
  await page.getByText('Type my answers').click()
  await page.getByRole('button', { name: 'Join interview' }).click()

  await expect(page.getByText('Getting started', { exact: true })).toBeVisible()
  await sendTyped(page, 'I study computer science and I am preparing for internships.')
  await expect(page.getByText('Question 1 of 5', { exact: true })).toBeVisible()
  await sendTyped(page, ANSWER)
  await expect(page.getByText('Question 2 of 5', { exact: true })).toBeVisible()
  await sendTyped(page, ANSWER)

  // Question 3 is the coding problem: the editor pops up with the statement and examples.
  const workspace = page.getByRole('region', { name: 'Coding problem: Pair With a Target Sum' })
  await expect(workspace).toBeVisible()
  await expect(workspace.getByText('nums = [3,8,11,5], target = 13')).toBeVisible()
  await expect(page.locator('p[aria-live=polite]').filter({ hasText: 'This one is a coding problem' })).toBeVisible()
  await expect(page.getByLabel('Your camera')).toBeVisible()

  // JavaScript, wrong: the examples fail, with what was expected.
  await workspace.getByLabel('Language').selectOption('javascript')
  await replaceCode(page, WRONG_JS)
  await workspace.getByRole('button', { name: 'Run examples' }).click()
  await expect(workspace.getByText('0 of 2 examples passed')).toBeVisible()
  await expect(workspace.getByText('Expected [1,3], got [0,0]')).toBeVisible()

  // Python, right: Pyodide downloads on the first run, then the examples pass.
  await workspace.getByLabel('Language').selectOption('python')
  await replaceCode(page, RIGHT_PY)
  await workspace.getByRole('button', { name: 'Run examples' }).click()
  await expect(workspace.getByText('2 of 2 examples passed')).toBeVisible({ timeout: 120_000 })

  // An endless loop is stopped at the time limit instead of freezing the call.
  await replaceCode(page, 'def pair_with_sum(nums, target):\n    while True:\n        pass\n')
  await workspace.getByRole('button', { name: 'Run examples' }).click()
  await expect(workspace.getByText('Time limit exceeded (10 s)').first()).toBeVisible({ timeout: 30_000 })

  await replaceCode(page, RIGHT_PY)
  await workspace.getByLabel(/Tell Maya about your approach/).fill(
    'I keep a hash map of values I have seen, so it is one pass: O(n) time and O(n) space.',
  )
  await workspace.getByRole('button', { name: 'Submit solution' }).click()

  // Python reloads after the time-out, then the hidden tests run and the call moves on.
  await expect(page.getByText('Question 4 of 5', { exact: true })).toBeVisible({ timeout: 120_000 })
  await expect(workspace).toBeHidden()

  await page.getByRole('toolbar', { name: 'Call controls' }).getByRole('button', { name: 'End interview' }).click()
  await page.getByRole('button', { name: 'Yes, end now' }).click()
  await expect(page).toHaveURL(`/sessions/${id}/report`)

  const entry = page.locator('details').filter({ hasText: 'Question 3 · Coding problem' })
  await entry.locator('summary').click()
  // Every hidden test passed, the code is shown, and correctness is scored from the tests.
  await expect(entry.getByText(/^Passed (\d+) of \1 hidden tests$/)).toBeVisible()
  await expect(entry.getByText(/seen\[n\] = i/)).toBeVisible()
  const correctness = entry.getByRole('listitem').filter({ hasText: 'correctness' })
  await expect(correctness.getByText('3/3')).toBeVisible()
  await expect(correctness.getByText(/^Passed (\d+) of \1 hidden tests\.$/)).toBeVisible()
})

test('practice: browse to a tree problem, solve it in Python and pass every hidden test', async ({ page }) => {
  test.setTimeout(120_000)
  await page.goto('/')
  expect((await page.request.post('/api/v1/auth/dev/login')).status()).toBe(204)
  await page.goto('/practice')
  await page.getByRole('button', { name: /^Trees/ }).click()
  await page.getByRole('button', { name: 'Beginner' }).click()
  await page.getByRole('link', { name: /Maximum Depth of a Binary Tree/ }).click()

  const workspace = page.getByRole('region', { name: 'Coding problem: Maximum Depth of a Binary Tree' })
  await expect(workspace).toBeVisible()
  // The starter code describes TreeNode; the function gets real nodes.
  await expect(page.locator('.cm-content')).toContainText('class TreeNode')
  await replaceCode(page, 'def max_depth(root):\n    return 1 + max(max_depth(root.left), max_depth(root.right)) if root else 0\n')
  await workspace.getByRole('button', { name: 'Run examples' }).click()
  await expect(workspace.getByText(/^(\d+) of \1 examples passed$/)).toBeVisible({ timeout: 90_000 })
  await workspace.getByRole('button', { name: 'Check against hidden tests' }).click()
  await expect(workspace.getByText(/^Accepted: Passed (\d+) of \1 hidden tests$/)).toBeVisible({ timeout: 60_000 })
})
