import { useId } from 'react'

/** InterAct's mark: a hexagonal chip with a spinning orbit and a three-node neural core. */
export default function LogoMark({ size = 34, className = '' }: { size?: number; className?: string }) {
  const id = useId().replace(/:/g, '')
  return (
    <svg width={size} height={size} viewBox="0 0 48 48" fill="none" aria-hidden className={className}>
      <defs>
        <linearGradient id={`g${id}`} x1="0" y1="0" x2="48" y2="48" gradientUnits="userSpaceOnUse">
          <stop stopColor="#2de2ff" />
          <stop offset="0.55" stopColor="#8c5cff" />
          <stop offset="1" stopColor="#ff4fd8" />
        </linearGradient>
        <radialGradient id={`c${id}`} cx="0.5" cy="0.5" r="0.5">
          <stop stopColor="#2de2ff" stopOpacity="0.45" />
          <stop offset="1" stopColor="#2de2ff" stopOpacity="0" />
        </radialGradient>
      </defs>
      <circle cx="24" cy="24" r="20" fill={`url(#c${id})`} />
      <path d="M24 3.5 41.8 13.75v20.5L24 44.5 6.2 34.25v-20.5L24 3.5Z" stroke={`url(#g${id})`} strokeWidth="1.6" />
      <g className="animate-spin-slow" style={{ transformOrigin: '24px 24px' }}>
        <circle cx="24" cy="24" r="13" stroke="#2de2ff" strokeOpacity="0.55" strokeWidth="1" strokeDasharray="2 3.2" />
        <circle cx="37" cy="24" r="1.6" fill="#ffffff" />
      </g>
      <path d="M24 17.5 30 28H18l6-10.5Z" stroke={`url(#g${id})`} strokeWidth="1.2" strokeLinejoin="round" />
      <circle cx="24" cy="17.5" r="2.4" fill="#2de2ff" />
      <circle cx="30" cy="28" r="2.4" fill="#8c5cff" />
      <circle cx="18" cy="28" r="2.4" fill="#ff4fd8" />
    </svg>
  )
}
