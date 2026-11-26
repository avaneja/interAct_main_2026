import { useEffect, useState } from 'react'
import { canAnimate } from './env'
import LogoMark from './LogoMark'

const KEY = 'interact.booted'
const LINES = [
  'linking neural interface',
  'loading interviewer: maya',
  'calibrating rubric engine',
  'voice synthesis on standby',
]

function bootedThisSession(): boolean {
  try {
    return sessionStorage.getItem(KEY) === '1'
  } catch {
    return true
  }
}

/**
 * A short start-up sequence, once per browser session: the mark, the system
 * checks, a progress bar, then the screen opens upward onto the scene. It
 * never blocks clicks and is skipped for reduced motion.
 */
export default function BootSequence() {
  const [phase, setPhase] = useState<'boot' | 'open' | 'done'>(() => (canAnimate() && !bootedThisSession() ? 'boot' : 'done'))

  useEffect(() => {
    if (phase === 'done') return
    try {
      sessionStorage.setItem(KEY, '1')
    } catch {
      // Shown again next time; harmless.
    }
    const open = window.setTimeout(() => setPhase('open'), 1700)
    const done = window.setTimeout(() => setPhase('done'), 2600)
    return () => {
      window.clearTimeout(open)
      window.clearTimeout(done)
    }
  }, [phase])

  if (phase === 'done') return null
  return (
    <div
      aria-hidden
      className="pointer-events-none fixed inset-0 z-[100] flex items-center justify-center bg-void transition-[clip-path] duration-[900ms] ease-[cubic-bezier(0.83,0,0.17,1)]"
      style={{ clipPath: phase === 'open' ? 'inset(0 0 100% 0)' : 'inset(0 0 0 0)' }}
    >
      <div className="bg-grid absolute inset-0 opacity-40" />
      <div className="relative w-[min(22rem,80vw)]">
        <div className="flex items-center gap-3">
          <LogoMark size={44} />
          <div>
            <p className="font-display text-2xl font-semibold tracking-[0.3em] text-ink">INTERACT</p>
            <p className="hud-label text-ink-faint">neural interview system</p>
          </div>
        </div>
        <ul className="mt-6 space-y-1.5 font-mono text-[0.7rem] text-ink-dim">
          {LINES.map((line, index) => (
            <li
              key={line}
              className="flex justify-between opacity-0"
              style={{ animation: `boot-line 0.3s ${0.2 + index * 0.28}s forwards` }}
            >
              <span>› {line}</span>
              <span className="text-ok">ok</span>
            </li>
          ))}
        </ul>
        <div className="mt-5 h-px w-full overflow-hidden bg-line">
          <div className="h-full origin-left bg-neon shadow-[0_0_12px_rgba(45,226,255,0.9)]" style={{ animation: 'boot-bar 1.5s cubic-bezier(0.65,0,0.35,1) forwards' }} />
        </div>
      </div>
      <style>{`
        @keyframes boot-line { from { opacity: 0; transform: translateX(-6px) } to { opacity: 1; transform: none } }
        @keyframes boot-bar { from { transform: scaleX(0) } to { transform: scaleX(1) } }
      `}</style>
    </div>
  )
}
