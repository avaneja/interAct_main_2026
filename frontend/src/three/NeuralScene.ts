import * as THREE from 'three'
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js'
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js'
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js'
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js'
import { scrollState } from '../fx/scrollState'
import { CORE_VERTEX, DRIFT_VERTEX, GRID_FRAGMENT, GRID_VERTEX, SOFT_POINT_FRAGMENT } from './shaders'

/**
 * The world behind every page: an AI core of breathing particles inside a
 * geodesic shell and HUD rings, a slow neural network around it, drifting
 * dust, and an endless grid below. Each route has a camera "pose"; changing
 * route flies the camera to the next pose, so page changes feel like moving
 * through one space. On the home page the pose follows the scroll instead.
 */

export type PoseKey = 'home' | 'auth' | 'setup' | 'archive' | 'report' | 'call' | 'lost'

interface Pose {
  cam: [number, number, number]
  look: [number, number, number]
  core: [number, number, number]
  scale: number
  amp: number
  energy: number
  grid: number
  field: number
}

const POSES: Record<Exclude<PoseKey, 'home'>, Pose> = {
  auth: { cam: [0, 0.6, 7.6], look: [0, 0.2, 0], core: [0, -0.9, -4.5], scale: 1.5, amp: 0.1, energy: 0.55, grid: 0.6, field: 0.8 },
  setup: { cam: [-1.4, 1.1, 7.2], look: [0.6, 0, 0], core: [3.4, 0.5, -2.2], scale: 1.0, amp: 0.12, energy: 0.8, grid: 0.85, field: 0.9 },
  archive: { cam: [0, 3.3, 7.6], look: [0, -0.4, 0], core: [3.1, 0.6, -3], scale: 0.85, amp: 0.08, energy: 0.7, grid: 1.1, field: 0.75 },
  report: { cam: [1.6, 0.9, 7.2], look: [0, 0, 0], core: [-3.4, 0.7, -3], scale: 1.05, amp: 0.13, energy: 0.85, grid: 0.75, field: 0.9 },
  // The interview stays calm: the core recedes and dims, and the frame rate drops.
  call: { cam: [0, 0, 9], look: [0, 0, 0], core: [0, 0.2, -7], scale: 0.7, amp: 0.04, energy: 0.22, grid: 0.25, field: 0.3 },
  lost: { cam: [0, -0.2, 7.2], look: [0, 0, 0], core: [0, 0.1, -3.2], scale: 1.3, amp: 0.55, energy: 0.6, grid: 0.6, field: 1 },
}

/** The home page's camera path, keyed by scroll progress. */
const HOME_PATH: (Pose & { at: number })[] = [
  { at: 0, cam: [0, 0.2, 6.6], look: [0, 0, 0], core: [2.45, 0.05, -0.6], scale: 1.0, amp: 0.17, energy: 0.85, grid: 0.9, field: 1 },
  { at: 0.2, cam: [-3.2, 1.3, 5.8], look: [0, 0.3, 0], core: [1.9, 1.5, -2.2], scale: 0.9, amp: 0.22, energy: 0.7, grid: 0.9, field: 1 },
  { at: 0.48, cam: [2.4, 3.6, 7], look: [0, -0.6, 0], core: [2.6, 0.2, -1.5], scale: 0.8, amp: 0.12, energy: 0.65, grid: 1.15, field: 1 },
  { at: 0.76, cam: [0, 0.5, 7.8], look: [0, 0, 0], core: [-2.9, -0.2, -2.5], scale: 0.9, amp: 0.18, energy: 0.7, grid: 0.8, field: 1 },
  { at: 1, cam: [0, 0.1, 6.4], look: [0, 0, 0], core: [0, 0.2, -1.2], scale: 1.0, amp: 0.26, energy: 0.75, grid: 0.6, field: 1.1 },
]

const COLORS = {
  neon: new THREE.Color('#2de2ff'),
  plasma: new THREE.Color('#8c5cff'),
  flare: new THREE.Color('#ff4fd8'),
  ice: new THREE.Color('#bfeaff'),
}

const smooth = (t: number) => t * t * (3 - 2 * t)

