import { useEffect, useRef, useState } from 'react'
import { canAnimate, hasFinePointer } from './env'

const INTERACTIVE = 'a, button, [role="button"], label, select, summary, input[type="checkbox"], input[type="radio"], input[type="file"]'
const TEXT = 'input:not([type="checkbox"]):not([type="radio"]):not([type="file"]), textarea'

/**
 * A targeting reticle that trails the pointer: a precise dot and a lagging
 * ring that locks onto anything clickable. The system cursor stays, so text
 * fields and accessibility tools behave as usual.
 */
export default function Cursor() {
  const [enabled] = useState(() => canAnimate() && hasFinePointer())
  const dot = useRef<HTMLDivElement>(null)
  const ring = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!enabled || !dot.current || !ring.current) return
    const dotEl = dot.current
    const ringEl = ring.current
    let x = -100
    let y = -100
    let rx = x
    let ry = y
    let frame = 0
    let visible = false

    const show = (on: boolean) => {
      visible = on
      dotEl.style.opacity = ringEl.style.opacity = on ? '1' : '0'
    }
    const move = (event: PointerEvent) => {
      if (event.pointerType !== 'mouse') return
      x = event.clientX
      y = event.clientY
      if (!visible) {
        rx = x
        ry = y
        show(true)
      }
    }
    const over = (event: PointerEvent) => {
      const target = event.target as Element | null
      ringEl.dataset.state = target?.closest?.(TEXT) ? 'text' : target?.closest?.(INTERACTIVE) ? 'hover' : 'idle'
    }
    const down = () => (ringEl.dataset.down = 'true')
    const up = () => (ringEl.dataset.down = 'false')
    const leave = () => show(false)
    const tick = () => {
      rx += (x - rx) * 0.2
      ry += (y - ry) * 0.2
      dotEl.style.transform = `translate3d(${x}px, ${y}px, 0)`
      ringEl.style.transform = `translate3d(${rx}px, ${ry}px, 0)`
      frame = requestAnimationFrame(tick)
    }

    window.addEventListener('pointermove', move, { passive: true })
    window.addEventListener('pointerover', over, { passive: true })
    window.addEventListener('pointerdown', down)
    window.addEventListener('pointerup', up)
    document.documentElement.addEventListener('pointerleave', leave)
    frame = requestAnimationFrame(tick)
    return () => {
      cancelAnimationFrame(frame)
      window.removeEventListener('pointermove', move)
      window.removeEventListener('pointerover', over)
      window.removeEventListener('pointerdown', down)
      window.removeEventListener('pointerup', up)
      document.documentElement.removeEventListener('pointerleave', leave)
    }
  }, [enabled])

  if (!enabled) return null
  return (
    <>
      <div ref={ring} aria-hidden data-state="idle" className="group pointer-events-none fixed left-0 top-0 z-[90] opacity-0 transition-opacity duration-300">
        <span className="absolute left-0 top-0 block h-9 w-9 -translate-x-1/2 -translate-y-1/2 rounded-full border border-neon/50 transition-all duration-300 ease-out group-data-[state=hover]:h-14 group-data-[state=hover]:w-14 group-data-[state=hover]:border-neon group-data-[state=hover]:bg-neon/10 group-data-[state=hover]:shadow-[0_0_24px_rgba(45,226,255,0.45)] group-data-[state=text]:h-7 group-data-[state=text]:w-1 group-data-[state=text]:rounded-sm group-data-[state=text]:border-neon/80 group-data-[down=true]:scale-75" />
        <span className="absolute left-0 top-0 block h-12 w-12 -translate-x-1/2 -translate-y-1/2 rounded-full border border-dashed border-plasma/40 opacity-0 transition-opacity duration-300 animate-spin-slow group-data-[state=hover]:opacity-100" />
      </div>
      <div ref={dot} aria-hidden className="pointer-events-none fixed left-0 top-0 z-[91] opacity-0">
        <span className="absolute left-0 top-0 block h-1.5 w-1.5 -translate-x-1/2 -translate-y-1/2 rounded-full bg-neon shadow-[0_0_10px_2px_rgba(45,226,255,0.8)]" />
      </div>
    </>
  )
}
