import Lenis from 'lenis'
import { useEffect } from 'react'
import { canAnimate } from './env'
import { readWindowScroll, scrollState } from './scrollState'

let lenis: Lenis | null = null
const listeners = new Set<() => void>()

/**
 * Inertial smooth scrolling (Lenis). The WebGL camera reads the shared scroll
 * state; scroll scenes (GSAP, loaded only by the home page) subscribe through
 * onScroll. Text areas and selects keep native scrolling. Off for reduced
 * motion and during the call.
 */
export function useSmoothScroll(enabled: boolean) {
  useEffect(() => {
    if (typeof window === 'undefined') return
    if (!enabled || !canAnimate()) {
      const onNativeScroll = () => {
        readWindowScroll()
        listeners.forEach((listener) => listener())
      }
      window.addEventListener('scroll', onNativeScroll, { passive: true })
      return () => window.removeEventListener('scroll', onNativeScroll)
    }
    const instance = new Lenis({
      lerp: 0.085,
      smoothWheel: true,
      autoRaf: true,
      prevent: (node) => node.nodeName === 'TEXTAREA' || node.nodeName === 'SELECT',
    })
    lenis = instance
    instance.on('scroll', () => {
      readWindowScroll()
      scrollState.velocity = instance.velocity
      listeners.forEach((listener) => listener())
    })
    return () => {
      instance.destroy()
      if (lenis === instance) lenis = null
    }
  }, [enabled])
}

/** Called on every scroll step, smoothed or native. Returns an unsubscribe function. */
export function onScroll(listener: () => void): () => void {
  listeners.add(listener)
  return () => listeners.delete(listener)
}

/** Jump to the top, as a new page should open. */
export function scrollToTop() {
  if (!canAnimate()) {
    if (import.meta.env.MODE !== 'test') window.scrollTo(0, 0)
    return
  }
  if (lenis) lenis.scrollTo(0, { immediate: true, force: true })
  else window.scrollTo(0, 0)
  readWindowScroll()
}
