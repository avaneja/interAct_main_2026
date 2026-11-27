import { describe, expect, it } from 'vitest'
import { looksLikeCoding, styleLabel } from './labels'

describe('coding topics', () => {
  it('recognises a coding interview from its topic', () => {
    expect(looksLikeCoding('DSA for placements')).toBe(true)
    expect(looksLikeCoding('Data structures and algorithms')).toBe(true)
    expect(looksLikeCoding('Coding interview prep')).toBe(true)
    expect(looksLikeCoding('Operating systems')).toBe(false)
    expect(looksLikeCoding('Decoding transformers')).toBe(false)
  })

  it('labels coding questions', () => {
    expect(styleLabel('CODING')).toBe('Coding problem')
  })
})
