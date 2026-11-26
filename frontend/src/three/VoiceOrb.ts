import * as THREE from 'three'
import { CORE_VERTEX, SOFT_POINT_FRAGMENT } from './shaders'

export type OrbActivity = 'speaking' | 'listening' | 'thinking' | 'idle'

interface Mood {
  amp: number
  energy: number
  spin: number
  a: THREE.Color
  b: THREE.Color
  c: THREE.Color
}

const MOODS: Record<OrbActivity, Mood> = {
  // Speaking: bright cyan, the surface churns with her voice.
  speaking: { amp: 0.3, energy: 1.25, spin: 0.5, a: new THREE.Color('#2de2ff'), b: new THREE.Color('#8c5cff'), c: new THREE.Color('#ffffff') },
  // Listening: calm green-cyan, a slow breath.
  listening: { amp: 0.07, energy: 0.95, spin: 0.12, a: new THREE.Color('#3dffb0'), b: new THREE.Color('#2de2ff'), c: new THREE.Color('#d9fff1') },
  // Thinking: violet and pink, spinning fast.
  thinking: { amp: 0.16, energy: 1.05, spin: 1.6, a: new THREE.Color('#8c5cff'), b: new THREE.Color('#ff4fd8'), c: new THREE.Color('#2de2ff') },
  idle: { amp: 0.05, energy: 0.6, spin: 0.08, a: new THREE.Color('#2de2ff'), b: new THREE.Color('#6f8bff'), c: new THREE.Color('#8c5cff') },
}

/**
 * The interviewer, drawn as a living particle orb in her call tile. There is
 * no face: the orb's motion shows what she is doing. Cheap by design (no
 * post-processing, capped frame rate) so the voice model keeps the GPU.
 */
export class VoiceOrb {
  private renderer: THREE.WebGLRenderer
  private scene = new THREE.Scene()
  private camera = new THREE.PerspectiveCamera(35, 1, 0.1, 50)
  private material: THREE.ShaderMaterial
  private orb: THREE.Points
  private ring: THREE.LineLoop
  private geometry: THREE.BufferGeometry
  private observer: ResizeObserver
  private frame = 0
  private last = 0
  private time = 0
  private activity: OrbActivity = 'idle'
  private amp = 0.05
  private energy = 0.6
  private spin = 0.08
  private disposed = false

  private host: HTMLElement
  private options: { lite: boolean; still: boolean }

