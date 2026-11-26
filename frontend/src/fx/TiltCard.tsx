import { useEffect, useRef, type ReactNode } from 'react'
import { canAnimate, hasFinePointer } from './env'

/**
 * A panel that tilts toward the pointer in 3D with a spotlight that follows
 * it. Pure CSS variables, so React never re-renders on movement.
 */
export default function TiltCard({ children, className = '', as: Tag = 'div' }: { children: ReactNode; className?: string; as?: 'div' | 'li' }) {
  const ref = useRef<HTMLElement>(null)

  useEffect(() => {
    const el = ref.current
    if (!el || !canAnimate() || !hasFinePointer()) return
    const move = (event: PointerEvent) => {
      const box = el.getBoundingClientRect()
      const x = (event.clientX - box.left) / box.width
      const y = (event.clientY - box.top) / box.height
      el.style.setProperty('--rx', `${(0.5 - y) * 8}deg`)
      el.style.setProperty('--ry', `${(x - 0.5) * 10}deg`)
      el.style.setProperty('--mx', `${x * 100}%`)
      el.style.setProperty('--my', `${y * 100}%`)
      el.style.setProperty('--spot', '1')
    }
    const leave = () => {
      el.style.setProperty('--rx', '0deg')
      el.style.setProperty('--ry', '0deg')
      el.style.setProperty('--spot', '0')
    }
    el.addEventListener('pointermove', move)
    el.addEventListener('pointerleave', leave)
    return () => {
      el.removeEventListener('pointermove', move)
      el.removeEventListener('pointerleave', leave)
    }
  }, [])

  return (
    <Tag
      ref={ref as never}
      className={`surface group/tilt overflow-hidden transition-transform duration-500 ease-out [transform:perspective(1000px)_rotateX(var(--rx,0deg))_rotateY(var(--ry,0deg))] ${className}`}
    >
      <span
        aria-hidden
        className="pointer-events-none absolute inset-0 -z-10 opacity-[var(--spot,0)] transition-opacity duration-500 [background:radial-gradient(420px_circle_at_var(--mx,50%)_var(--my,50%),rgba(45,226,255,0.13),transparent_60%)]"
      />
      {children}
    </Tag>
  )
}
