import { useEffect, useRef, useState, type ReactNode } from 'react'
import { Link } from 'react-router'
import { DocumentScan, FollowUpTree, GazeReticle, MiniGauge, StyleDial, TypingPrompt, Waveform } from '../components/HomeVisuals'
import DecryptText from '../fx/DecryptText'
import { canAnimate } from '../fx/env'
import { onScroll } from '../fx/smoothScroll'
import TiltCard from '../fx/TiltCard'
import { useInView } from '../fx/useInView'
import { useMagnetic } from '../fx/useMagnetic'
import { DIFFICULTIES, QUESTION_STYLES } from '../lib/labels'
import { ctaClass, ghostClass } from '../lib/styles'

const STEPS: { title: string; text: string; visual: ReactNode }[] = [
  {
    title: 'Say what to practise',
    text: 'Describe a topic in your own words, or upload your lecture notes as a PDF or TXT file.',
    visual: <TypingPrompt />,
  },
  {
    title: 'Choose the style',
    text: 'Direct, conceptual, case-based, scenario-based, application or a mix, at your level.',
    visual: <StyleDial />,
  },
  {
    title: 'Join the call',
    text: 'Maya asks each question aloud and follows up like a real interviewer. Answer by speaking or typing.',
    visual: <Waveform bars={34} />,
  },
  {
    title: 'Read your report',
    text: 'Scores by rubric, what you covered and missed, a stronger answer, and your eye contact and pace.',
    visual: <MiniGauge />,
  },
]

const HIGHLIGHTS = ['Voice interview', 'Follow-up questions', 'Questions from your notes', 'Eye-contact feedback']

const MARQUEE = ['Neural voice', 'Adaptive follow-ups', 'Rubric grading', 'Grounded in your notes', 'Eye-contact signal', 'Zero video stored']

const TRANSCRIPT: { at: string; who: 'MAYA' | 'YOU' | 'ENGINE' | 'GRADER'; text: string }[] = [
  { at: '00:04', who: 'MAYA', text: "Let's begin. How is a process different from a thread?" },
  { at: '00:19', who: 'YOU', text: 'A process has its own address space. Threads inside it share that memory, but each one has its own stack.' },
  { at: '00:21', who: 'ENGINE', text: 'thread safety not covered yet → follow-up queued' },
  { at: '00:23', who: 'MAYA', text: 'Good. So what can go wrong when two threads update the same variable?' },
  { at: '00:41', who: 'YOU', text: 'A race condition. You protect it with a lock or an atomic operation.' },
  { at: '01:02', who: 'GRADER', text: 'correctness 3/3 · completeness 2/2 · evidence quoted ✓' },
]

const WHO_TONE = { MAYA: 'text-neon', YOU: 'text-flare', ENGINE: 'text-plasma', GRADER: 'text-ok' } as const

