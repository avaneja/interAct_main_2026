/**
 * The page's scroll, shared without React: the smooth scroller writes it,
 * the WebGL scene and the HUD read it every frame.
 */
export const scrollState = {
  /** Pixels from the top. */
  y: 0,
  /** 0 at the top of the page, 1 at the bottom. */
  progress: 0,
  /** Pixels per frame, signed; 0 when still. */
  velocity: 0,
}

export function readWindowScroll() {
  const max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight)
  const y = window.scrollY
  scrollState.velocity = y - scrollState.y
  scrollState.y = y
  scrollState.progress = Math.min(1, Math.max(0, y / max))
}
