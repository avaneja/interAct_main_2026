import { useEffect, useRef, useState } from 'react'
import { useLocation } from 'react-router'
import type { NeuralScene } from '../three/NeuralScene'
import { gpuInfo, prefersReducedMotion } from './env'
import { poseFor } from './routePose'

/**
 * Hosts the WebGL world behind every page. three.js loads after the page,
 * in its own chunk, and fades in once drawing; without WebGL the CSS
 * background stays.
 */
export default function BackgroundScene() {
  const host = useRef<HTMLDivElement>(null)
  const scene = useRef<NeuralScene | null>(null)
  const { pathname } = useLocation()
  const pose = poseFor(pathname)
  const latestPose = useRef(pose)
  const [ready, setReady] = useState(false)

  useEffect(() => {
    const gpu = gpuInfo()
    if (!gpu.webgl) return
    let cancelled = false
    void import('../three/NeuralScene').then(({ NeuralScene }) => {
      if (cancelled || !host.current) return
      try {
        scene.current = new NeuralScene(host.current, { lite: gpu.lite, still: prefersReducedMotion() })
      } catch {
        return
      }
      scene.current.setRoute(latestPose.current)
      requestAnimationFrame(() => !cancelled && setReady(true))
    })
    return () => {
      cancelled = true
      scene.current?.dispose()
      scene.current = null
    }
  }, [])

  useEffect(() => {
    latestPose.current = pose
    scene.current?.setRoute(pose)
  }, [pose])

  return (
    <div
      ref={host}
      aria-hidden
      className={`pointer-events-none fixed inset-0 z-0 transition-opacity duration-[1800ms] ease-out ${ready ? 'opacity-100' : 'opacity-0'}`}
    />
  )
}