export default function HomePage() {
  const root = useRef<HTMLDivElement>(null)
  const [pinned] = useState(() => canAnimate() && window.matchMedia('(min-width: 768px)').matches)

  // Scroll choreography: the protocol track scrolls sideways while pinned; blocks rise into place.
  // GSAP loads only here, so other pages never download it.
  useEffect(() => {
    if (!canAnimate() || !root.current) return
    let cancelled = false
    let cleanup = () => {}
    void Promise.all([import('gsap'), import('gsap/ScrollTrigger')]).then(([{ default: gsap }, { ScrollTrigger }]) => {
      if (cancelled || !root.current) return
      gsap.registerPlugin(ScrollTrigger)
      const ctx = gsap.context(() => {
        const protocol = root.current!.querySelector<HTMLElement>('[data-protocol]')
        const track = root.current!.querySelector<HTMLElement>('[data-track]')
        if (pinned && protocol && track) {
          const distance = () => Math.max(0, track.scrollWidth - window.innerWidth)
          gsap.to(track, {
            x: () => -distance(),
            ease: 'none',
            scrollTrigger: {
              trigger: protocol,
              start: 'top top',
              end: () => `+=${distance()}`,
              pin: true,
              scrub: 1,
              invalidateOnRefresh: true,
            },
          })
          gsap.to('[data-protocol-bar]', {
            scaleX: 1,
            ease: 'none',
            scrollTrigger: { trigger: protocol, start: 'top top', end: () => `+=${distance()}`, scrub: true },
          })
        }
        gsap.utils.toArray<HTMLElement>('[data-reveal]').forEach((el) => {
          gsap.from(el, {
            y: 70,
            opacity: 0,
            filter: 'blur(14px)',
            duration: 1.2,
            ease: 'expo.out',
            scrollTrigger: { trigger: el, start: 'top 88%' },
          })
        })
        gsap.to('[data-hero-parallax]', {
          yPercent: -25,
          opacity: 0.2,
          ease: 'none',
          scrollTrigger: { trigger: '[data-hero]', start: 'top top', end: 'bottom top', scrub: true },
        })
      }, root)
      const unsubscribe = onScroll(() => ScrollTrigger.update())
      // Fonts and images change heights after load; measure again.
      const refresh = window.setTimeout(() => ScrollTrigger.refresh(), 600)
      cleanup = () => {
        window.clearTimeout(refresh)
        unsubscribe()
        ctx.revert()
      }
    })
    return () => {
      cancelled = true
      cleanup()
    }
  }, [pinned])

  return (
    <div ref={root} className="relative">
      <Hero />
      <Marquee />

      <section data-protocol className={pinned ? 'relative flex h-screen flex-col justify-center overflow-hidden' : 'relative py-24'}>
        <div className="mx-auto w-full max-w-6xl px-4">
          <SectionHeading kicker="// protocol · 4 stages" title="From a sentence to a scored interview." />
          {pinned && (
            <div className="mt-6 h-px w-full bg-line" aria-hidden>
              <div data-protocol-bar className="h-full origin-left scale-x-0 bg-gradient-to-r from-neon via-plasma to-flare shadow-[0_0_10px_rgba(45,226,255,0.8)]" />
            </div>
          )}
        </div>
        <ol
          data-track
          className={
            pinned
              ? 'mt-10 flex w-max gap-6 pl-[max(1rem,calc((100vw-72rem)/2+1rem))] pr-[12vw]'
              : 'mx-auto mt-10 grid max-w-6xl gap-5 px-4 sm:grid-cols-2'
          }
        >
          {STEPS.map((step, index) => (
            <TiltCard key={step.title} as="li" className={`flex flex-col p-7 ${pinned ? 'h-[25rem] w-[min(80vw,27rem)] shrink-0' : ''}`}>
              <div className="flex items-start justify-between">
                <span aria-hidden className="text-outline font-display text-7xl font-bold leading-none transition-colors duration-500 group-hover/tilt:[-webkit-text-stroke:1px_#2de2ff]">
                  0{index + 1}
                </span>
                <span aria-hidden className="hud-label text-ink-faint">
                  stage {index + 1}/4
                </span>
              </div>
              <div className="my-6 flex flex-1 items-center">{step.visual}</div>
              <h2 className="font-display text-2xl font-semibold text-ink">{step.title}</h2>
              <p className="mt-2 text-sm leading-relaxed text-ink-dim">{step.text}</p>
            </TiltCard>
          ))}
        </ol>
      </section>

      <Capabilities />
      <Transcript />
      <Stats />
      <FinalCall />
    </div>
  )
}

