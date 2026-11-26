import { javascript } from '@codemirror/lang-javascript'
import { python } from '@codemirror/lang-python'
import { indentUnit } from '@codemirror/language'
import { Compartment, EditorState } from '@codemirror/state'
import { oneDark } from '@codemirror/theme-one-dark'
import { EditorView, keymap } from '@codemirror/view'
import { indentWithTab } from '@codemirror/commands'
import { basicSetup } from 'codemirror'
import { useEffect, useRef } from 'react'
import type { CodingLanguage } from '../api/types'

export interface CodeEditorProps {
  value: string
  language: CodingLanguage
  onChange: (value: string) => void
  /** The editor's accessible name. */
  label: string
}

const languageOf = (language: CodingLanguage) => (language === 'python' ? python() : javascript())

/**
 * A code editor (CodeMirror 6): syntax highlighting, line numbers, bracket matching and
 * indentation. Tab indents; Escape then Tab moves focus on, as CodeMirror recommends.
 * Loaded only when a coding problem is shown, so other pages never download it.
 */
export default function CodeEditor({ value, language, onChange, label }: CodeEditorProps) {
  const host = useRef<HTMLDivElement>(null)
  const view = useRef<EditorView | null>(null)
  const languageSlot = useRef(new Compartment())
  const changed = useRef(onChange)

  useEffect(() => {
    changed.current = onChange
  }, [onChange])

  useEffect(() => {
    if (!host.current) return
    const editor = new EditorView({
      parent: host.current,
      state: EditorState.create({
        doc: value,
        extensions: [
          basicSetup,
          keymap.of([indentWithTab]),
          indentUnit.of(language === 'python' ? '    ' : '  '),
          languageSlot.current.of(languageOf(language)),
          oneDark,
          EditorView.contentAttributes.of({ 'aria-label': label }),
          EditorView.theme({ '&': { height: '100%', fontSize: '14px' }, '.cm-scroller': { fontFamily: 'var(--font-mono, monospace)' } }),
          EditorView.updateListener.of((update) => {
            if (update.docChanged) changed.current(update.state.doc.toString())
          }),
        ],
      }),
    })
    view.current = editor
    return () => {
      editor.destroy()
      view.current = null
    }
    // Created once; the language and text are updated below without losing the cursor.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  useEffect(() => {
    view.current?.dispatch({ effects: languageSlot.current.reconfigure(languageOf(language)) })
  }, [language])

  useEffect(() => {
    const editor = view.current
    if (editor && editor.state.doc.toString() !== value) {
      editor.dispatch({ changes: { from: 0, to: editor.state.doc.length, insert: value } })
    }
  }, [value])

  return <div ref={host} className="h-full min-h-[18rem] overflow-hidden rounded-lg border border-line" />
}