  constructor(host: HTMLElement, options: { lite: boolean; still: boolean }) {
    this.host = host
    this.options = options
    this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'low-power' })
    this.renderer.setClearColor(0x000000, 0)
    this.renderer.debug.checkShaderErrors = import.meta.env.DEV
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5))
    this.renderer.domElement.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;display:block'
    host.appendChild(this.renderer.domElement)
    this.camera.position.set(0, 0, 5.2)

    const count = options.lite ? 1800 : 4200
    const positions = new Float32Array(count * 3)
    const randoms = new Float32Array(count)
    const golden = Math.PI * (3 - Math.sqrt(5))
    for (let i = 0; i < count; i++) {
      const y = 1 - (i / (count - 1)) * 2
      const r = Math.sqrt(1 - y * y)
      const depth = i % 7 === 0 ? 0.55 + Math.random() * 0.4 : 1
      positions.set([Math.cos(golden * i) * r * depth, y * depth, Math.sin(golden * i) * r * depth], i * 3)
      randoms[i] = Math.random()
    }
    this.geometry = new THREE.BufferGeometry()
    this.geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3))
    this.geometry.setAttribute('aRandom', new THREE.BufferAttribute(randoms, 1))
    const mood = MOODS.idle
    this.material = new THREE.ShaderMaterial({
      vertexShader: CORE_VERTEX,
      fragmentShader: SOFT_POINT_FRAGMENT,
      uniforms: {
        uTime: { value: 0 },
        uAmp: { value: mood.amp },
        uEnergy: { value: mood.energy },
        uSize: { value: 26 },
        uPixelRatio: { value: this.renderer.getPixelRatio() },
        uColorA: { value: mood.a.clone() },
        uColorB: { value: mood.b.clone() },
        uColorC: { value: mood.c.clone() },
      },
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
    })
    this.orb = new THREE.Points(this.geometry, this.material)
    this.scene.add(this.orb)

    const ringPoints: THREE.Vector3[] = []
    for (let i = 0; i < 160; i++) {
      const a = (i / 160) * Math.PI * 2
      ringPoints.push(new THREE.Vector3(Math.cos(a) * 1.45, Math.sin(a) * 1.45, 0))
    }
    this.ring = new THREE.LineLoop(
      new THREE.BufferGeometry().setFromPoints(ringPoints),
      new THREE.LineDashedMaterial({ color: '#2de2ff', dashSize: 0.05, gapSize: 0.06, transparent: true, opacity: 0.45, blending: THREE.AdditiveBlending }),
    )
    this.ring.computeLineDistances()
    this.ring.rotation.x = 1.2
    this.scene.add(this.ring)

    this.observer = new ResizeObserver(() => this.resize())
    this.observer.observe(host)
    this.resize()
    const start = () => {
      if (this.disposed) return
      if (options.still) this.draw(0)
      else this.frame = requestAnimationFrame(this.loop)
    }
    this.renderer.compileAsync(this.scene, this.camera).then(start, start)
  }

  setActivity(activity: OrbActivity) {
    this.activity = activity
    if (this.options.still) this.draw(0)
  }

  dispose() {
    this.disposed = true
    cancelAnimationFrame(this.frame)
    this.observer.disconnect()
    this.geometry.dispose()
    this.material.dispose()
    this.ring.geometry.dispose()
    ;(this.ring.material as THREE.Material).dispose()
    this.renderer.dispose()
    this.renderer.domElement.remove()
  }

  private resize() {
    const width = Math.max(1, this.host.clientWidth)
    const height = Math.max(1, this.host.clientHeight)
    this.camera.aspect = width / height
    // Keep the orb the same size relative to the shorter side of the tile.
    this.camera.position.z = width < height ? 5.2 / this.camera.aspect : 5.2
    this.camera.updateProjectionMatrix()
    this.renderer.setSize(width, height, false)
    if (this.options.still) this.draw(0)
  }

  private loop = (now: number) => {
    if (this.disposed) return
    this.frame = requestAnimationFrame(this.loop)
    const fps = this.options.lite ? 20 : 40
    if (this.last && now - this.last < 1000 / fps - 2) return
    const dt = this.last ? Math.min((now - this.last) / 1000, 0.1) : 0
    this.last = now
    if (!document.hidden) this.draw(dt)
  }

  private draw(dt: number) {
    this.time += dt
    const mood = MOODS[this.activity]
    const k = this.options.still ? 1 : 1 - Math.exp(-dt * 4)
    this.amp += (mood.amp - this.amp) * k
    this.energy += (mood.energy - this.energy) * k
    this.spin += (mood.spin - this.spin) * k

    const u = this.material.uniforms
    // While speaking, layered rhythms stand in for the loudness of her voice.
    const t = this.time
    const voice = this.activity === 'speaking' ? Math.abs(Math.sin(t * 9.1) * Math.sin(t * 3.7 + 1.3)) * 0.6 + Math.abs(Math.sin(t * 15.3)) * 0.2 : 0
    const breath = this.activity === 'listening' ? Math.sin(t * 1.6) * 0.03 : 0
    u.uTime.value = t
    u.uAmp.value = this.amp + voice * 0.22 + breath
    u.uEnergy.value = this.energy + voice * 0.5
    ;(u.uColorA.value as THREE.Color).lerp(mood.a, k)
    ;(u.uColorB.value as THREE.Color).lerp(mood.b, k)
    ;(u.uColorC.value as THREE.Color).lerp(mood.c, k)
    this.orb.rotation.y += dt * this.spin
    this.orb.rotation.x = Math.sin(t * 0.3) * 0.2
    this.orb.scale.setScalar(1 + voice * 0.06 + breath)
    this.ring.rotation.z -= dt * (0.2 + this.spin * 0.4)
    ;(this.ring.material as THREE.LineDashedMaterial).color.copy(u.uColorA.value as THREE.Color)
    this.renderer.render(this.scene, this.camera)
  }
}
