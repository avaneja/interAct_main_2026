import { useEffect, useState } from 'react'
import { canAnimate } from './env'

const GLYPHS = '01<>/\\[]{}#*+=?ABCDEFXYZ$%&'

function scramble(text: string, revealed: number): string {
  let out = text.slice(0, revealed)
  for (let i = revealed; i < text.length; i++) {
    out += text[i] === ' ' ? ' ' : GLYPHS[Math.floor(Math.random() * GLYPHS.length)]
  }
  return out
}

/**
 * Text that decodes itself from machine glyphs, left to right. The real text
 * is always in the page (only hidden while decoding), so screen readers,
 * search and tests read it as normal; the glyph layer is decorative.
 */
export default function DecryptText({
  text,
  className = '',
  delay = 0,
  duration = 900,
}: {
  text: string
  className?: string
  delay?: number
  duration?: number
}) {
  const [glyphs, setGlyphs] = useState<string | null>(() => (canAnimate() ? scramble(text, 0) : null))
  const [shown, setShown] = useState(text)

  // A new text decodes again.
  if (shown !== text) {
    setShown(text)
    setGlyphs(canAnimate() ? scramble(text, 0) : null)
  }

  useEffect(() => {
    if (!canAnimate()) return
    let frame = 0
    let start = 0
    let lastSwap = 0
    const tick = (now: number) => {
      if (!start) start = now
      const t = (now - start - delay) / duration
      if (t >= 1) {
        setGlyphs(null)
        return
      }
      // Swap glyphs about 30 times a second: fast enough to shimmer, cheap enough to ignore.
      if (now - lastSwap > 33) {
        lastSwap = now
        const eased = t <= 0 ? 0 : 1 - Math.pow(1 - t, 3)
        setGlyphs(scramble(text, Math.floor(text.length * eased)))
      }
      frame = requestAnimationFrame(tick)
    }
    frame = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(frame)
  }, [text, delay, duration])

  return (
    <span className="relative inline-block">
      <span className={className} style={glyphs === null ? undefined : { opacity: 0 }}>
        {text}
      </span>
      {glyphs !== null && (
        <span aria-hidden className={`absolute inset-0 ${className}`}>
          {glyphs}
        </span>
      )}
    </span>
  )
}