function glowTexture(): THREE.Texture {
  const size = 128
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = size
  const ctx = canvas.getContext('2d')!
  const g = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2)
  g.addColorStop(0, 'rgba(255,255,255,1)')
  g.addColorStop(0.25, 'rgba(255,255,255,0.45)')
  g.addColorStop(0.6, 'rgba(255,255,255,0.08)')
  g.addColorStop(1, 'rgba(255,255,255,0)')
  ctx.fillStyle = g
  ctx.fillRect(0, 0, size, size)
  const texture = new THREE.CanvasTexture(canvas)
  texture.colorSpace = THREE.SRGBColorSpace
  return texture
}

function circlePoints(radius: number, segments: number, from = 0, to = Math.PI * 2): THREE.Vector3[] {
  const points: THREE.Vector3[] = []
  for (let i = 0; i <= segments; i++) {
    const a = from + ((to - from) * i) / segments
    points.push(new THREE.Vector3(Math.cos(a) * radius, Math.sin(a) * radius, 0))
  }
  return points
}

export interface NeuralSceneOptions {
  /** A software renderer: fewer particles, no bloom, lower frame rate. */
  lite: boolean
  /** Reduced motion: draw still frames only. */
  still: boolean
}

export class NeuralScene {
  private renderer: THREE.WebGLRenderer
  private scene = new THREE.Scene()
  private camera = new THREE.PerspectiveCamera(42, 1, 0.1, 120)
  private composer: EffectComposer | null = null
  private bloom: UnrealBloomPass | null = null
  private clock = new THREE.Timer()
  private frame = 0
  private lastDraw = 0
  private disposed = false
  private disposables: { dispose: () => void }[] = []

  private coreRig = new THREE.Group()
  private coreSpin = new THREE.Group()
  private coreMaterial: THREE.ShaderMaterial
  private shell: THREE.Group
  private rings = new THREE.Group()
  private arcs: THREE.Object3D
  private satellites: THREE.Points
  private halo: THREE.Sprite
  private hot: THREE.Sprite
  private field = new THREE.Group()
  private fieldLines: THREE.LineBasicMaterial
  private nodeMaterial: THREE.ShaderMaterial
  private dustMaterial: THREE.ShaderMaterial
  private gridMaterial: THREE.ShaderMaterial

  private poseKey: PoseKey = 'home'
  private current: Pose
  private target: Pose
  private pointer = new THREE.Vector2()
  private pointerTarget = new THREE.Vector2()
  private kick = 0
  private gridTravel = 0
  private maxFps: number

  private host: HTMLElement
  private options: NeuralSceneOptions

