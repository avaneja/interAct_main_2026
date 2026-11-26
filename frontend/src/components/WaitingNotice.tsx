import { useEffect, useState } from 'react'
import { Spinner } from './ui'

const SLOW_AFTER_SECONDS = 45

/** Shown while a slow model call runs, with how long it has taken so far. */
export default function WaitingNotice({ message, startedAt }: { message: string; startedAt: number }) {
  const [now, setNow] = useState(() => Date.now())

  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 1000)
    return () => clearInterval(timer)
  }, [])

  const seconds = Math.max(0, Math.floor((now - startedAt) / 1000))
  return (
    <div className="relative flex items-start gap-3 overflow-hidden rounded-xl border border-neon/30 bg-neon/[0.05] px-4 py-3 text-sm text-[#cdf6ff] backdrop-blur-md" role="status">
      <span aria-hidden className="absolute inset-x-0 bottom-0 h-px overflow-hidden">
        <span className="animate-marquee block h-full w-[200%] bg-[linear-gradient(90deg,transparent,#2de2ff,transparent,transparent)] [animation-duration:2.2s]" />
      </span>
      <span className="mt-0.5 text-neon">
        <Spinner />
      </span>
      <div>
        <p>
          {message} <span className="font-mono tabular-nums text-neon">{seconds}s</span>
        </p>
        <p className="mt-1 text-ink-dim">
          {seconds >= SLOW_AFTER_SECONDS
            ? 'Still working. Local models can be slow; your answer is already saved, so you can keep waiting.'
            : 'With a local model this usually takes 10 to 60 seconds.'}
        </p>
      </div>
    </div>
  )
}