function Hero() {
  const cta = useMagnetic<HTMLAnchorElement>(0.35)
  return (
    <section data-hero className="relative mx-auto flex min-h-[calc(100svh-4.5rem)] max-w-6xl flex-col justify-center px-4 pb-24 pt-10">
      <TargetFrame />
      <div data-hero-parallax className="relative max-w-3xl">
        <p className="inline-flex items-center gap-3 rounded-full border border-neon/30 bg-neon/[0.06] py-1.5 pl-2 pr-4 text-sm font-medium text-[#c9f6ff] backdrop-blur">
          <span className="flex items-center gap-1.5 rounded-full bg-ok/15 px-2 py-0.5 font-mono text-[0.65rem] tracking-widest text-ok" aria-hidden>
            <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-ok shadow-[0_0_8px_#3dffb0]" />
            LIVE
          </span>
          Practise with an AI interviewer
        </p>
        <h1 className="mt-7 font-display text-5xl font-semibold leading-[0.95] tracking-[-0.035em] text-ink sm:text-7xl lg:text-[5.6rem]">
          <DecryptText text="Practise interviews" duration={1000} />{' '}
          <DecryptText text="on any topic" className="text-brand" delay={250} duration={1100} />
        </h1>
        <p className="mt-7 max-w-xl text-lg leading-relaxed text-ink-dim sm:text-xl">
          A spoken interview in the style you choose, with real follow-up questions, then a clear report on what you
          got right and what to work on next.
        </p>
        <div className="mt-10 flex flex-wrap items-center gap-4">
          <Link ref={cta} to="/new" className={`${ctaClass} px-8 py-4 text-base`}>
            Get Started
            <span aria-hidden className="font-mono text-lg leading-none">→</span>
          </Link>
          <Link to="/history" className={`${ghostClass} px-7 py-4 text-base`}>
            Your interviews
          </Link>
        </div>
        <ul className="mt-10 flex flex-wrap gap-2" aria-label="What you get">
          {HIGHLIGHTS.map((label, index) => (
            <li key={label} className="flex items-center gap-2 rounded-md border border-line bg-void/50 px-3 py-1.5 text-sm text-ink-soft backdrop-blur">
              <span aria-hidden className="font-mono text-[0.65rem] text-neon">
                0{index + 1}
              </span>
              {label}
            </li>
          ))}
        </ul>
      </div>
      <div aria-hidden className="absolute bottom-6 left-1/2 flex -translate-x-1/2 flex-col items-center gap-3">
        <span className="hud-label text-ink-faint">scroll to explore</span>
        <span className="relative h-12 w-px overflow-hidden bg-line">
          <span className="animate-scan absolute inset-x-0 top-0 h-4 bg-neon" />
        </span>
      </div>
    </section>
  )
}

/** HUD annotations framing the 3D core on the right of the hero. */
function TargetFrame() {
  const labels = [
    { text: 'voice synth · kokoro', cls: 'right-[18%] top-[4%]', line: 'left' },
    { text: 'follow-up engine', cls: 'right-[9%] top-[30%]', line: 'left' },
    { text: 'rubric grader · 2 criteria', cls: 'right-[9%] bottom-[25%]', line: 'left' },
    { text: 'gaze estimator · on-device', cls: 'left-[18%] bottom-[2%]', line: 'right' },
  ]
  return (
    <div aria-hidden className="pointer-events-none absolute right-[-8%] top-[47%] hidden h-[34rem] w-[34rem] -translate-y-1/2 lg:block">
      <div className="absolute inset-[18%] rounded-full border border-dashed border-neon/20 animate-spin-slow" />
      <div className="absolute inset-[10%] rounded-full border border-plasma/10 animate-spin-reverse" />
      {/* Corner brackets */}
      {['left-[14%] top-[14%] border-l border-t', 'right-[14%] top-[14%] border-r border-t', 'left-[14%] bottom-[14%] border-l border-b', 'right-[14%] bottom-[14%] border-r border-b'].map((cls) => (
        <span key={cls} className={`absolute h-6 w-6 border-neon/70 ${cls}`} />
      ))}
      {labels.map((label, index) => (
        <div
          key={label.text}
          className={`animate-float absolute flex items-center gap-2 ${label.cls}`}
          style={{ animationDelay: `${index * 0.8}s` }}
        >
          {label.line === 'left' && <span className="h-px w-10 bg-gradient-to-r from-transparent to-neon/70" />}
          <span className="rounded border border-line bg-void/70 px-2 py-1 font-mono text-[0.62rem] uppercase tracking-[0.18em] text-ink-soft backdrop-blur">
            <span className="mr-1.5 text-ok">●</span>
            {label.text}
          </span>
          {label.line === 'right' && <span className="h-px w-10 bg-gradient-to-l from-transparent to-neon/70" />}
        </div>
      ))}
    </div>
  )
}

function Marquee() {
  const words = [...MARQUEE, ...MARQUEE]
  return (
    <div aria-hidden className="relative overflow-hidden border-y border-line bg-void/40 py-6 backdrop-blur-sm">
      <div className="animate-marquee flex w-max gap-10">
        {words.map((word, i) => (
          <span key={i} className="flex items-center gap-10 font-display text-4xl font-semibold uppercase tracking-tight sm:text-6xl">
            <span className={i % 2 ? 'text-outline' : 'text-ink/90'}>{word}</span>
            <span className="text-2xl text-neon">✦</span>
          </span>
        ))}
      </div>
    </div>
  )
}

function SectionHeading({ kicker, title, center = false }: { kicker: string; title: string; center?: boolean }) {
  return (
    <div className={center ? 'text-center' : ''}>
      <p aria-hidden className={`hud-label flex items-center gap-3 ${center ? 'justify-center' : ''}`}>
        <span className="h-px w-10 bg-gradient-to-r from-transparent to-neon" />
        {kicker}
      </p>
      <h2 className="mt-4 max-w-3xl font-display text-4xl font-semibold leading-[1.02] tracking-[-0.03em] text-ink sm:text-6xl">{title}</h2>
    </div>
  )
}

function Capabilities() {
  return (
    <section className="relative mx-auto max-w-6xl px-4 py-28">
      <div data-reveal>
        <SectionHeading kicker="// capabilities" title="An interviewer that listens, probes and keeps score." />
      </div>
      <div className="mt-14 grid gap-5 md:grid-cols-6">
        <div data-reveal className="md:col-span-4">
          <TiltCard className="h-full p-8">
            <p aria-hidden className="hud-label">module 01</p>
            <h3 className="mt-3 font-display text-3xl font-semibold text-ink">Voice interview</h3>
            <p className="mt-2 max-w-md text-ink-dim">
              Maya speaks every question aloud with a natural voice made on your own computer. Answer out loud with live
              captions, or type if you prefer.
            </p>
            <Waveform bars={56} className="mt-8 h-24" />
          </TiltCard>
        </div>
        <div data-reveal className="md:col-span-2">
          <TiltCard className="h-full p-8">
            <p aria-hidden className="hud-label">module 02</p>
            <h3 className="mt-3 font-display text-2xl font-semibold text-ink">Follow-up questions</h3>
            <p className="mt-2 text-sm text-ink-dim">Thin answer? She digs deeper, up to two follow-ups per question, and returns to weak areas.</p>
            <FollowUpTree />
          </TiltCard>
        </div>
        <div data-reveal className="md:col-span-3">
          <TiltCard className="h-full p-8">
            <p aria-hidden className="hud-label">module 03</p>
            <h3 className="mt-3 font-display text-2xl font-semibold text-ink">Questions from your notes</h3>
            <p className="mt-2 text-sm text-ink-dim">Upload a PDF or TXT. Every question is checked against the page it cites.</p>
            <div className="mt-6">
              <DocumentScan />
            </div>
          </TiltCard>
        </div>
        <div data-reveal className="md:col-span-3">
          <TiltCard className="h-full p-8">
            <p aria-hidden className="hud-label text-ok">module 04</p>
            <h3 className="mt-3 font-display text-2xl font-semibold text-ink">Eye-contact feedback</h3>
            <p className="mt-2 text-sm text-ink-dim">With your consent, estimated in the browser. Numbers only: nothing is recorded, and it never touches your score.</p>
            <div className="mt-6">
              <GazeReticle />
            </div>
          </TiltCard>
        </div>
      </div>
    </section>
  )
}

/** A sample exchange that types itself out when scrolled into view. */
function Transcript() {
  const [ref, seen] = useInView<HTMLDivElement>()
  const animate = canAnimate()
  const [line, setLine] = useState(animate ? 0 : TRANSCRIPT.length)
  const [chars, setChars] = useState(0)

  useEffect(() => {
    if (!seen || line >= TRANSCRIPT.length) return
    const full = TRANSCRIPT[line].text.length
    const timer = window.setTimeout(
      () => {
        if (chars < full) setChars((n) => Math.min(full, n + 2))
        else {
          setLine((n) => n + 1)
          setChars(0)
        }
      },
      chars < full ? 16 : 420,
    )
    return () => window.clearTimeout(timer)
  }, [seen, line, chars])

  return (
    <section className="relative mx-auto max-w-6xl px-4 py-24">
      <div className="grid items-center gap-12 lg:grid-cols-[1fr_1.3fr]">
        <div data-reveal>
          <SectionHeading kicker="// sample session" title="It sounds like a real interview." />
          <p className="mt-6 max-w-md text-ink-dim">
            Maya reacts to what you said, asks the follow-up a person would ask, and grades each answer against a rubric,
            quoting your own words as evidence.
          </p>
        </div>
        <div data-reveal ref={ref} className="surface overflow-hidden p-0">
          <div className="flex items-center justify-between border-b border-line px-4 py-3">
            <div className="flex gap-1.5" aria-hidden>
              <span className="h-2.5 w-2.5 rounded-full bg-err/70" />
              <span className="h-2.5 w-2.5 rounded-full bg-warn/70" />
              <span className="h-2.5 w-2.5 rounded-full bg-ok/70" />
            </div>
            <span aria-hidden className="hud-label text-ink-faint">
              session.log · sample
            </span>
          </div>
          <div className="min-h-[21rem] space-y-3 p-5 font-mono text-[0.8rem] leading-relaxed">
            {TRANSCRIPT.map((entry, index) => {
              if (index > line) return null
              const text = index < line ? entry.text : entry.text.slice(0, chars)
              return (
                <p key={index} className="grid grid-cols-[3.2rem_4.4rem_1fr] gap-2">
                  <span className="text-ink-faint">{entry.at}</span>
                  <span className={WHO_TONE[entry.who]}>{entry.who}</span>
                  <span className={entry.who === 'ENGINE' || entry.who === 'GRADER' ? 'text-ink-dim' : 'text-ink-soft'}>
                    {text}
                    {index === line && <span aria-hidden className="ml-0.5 inline-block h-3.5 w-1.5 animate-blink bg-neon align-middle" />}
                  </span>
                </p>
              )
            })}
          </div>
        </div>
      </div>
    </section>
  )
}

function CountUp({ to, active }: { to: number; active: boolean }) {
  const [value, setValue] = useState(canAnimate() ? 0 : to)
  useEffect(() => {
    if (!active || !canAnimate()) return
    let frame = 0
    const start = performance.now()
    const tick = (now: number) => {
      const t = Math.min(1, (now - start) / 1400)
      setValue(Math.round(to * (1 - Math.pow(1 - t, 4))))
      if (t < 1) frame = requestAnimationFrame(tick)
    }
    frame = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(frame)
  }, [active, to])
  return <>{value}</>
}

function Stats() {
  const [ref, seen] = useInView<HTMLDivElement>()
  const stats = [
    { value: QUESTION_STYLES.length, label: 'question styles' },
    { value: DIFFICULTIES.length, label: 'difficulty levels' },
    { value: 2, label: 'follow-ups per question, at most' },
    { value: 0, label: 'seconds of video uploaded' },
  ]
  return (
    <div ref={ref} className="relative mx-auto max-w-6xl px-4 py-12">
      <dl className="grid grid-cols-2 gap-px overflow-hidden rounded-2xl border border-line bg-line lg:grid-cols-4">
        {stats.map((stat) => (
          <div key={stat.label} className="flex flex-col-reverse bg-void/80 p-7 backdrop-blur">
            <dt className="mt-2 font-mono text-[0.7rem] uppercase tracking-[0.18em] text-ink-dim">{stat.label}</dt>
            <dd className="font-display text-6xl font-semibold tabular-nums text-ink">
              <span className="text-brand">
                <CountUp to={stat.value} active={seen} />
              </span>
            </dd>
          </div>
        ))}
      </dl>
    </div>
  )
}

function FinalCall() {
  const cta = useMagnetic<HTMLAnchorElement>(0.4)
  return (
    <section className="relative mx-auto flex min-h-[80vh] max-w-6xl flex-col items-center justify-center px-4 py-24 text-center">
      <div aria-hidden className="pointer-events-none absolute inset-0 bg-[radial-gradient(closest-side,rgba(3,4,10,0.6),rgba(3,4,10,0.25)_60%,transparent)]" />
      <div data-reveal className="relative flex flex-col items-center">
        <SectionHeading kicker="// ready when you are" title="Your next interview starts with one sentence." center />
        <Link ref={cta} to="/new" className={`${ctaClass} mt-12 px-10 py-5 text-lg`}>
          Start an interview
          <span aria-hidden className="font-mono">↗</span>
        </Link>
        <p className="mt-10 text-sm text-ink-faint">Scores are a rubric-based practice estimate, not a hiring decision.</p>
      </div>
    </section>
  )
}
