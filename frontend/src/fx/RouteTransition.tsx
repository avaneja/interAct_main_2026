import { useEffect, useRef } from 'react'
import { useLocation } from 'react-router'
import { canAnimate } from './env'

/**
 * Between pages a scan beam sweeps down the screen with a trailing veil,
 * while the WebGL camera flies to the next pose and the new page materialises.
 */
export default function RouteTransition() {
  const { pathname } = useLocation()
  const beam = useRef<HTMLDivElement>(null)
  const label = useRef<HTMLSpanElement>(null)
  const previous = useRef(pathname)

  useEffect(() => {
    if (previous.current === pathname) return
    previous.current = pathname
    if (!canAnimate() || !beam.current) return
    if (label.current) label.current.textContent = `route ▸ ${pathname}`
    beam.current.animate(
      [
        { transform: 'translateY(-5vh)', opacity: 0 },
        { opacity: 1, offset: 0.1 },
        { opacity: 1, offset: 0.75 },
        { transform: 'translateY(108vh)', opacity: 0 },
      ],
      { duration: 1000, easing: 'cubic-bezier(0.65, 0, 0.35, 1)' },
    )
  }, [pathname])

  return (
    <div aria-hidden className="pointer-events-none fixed inset-0 z-[70] overflow-hidden">
      <div ref={beam} className="absolute inset-x-0 top-0 h-0 opacity-0">
        <div className="absolute inset-x-0 bottom-0 h-[38vh] bg-gradient-to-b from-transparent via-neon/[0.03] to-neon/[0.12] backdrop-blur-[2px]" />
        <div className="absolute inset-x-0 top-0 h-px bg-neon shadow-[0_0_18px_3px_rgba(45,226,255,0.7)]" />
        <span ref={label} className="hud-label absolute right-6 top-2 text-neon" />
      </div>
    </div>
  )
}
