import { useEffect, useRef } from 'react'
import { gpuInfo, prefersReducedMotion } from '../fx/env'
import type { OrbActivity, VoiceOrb } from '../three/VoiceOrb'

/**
 * Mounts the WebGL voice orb where WebGL exists. Elsewhere (and in tests)
 * it renders nothing and the CSS orb behind it stands in.
 */
export default function OrbCanvas({ activity }: { activity: OrbActivity }) {
  const host = useRef<HTMLDivElement>(null)
  const orb = useRef<VoiceOrb | null>(null)
  const latest = useRef(activity)

  useEffect(() => {
    const gpu = gpuInfo()
    if (!gpu.webgl) return
    let cancelled = false
    void import('../three/VoiceOrb').then(({ VoiceOrb }) => {
      if (cancelled || !host.current) return
      try {
        orb.current = new VoiceOrb(host.current, { lite: gpu.lite, still: prefersReducedMotion() })
        orb.current.setActivity(latest.current)
        host.current.dataset.ready = 'true'
      } catch {
        // The CSS orb stays.
      }
    })
    return () => {
      cancelled = true
      orb.current?.dispose()
      orb.current = null
    }
  }, [])

  useEffect(() => {
    latest.current = activity
    orb.current?.setActivity(activity)
  }, [activity])

  return <div ref={host} aria-hidden className="peer/orb absolute inset-0" />
}
