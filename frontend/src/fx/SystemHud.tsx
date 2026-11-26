import { useEffect, useRef, useState } from 'react'
import { canAnimate } from './env'
import { scrollState } from './scrollState'

function clock(): string {
  return new Date().toLocaleTimeString([], { hour12: false })
}

/**
 * The thin instrument layer around the page: a scroll progress beam along the
 * top, system status bottom-left, scroll depth bottom-right. Decorative only.
 */
export default function SystemHud({ path }: { path: string }) {
  const [time, setTime] = useState(clock)
  const bar = useRef<HTMLDivElement>(null)
  const depth = useRef<HTMLSpanElement>(null)

  useEffect(() => {
    const timer = window.setInterval(() => setTime(clock()), 1000)
    return () => window.clearInterval(timer)
  }, [])

  useEffect(() => {
    if (!canAnimate()) return
    let frame = 0
    const tick = () => {
      const p = scrollState.progress
      if (bar.current) bar.current.style.transform = `scaleX(${p})`
      if (depth.current) depth.current.textContent = String(Math.round(p * 100)).padStart(3, '0')
      frame = requestAnimationFrame(tick)
    }
    frame = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(frame)
  }, [])

  return (
    <div aria-hidden className="pointer-events-none fixed inset-0 z-30 hidden md:block">
      <div ref={bar} className="absolute inset-x-0 top-0 h-px origin-left scale-x-0 bg-gradient-to-r from-neon via-plasma to-flare shadow-[0_0_10px_rgba(45,226,255,0.8)]" />
      <div className="hud-label absolute bottom-4 left-5 flex items-center gap-3 text-ink-faint">
        <span className="flex items-center gap-1.5 text-ok">
          <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-ok shadow-[0_0_8px_#3dffb0]" />
          sys.online
        </span>
        <span className="tabular-nums">{time}</span>
        <span className="max-w-[24ch] truncate normal-case tracking-[0.12em]">{path}</span>
      </div>
      <div className="hud-label absolute bottom-4 right-5 flex items-center gap-2 text-ink-faint">
        depth <span ref={depth} className="tabular-nums text-neon">000</span>%
      </div>
    </div>
  )
}