  constructor(host: HTMLElement, options: NeuralSceneOptions) {
    this.host = host
    this.options = options
    const { lite } = options
    this.maxFps = lite ? 24 : 60
    this.renderer = new THREE.WebGLRenderer({ antialias: !lite, alpha: false, powerPreference: 'high-performance' })
    this.renderer.setClearColor(0x03040a, 1)
    // Checking each shader synchronously stalls the page; only worth it while developing.
    this.renderer.debug.checkShaderErrors = import.meta.env.DEV
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, lite ? 1 : 1.75))
    this.renderer.domElement.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;display:block'
    host.appendChild(this.renderer.domElement)
    this.scene.fog = new THREE.FogExp2(0x03040a, 0.035)

    const pixelRatio = this.renderer.getPixelRatio()
    const glow = glowTexture()
    this.disposables.push(glow)

    // ── The core: a Fibonacci sphere plus an inner cloud ──
    const shellCount = lite ? 2600 : 6200
    const innerCount = lite ? 500 : 1500
    const positions = new Float32Array((shellCount + innerCount) * 3)
    const randoms = new Float32Array(shellCount + innerCount)
    const golden = Math.PI * (3 - Math.sqrt(5))
    for (let i = 0; i < shellCount; i++) {
      const y = 1 - (i / (shellCount - 1)) * 2
      const r = Math.sqrt(1 - y * y)
      positions.set([Math.cos(golden * i) * r, y, Math.sin(golden * i) * r], i * 3)
      randoms[i] = Math.random()
    }
    for (let i = shellCount; i < shellCount + innerCount; i++) {
      const v = new THREE.Vector3().randomDirection().multiplyScalar(Math.cbrt(Math.random()) * 0.85)
      positions.set([v.x, v.y, v.z], i * 3)
      randoms[i] = Math.random()
    }
    const coreGeometry = new THREE.BufferGeometry()
    coreGeometry.setAttribute('position', new THREE.BufferAttribute(positions, 3))
    coreGeometry.setAttribute('aRandom', new THREE.BufferAttribute(randoms, 1))
    this.coreMaterial = new THREE.ShaderMaterial({
      vertexShader: CORE_VERTEX,
      fragmentShader: SOFT_POINT_FRAGMENT,
      uniforms: {
        uTime: { value: 0 },
        uAmp: { value: 0.15 },
        uEnergy: { value: 1 },
        uSize: { value: 24 },
        uPixelRatio: { value: pixelRatio },
        uColorA: { value: COLORS.neon },
        uColorB: { value: COLORS.plasma },
        uColorC: { value: COLORS.flare },
      },
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
    })
    this.coreSpin.add(new THREE.Points(coreGeometry, this.coreMaterial))
    this.disposables.push(coreGeometry, this.coreMaterial)

    // ── Geodesic shell with glowing vertices ──
    this.shell = new THREE.Group()
    const ico = new THREE.IcosahedronGeometry(1.5, 1)
    const wire = new THREE.WireframeGeometry(ico)
    const wireMaterial = new THREE.LineBasicMaterial({
      color: COLORS.plasma,
      transparent: true,
      opacity: 0.16,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    })
    this.shell.add(new THREE.LineSegments(wire, wireMaterial))
    const vertexDots = new THREE.PointsMaterial({
      color: COLORS.ice,
      size: 0.06,
      map: glow,
      transparent: true,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    })
    this.shell.add(new THREE.Points(ico, vertexDots))
    this.disposables.push(ico, wire, wireMaterial, vertexDots)

    // ── HUD rings: dashed orbit, tick scale, rotating bracket arcs ──
    const dashed = new THREE.LineLoop(
      new THREE.BufferGeometry().setFromPoints(circlePoints(1.95, 200)),
      new THREE.LineDashedMaterial({ color: COLORS.neon, dashSize: 0.07, gapSize: 0.05, transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending }),
    )
    dashed.computeLineDistances()
    const tickPositions: number[] = []
    for (let i = 0; i < 120; i++) {
      const a = (i / 120) * Math.PI * 2
      const long = i % 10 === 0
      const r1 = 2.3
      const r2 = long ? 2.46 : 2.36
      tickPositions.push(Math.cos(a) * r1, Math.sin(a) * r1, 0, Math.cos(a) * r2, Math.sin(a) * r2, 0)
    }
    const tickGeometry = new THREE.BufferGeometry()
    tickGeometry.setAttribute('position', new THREE.Float32BufferAttribute(tickPositions, 3))
    const ticks = new THREE.LineSegments(
      tickGeometry,
      new THREE.LineBasicMaterial({ color: COLORS.ice, transparent: true, opacity: 0.22, blending: THREE.AdditiveBlending }),
    )
    const arcGroup = new THREE.Group()
    const arcMaterial = new THREE.LineBasicMaterial({ color: COLORS.flare, transparent: true, opacity: 0.7, blending: THREE.AdditiveBlending })
    for (let k = 0; k < 3; k++) {
      const start = (k / 3) * Math.PI * 2
      arcGroup.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(circlePoints(2.7, 40, start, start + 0.7)), arcMaterial))
    }
    this.arcs = arcGroup
    const satelliteGeometry = new THREE.BufferGeometry()
    satelliteGeometry.setAttribute('position', new THREE.Float32BufferAttribute(new Array(9).fill(0), 3))
    this.satellites = new THREE.Points(
      satelliteGeometry,
      new THREE.PointsMaterial({ color: 0xffffff, size: 0.22, map: glow, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }),
    )
    this.rings.add(dashed, ticks, arcGroup, this.satellites)
    this.rings.rotation.set(1.18, 0.12, 0.25)
    this.disposables.push(dashed.geometry, dashed.material, tickGeometry, ticks.material, arcMaterial, satelliteGeometry, this.satellites.material as THREE.Material)
    arcGroup.children.forEach((child) => this.disposables.push((child as THREE.Line).geometry))

    // ── Glow sprites: a wide halo and a hot centre ──
    this.halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: glow, color: COLORS.neon, transparent: true, opacity: 0.22, blending: THREE.AdditiveBlending, depthWrite: false }))
    this.halo.scale.setScalar(6.5)
    this.hot = new THREE.Sprite(new THREE.SpriteMaterial({ map: glow, color: COLORS.ice, transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false }))
    this.hot.scale.setScalar(1.5)
    this.disposables.push(this.halo.material, this.hot.material)

    this.coreRig.add(this.halo, this.coreSpin, this.shell, this.rings, this.hot)
    this.scene.add(this.coreRig)

    // ── Neural network field around the core ──
    const nodeCount = lite ? 90 : 190
    const nodes: THREE.Vector3[] = []
    while (nodes.length < nodeCount) {
      const v = new THREE.Vector3().randomDirection().multiplyScalar(3.4 + Math.random() * 7)
      v.y *= 0.55
      v.x *= 1.35
      nodes.push(v)
    }
    const linePositions: number[] = []
    const lineColors: number[] = []
    const maxDistance = 2.4
    const tint = new THREE.Color()
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        const d = nodes[i].distanceTo(nodes[j])
        if (d > maxDistance) continue
        const strength = Math.pow(1 - d / maxDistance, 1.6)
        tint.copy(COLORS.neon).lerp(COLORS.plasma, Math.random()).multiplyScalar(strength)
        linePositions.push(nodes[i].x, nodes[i].y, nodes[i].z, nodes[j].x, nodes[j].y, nodes[j].z)
        lineColors.push(tint.r, tint.g, tint.b, tint.r, tint.g, tint.b)
      }
    }
    const lineGeometry = new THREE.BufferGeometry()
    lineGeometry.setAttribute('position', new THREE.Float32BufferAttribute(linePositions, 3))
    lineGeometry.setAttribute('color', new THREE.Float32BufferAttribute(lineColors, 3))
    this.fieldLines = new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false })
    this.field.add(new THREE.LineSegments(lineGeometry, this.fieldLines))

    const nodeGeometry = new THREE.BufferGeometry().setFromPoints(nodes)
    nodeGeometry.setAttribute('aRandom', new THREE.Float32BufferAttribute(nodes.map(() => Math.random()), 1))
    this.nodeMaterial = new THREE.ShaderMaterial({
      vertexShader: DRIFT_VERTEX,
      fragmentShader: SOFT_POINT_FRAGMENT,
      uniforms: {
        uTime: { value: 0 },
        uSize: { value: 90 },
        uPixelRatio: { value: pixelRatio },
        uDrift: { value: 0 },
        uOpacity: { value: 0.9 },
        uColor: { value: COLORS.ice },
        uColor2: { value: COLORS.flare },
      },
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
    })
    this.field.add(new THREE.Points(nodeGeometry, this.nodeMaterial))
    this.scene.add(this.field)
    this.disposables.push(lineGeometry, this.fieldLines, nodeGeometry, this.nodeMaterial)

    // ── Dust drifting upward through everything ──
    const dustCount = lite ? 700 : 2200
    const dust = new Float32Array(dustCount * 3)
    const dustRandom = new Float32Array(dustCount)
    for (let i = 0; i < dustCount; i++) {
      dust.set([(Math.random() - 0.5) * 50, (Math.random() - 0.5) * 24, -30 + Math.random() * 36], i * 3)
      dustRandom[i] = Math.random()
    }
    const dustGeometry = new THREE.BufferGeometry()
    dustGeometry.setAttribute('position', new THREE.BufferAttribute(dust, 3))
    dustGeometry.setAttribute('aRandom', new THREE.BufferAttribute(dustRandom, 1))
    this.dustMaterial = new THREE.ShaderMaterial({
      vertexShader: DRIFT_VERTEX,
      fragmentShader: SOFT_POINT_FRAGMENT,
      uniforms: {
        uTime: { value: 0 },
        uSize: { value: 26 },
        uPixelRatio: { value: pixelRatio },
        uDrift: { value: 0.25 },
        uOpacity: { value: 0.5 },
        uColor: { value: new THREE.Color('#6f8bff') },
        uColor2: { value: COLORS.neon },
      },
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
    })
    this.scene.add(new THREE.Points(dustGeometry, this.dustMaterial))
    this.disposables.push(dustGeometry, this.dustMaterial)

    // ── The grid floor ──
    const gridGeometry = new THREE.PlaneGeometry(160, 160)
    this.gridMaterial = new THREE.ShaderMaterial({
      vertexShader: GRID_VERTEX,
      fragmentShader: GRID_FRAGMENT,
      uniforms: {
        uTime: { value: 0 },
        uOpacity: { value: 0.9 },
        uSpeed: { value: 0 },
        uColor: { value: COLORS.neon },
        uColor2: { value: COLORS.plasma },
      },
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
    })
    const grid = new THREE.Mesh(gridGeometry, this.gridMaterial)
    grid.rotation.x = -Math.PI / 2
    grid.position.y = -2.7
    this.scene.add(grid)
    this.disposables.push(gridGeometry, this.gridMaterial)

    // ── Bloom, for the neon glow ──
    if (!lite) {
      this.composer = new EffectComposer(this.renderer)
      this.composer.addPass(new RenderPass(this.scene, this.camera))
      this.bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), 0.62, 0.42, 0.16)
      this.composer.addPass(this.bloom)
      this.composer.addPass(new OutputPass())
    }

    this.current = this.clonePose(HOME_PATH[0])
    this.target = this.clonePose(HOME_PATH[0])

    this.resize()
    window.addEventListener('resize', this.resize)
    window.addEventListener('pointermove', this.onPointer, { passive: true })
    document.addEventListener('visibilitychange', this.onVisibility)
    this.clock.connect(document)
    // Compile every shader in parallel first, so the first frame never blocks the page.
    const start = () => {
      if (this.disposed) return
      if (options.still) this.draw(0)
      else this.frame = requestAnimationFrame(this.loop)
    }
    this.renderer.compileAsync(this.scene, this.camera).then(start, start)
  }

  /** Fly to the pose for a route. The core flares briefly, like it noticed. */
  setRoute(key: PoseKey) {
    const changed = key !== this.poseKey
    this.poseKey = key
    this.maxFps = this.options.lite ? 24 : key === 'call' ? 20 : 60
    if (changed) this.kick = 1
    this.target = this.poseFor(key)
    if (this.options.still) {
      this.current = this.clonePose(this.target)
      this.draw(0)
    }
  }

  dispose() {
    this.disposed = true
    cancelAnimationFrame(this.frame)
    window.removeEventListener('resize', this.resize)
    window.removeEventListener('pointermove', this.onPointer)
    document.removeEventListener('visibilitychange', this.onVisibility)
    this.clock.dispose()
    this.disposables.forEach((item) => item.dispose())
    this.composer?.dispose()
    this.renderer.dispose()
    this.renderer.domElement.remove()
  }

  private clonePose(pose: Pose): Pose {
    return { ...pose, cam: [...pose.cam], look: [...pose.look], core: [...pose.core] }
  }

  private poseFor(key: PoseKey): Pose {
    let pose: Pose
    if (key === 'home') {
      const p = scrollState.progress
      let i = 0
      while (i < HOME_PATH.length - 2 && p > HOME_PATH[i + 1].at) i++
      const a = HOME_PATH[i]
      const b = HOME_PATH[i + 1]
      const t = smooth(Math.min(1, Math.max(0, (p - a.at) / (b.at - a.at))))
      const mix = (x: number, y: number) => x + (y - x) * t
      const mix3 = (x: number[], y: number[]) => [mix(x[0], y[0]), mix(x[1], y[1]), mix(x[2], y[2])] as [number, number, number]
      pose = {
        cam: mix3(a.cam, b.cam),
        look: mix3(a.look, b.look),
        core: mix3(a.core, b.core),
        scale: mix(a.scale, b.scale),
        amp: mix(a.amp, b.amp),
        energy: mix(a.energy, b.energy),
        grid: mix(a.grid, b.grid),
        field: mix(a.field, b.field),
      }
    } else {
      pose = this.clonePose(POSES[key])
    }
    // On a narrow screen the core sits behind the content, higher and further away.
    const aspect = this.camera.aspect
    if (aspect < 1) {
      pose.core = [pose.core[0] * 0.15, pose.core[1] + 0.9, pose.core[2] - 1]
      pose.cam = [pose.cam[0] * 0.5, pose.cam[1], pose.cam[2] + 2.5]
    }
    return pose
  }

  private resize = () => {
    const width = this.host.clientWidth || window.innerWidth
    const height = this.host.clientHeight || window.innerHeight
    this.camera.aspect = width / height
    this.camera.updateProjectionMatrix()
    this.renderer.setSize(width, height, false)
    this.composer?.setSize(width, height)
    // Bloom at half resolution: it is blurred anyway.
    this.bloom?.setSize(width / 2, height / 2)
    this.target = this.poseFor(this.poseKey)
    if (this.options.still) {
      this.current = this.clonePose(this.target)
      this.draw(0)
    }
  }

  private onPointer = (event: PointerEvent) => {
    this.pointerTarget.set((event.clientX / window.innerWidth) * 2 - 1, -((event.clientY / window.innerHeight) * 2 - 1))
  }

  private onVisibility = () => {
    if (this.options.still || this.disposed) return
    cancelAnimationFrame(this.frame)
    if (!document.hidden) {
      this.lastDraw = 0
      this.frame = requestAnimationFrame(this.loop)
    }
  }

  private loop = (now: number) => {
    if (this.disposed) return
    this.frame = requestAnimationFrame(this.loop)
    if (this.lastDraw && now - this.lastDraw < 1000 / this.maxFps - 2) return
    this.lastDraw = now
    this.clock.update(now)
    this.draw(Math.min(this.clock.getDelta(), 0.1))
  }

  private draw(dt: number) {
    const time = this.options.still ? 12 : this.clock.getElapsed()
    if (this.poseKey === 'home') this.target = this.poseFor('home')

    // Ease every pose value toward its target: fast enough to feel responsive, slow enough to glide.
    const k = this.options.still ? 1 : 1 - Math.exp(-dt * (this.poseKey === 'home' ? 4 : 2.6))
    const c = this.current
    const t = this.target
    for (const key of ['cam', 'look', 'core'] as const) for (let i = 0; i < 3; i++) c[key][i] += (t[key][i] - c[key][i]) * k
    for (const key of ['scale', 'amp', 'energy', 'grid', 'field'] as const) c[key] += (t[key] - c[key]) * k

    this.kick *= Math.exp(-dt * 2.2)
    this.pointer.lerp(this.pointerTarget, 1 - Math.exp(-dt * 3))
    const velocity = Math.min(60, Math.abs(scrollState.velocity))

    // The camera, with a little parallax from the pointer.
    this.camera.position.set(c.cam[0] + this.pointer.x * 0.45, c.cam[1] + this.pointer.y * 0.3, c.cam[2])
    this.camera.lookAt(c.look[0], c.look[1], c.look[2])

    // The core: position, breathing amplitude, energy, spin.
    this.coreRig.position.set(c.core[0], c.core[1], c.core[2])
    this.coreRig.scale.setScalar(c.scale * (1 + this.kick * 0.06))
    const u = this.coreMaterial.uniforms
    u.uTime.value = time
    u.uAmp.value = c.amp + this.kick * 0.28 + velocity * 0.003
    u.uEnergy.value = c.energy + this.kick * 0.4
    this.coreSpin.rotation.y += dt * (0.12 + velocity * 0.004 + this.kick * 1.4)
    this.coreSpin.rotation.x = this.pointer.y * 0.25
    this.shell.rotation.y -= dt * 0.07
    this.shell.rotation.z += dt * 0.03
    this.rings.rotation.z += dt * (0.08 + this.kick * 0.6)
    this.arcs.rotation.z -= dt * 0.45
    this.halo.material.opacity = 0.06 + c.energy * 0.05 + this.kick * 0.1
    this.hot.material.opacity = 0.18 + c.energy * 0.14 + Math.sin(time * 2.4) * 0.04

    // Three satellites riding the rings.
    const sat = this.satellites.geometry.attributes.position as THREE.BufferAttribute
    for (let i = 0; i < 3; i++) {
      const radius = i === 2 ? 2.7 : 1.95
      const a = time * (i === 1 ? -0.6 : 0.4) + (i * Math.PI * 2) / 3
      sat.setXYZ(i, Math.cos(a) * radius, Math.sin(a) * radius, 0)
    }
    sat.needsUpdate = true

    // The network and dust.
    this.field.rotation.y += dt * 0.015
    this.field.rotation.x = this.pointer.y * 0.05
    this.fieldLines.opacity = 0.5 * c.field
    this.nodeMaterial.uniforms.uTime.value = time
    this.nodeMaterial.uniforms.uOpacity.value = 0.85 * c.field
    this.dustMaterial.uniforms.uTime.value = time
    scrollState.velocity *= Math.exp(-dt * 5)

    // The grid scrolls forward, faster while the page scrolls.
    this.gridTravel += dt * (0.5 + velocity * 0.04 + this.kick * 4)
    this.gridMaterial.uniforms.uTime.value = time
    this.gridMaterial.uniforms.uSpeed.value = this.gridTravel
    this.gridMaterial.uniforms.uOpacity.value = c.grid

    if (this.composer) this.composer.render(dt)
    else this.renderer.render(this.scene, this.camera)
  }
}
