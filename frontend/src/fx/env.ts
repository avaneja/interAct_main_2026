/**
 * What the browser can do, decided once. Every effect checks these, so the
 * app stays fully usable (and the unit tests stay quiet) without WebGL,
 * smooth scrolling or animation.
 */

const IS_TEST = import.meta.env.MODE === 'test'

export function prefersReducedMotion(): boolean {
  if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') return true
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches
}

/** Rich motion: smooth scroll, scroll scenes, decrypting text. Off in tests and for reduced motion. */
export function canAnimate(): boolean {
  return !IS_TEST && typeof window !== 'undefined' && !prefersReducedMotion()
}

export function hasFinePointer(): boolean {
  return typeof window !== 'undefined' && typeof window.matchMedia === 'function' && window.matchMedia('(pointer: fine)').matches
}

export interface GpuInfo {
  /**
   * True only with a real GPU. Software renderers (SwiftShader, llvmpipe) count
   * as no WebGL: they burn the CPU and stall the page while compiling shaders,
   * so the CSS background stands in.
   */
  webgl: boolean
  /** A modest machine: draw a lighter scene (fewer particles, no bloom, lower frame rate). */
  lite: boolean
}

let gpu: GpuInfo | null = null

export function gpuInfo(): GpuInfo {
  if (gpu) return gpu
  gpu = { webgl: false, lite: false }
  if (IS_TEST || typeof document === 'undefined') return gpu
  try {
    const canvas = document.createElement('canvas')
    const gl = (canvas.getContext('webgl2') ?? canvas.getContext('webgl')) as WebGLRenderingContext | null
    if (!gl) return gpu
    const debug = gl.getExtension('WEBGL_debug_renderer_info')
    const renderer = debug ? String(gl.getParameter(debug.UNMASKED_RENDERER_WEBGL)) : ''
    const software = /swiftshader|llvmpipe|software|basic render/i.test(renderer)
    gpu = { webgl: !software, lite: (navigator.hardwareConcurrency || 8) <= 4 }
    gl.getExtension('WEBGL_lose_context')?.loseContext()
  } catch {
    // No WebGL: the CSS background stands in.
  }
  return gpu
}
