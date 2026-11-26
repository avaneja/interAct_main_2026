/**
 * Small live diagrams for the home page, drawn with SVG and CSS only. All are
 * decorative (aria-hidden) and freeze for reduced motion.
 */

export function Waveform({ bars = 28, className = '' }: { bars?: number; className?: string }) {
  return (
    <div aria-hidden className={`flex h-16 items-center gap-[3px] ${className}`}>
      {Array.from({ length: bars }, (_, i) => (
        <span
          key={i}
          className="animate-wave w-[3px] flex-1 rounded-full bg-gradient-to-t from-plasma via-neon to-white"
          style={{
            height: `${30 + Math.abs(Math.sin(i * 1.7)) * 70}%`,
            animationDelay: `${(i * 0.07) % 1.1}s`,
            animationDuration: `${0.8 + ((i * 37) % 9) / 10}s`,
          }}
        />
      ))}
    </div>
  )
}

export function TypingPrompt() {
  return (
    <div aria-hidden className="rounded-lg border border-line bg-void/70 p-3 font-mono text-[0.72rem] text-ink-soft">
      <p className="text-ink-faint">› describe your interview</p>
      <p className="mt-1.5">
        <span className="text-neon">interview me on</span> operating systems, scheduling and memory
        <span className="ml-0.5 inline-block h-3 w-1.5 animate-blink bg-neon align-middle" />
      </p>
    </div>
  )
}

export function StyleDial() {
  const segments = 6
  return (
    <svg aria-hidden viewBox="0 0 120 120" className="h-28 w-28">
      <circle cx="60" cy="60" r="52" fill="none" stroke="rgb(148 178 255 / 0.12)" />
      {Array.from({ length: segments }, (_, i) => {
        const a0 = (i / segments) * Math.PI * 2 - Math.PI / 2 + 0.06
        const a1 = ((i + 1) / segments) * Math.PI * 2 - Math.PI / 2 - 0.06
        const r = 44
        const d = `M ${60 + Math.cos(a0) * r} ${60 + Math.sin(a0) * r} A ${r} ${r} 0 0 1 ${60 + Math.cos(a1) * r} ${60 + Math.sin(a1) * r}`
        return (
          <path
            key={i}
            d={d}
            fill="none"
            strokeWidth="7"
            strokeLinecap="round"
            stroke={i === 5 ? '#2de2ff' : 'rgb(140 92 255 / 0.35)'}
            className={i === 5 ? 'drop-shadow-[0_0_6px_#2de2ff]' : ''}
          />
        )
      })}
      <g className="animate-spin-slow" style={{ transformOrigin: '60px 60px' }}>
        <line x1="60" y1="60" x2="60" y2="22" stroke="#ff4fd8" strokeWidth="1.5" />
        <circle cx="60" cy="22" r="3" fill="#ff4fd8" />
      </g>
      <circle cx="60" cy="60" r="16" fill="rgb(45 226 255 / 0.08)" stroke="rgb(45 226 255 / 0.5)" />
      <circle cx="60" cy="60" r="3" fill="#2de2ff" />
    </svg>
  )
}

export function MiniGauge({ value = 78 }: { value?: number }) {
  const r = 34
  const c = 2 * Math.PI * r
  return (
    <div aria-hidden className="flex items-center gap-4">
      <svg viewBox="0 0 90 90" className="h-24 w-24 -rotate-90">
        <circle cx="45" cy="45" r={r} fill="none" stroke="rgb(148 178 255 / 0.12)" strokeWidth="6" />
        <circle
          cx="45"
          cy="45"
          r={r}
          fill="none"
          stroke="url(#gauge-grad)"
          strokeWidth="6"
          strokeLinecap="round"
          strokeDasharray={`${(c * value) / 100} ${c}`}
          className="drop-shadow-[0_0_6px_rgba(45,226,255,0.8)]"
        />
        <defs>
          <linearGradient id="gauge-grad">
            <stop stopColor="#2de2ff" />
            <stop offset="1" stopColor="#8c5cff" />
          </linearGradient>
        </defs>
      </svg>
      <div className="flex-1 space-y-2">
        {[92, 64, 81].map((w, i) => (
          <div key={i} className="h-1.5 overflow-hidden rounded-full bg-white/[0.06]">
            <div className="h-full rounded-full bg-gradient-to-r from-neon to-plasma" style={{ width: `${w}%` }} />
          </div>
        ))}
      </div>
    </div>
  )
}

export function FollowUpTree() {
  return (
    <svg aria-hidden viewBox="0 0 220 110" className="h-28 w-full">
      <g fill="none" strokeWidth="1.4">
        <path d="M20 55 C 70 55, 70 20, 110 20" stroke="rgb(45 226 255 / 0.25)" />
        <path d="M20 55 C 70 55, 70 90, 110 90" stroke="rgb(140 92 255 / 0.25)" />
        <path d="M110 20 C 150 20, 150 40, 195 40" stroke="rgb(255 79 216 / 0.25)" />
        <path d="M20 55 C 70 55, 70 20, 110 20" stroke="#2de2ff" strokeDasharray="6 14" className="animate-dash" />
        <path d="M110 20 C 150 20, 150 40, 195 40" stroke="#ff4fd8" strokeDasharray="6 14" className="animate-dash" />
      </g>
      {[
        [20, 55, '#2de2ff', 'Q1'],
        [110, 20, '#2de2ff', 'F1'],
        [110, 90, '#8c5cff', 'Q2'],
        [195, 40, '#ff4fd8', 'F2'],
      ].map(([x, y, color, label]) => (
        <g key={label as string}>
          <circle cx={x as number} cy={y as number} r="9" fill="#03040a" stroke={color as string} strokeWidth="1.4" />
          <text x={x as number} y={(y as number) + 3} textAnchor="middle" fontSize="7" fontFamily="JetBrains Mono, monospace" fill={color as string}>
            {label}
          </text>
        </g>
      ))}
    </svg>
  )
}

export function DocumentScan() {
  return (
    <div aria-hidden className="relative h-28 overflow-hidden rounded-lg border border-line bg-void/70 p-3">
      {[90, 70, 95, 60, 85, 75, 40].map((w, i) => (
        <div
          key={i}
          className={`mb-1.5 h-1.5 rounded-full ${i === 3 || i === 4 ? 'bg-neon/60 shadow-[0_0_8px_rgba(45,226,255,0.6)]' : 'bg-white/10'}`}
          style={{ width: `${w}%` }}
        />
      ))}
      <span className="absolute bottom-2 right-2 rounded border border-neon/40 bg-neon/10 px-1.5 font-mono text-[0.6rem] text-neon">p. 4</span>
      <div className="animate-scan absolute inset-x-0 top-0 h-3 bg-gradient-to-b from-transparent via-neon/40 to-transparent" />
    </div>
  )
}

export function GazeReticle() {
  return (
    <div aria-hidden className="relative flex h-28 items-center justify-center">
      <div className="absolute h-24 w-24 rounded-full border border-dashed border-ok/30 animate-spin-reverse" />
      <div className="absolute h-14 w-14 rounded-full border border-ok/50" />
      <div className="absolute h-px w-28 bg-gradient-to-r from-transparent via-ok/50 to-transparent" />
      <div className="absolute h-28 w-px bg-gradient-to-b from-transparent via-ok/50 to-transparent" />
      <div className="animate-track h-3 w-3 rounded-full bg-ok shadow-[0_0_14px_#3dffb0]" />
      <span className="absolute right-0 top-1 font-mono text-[0.6rem] text-ok">EYE · 0.92</span>
    </div>
  )
}
