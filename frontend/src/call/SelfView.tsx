import { useEffect, useRef } from 'react'

/** The candidate's own camera tile, mirrored like a video call. The video stays in the browser. */
export default function SelfView({
  stream,
  name,
  trackingEyes = false,
}: {
  stream: MediaStream | null
  name: string
  /** Eye contact is being estimated, so the candidate can see that it is on. */
  trackingEyes?: boolean
}) {
  const video = useRef<HTMLVideoElement>(null)

  useEffect(() => {
    if (video.current) video.current.srcObject = stream
  }, [stream])

  return (
    <div className="relative h-full w-full overflow-hidden rounded-2xl border border-line bg-[#060914] shadow-[0_0_60px_-24px_rgba(140,92,255,0.5)]">
      {stream ? (
        <video
          ref={video}
          className="h-full w-full -scale-x-100 object-cover"
          autoPlay
          muted
          playsInline
          aria-label="Your camera"
        />
      ) : (
        <div className="bg-grid flex h-full w-full flex-col items-center justify-center gap-3">
          <span className="flex h-20 w-20 items-center justify-center rounded-2xl border border-plasma/50 bg-gradient-to-br from-plasma/30 to-flare/20 font-display text-3xl font-bold text-white shadow-[0_0_30px_-6px_rgba(140,92,255,0.8)]">
            {(name[0] ?? 'Y').toUpperCase()}
          </span>
          <p className="font-mono text-xs tracking-wide text-ink-dim">Camera off</p>
        </div>
      )}
      {/* Viewfinder: corner marks, a centre reticle and a slow scan line. Decorative. */}
      <div aria-hidden className="pointer-events-none absolute inset-0">
        <span className="absolute left-3 top-3 h-5 w-5 border-l border-t border-white/50" />
        <span className="absolute right-3 top-3 h-5 w-5 border-r border-t border-white/50" />
        <span className="absolute bottom-3 left-3 h-5 w-5 border-b border-l border-white/50" />
        <span className="absolute bottom-3 right-3 h-5 w-5 border-b border-r border-white/50" />
        {stream && trackingEyes && (
          <span className="absolute left-1/2 top-[40%] h-20 w-28 -translate-x-1/2 -translate-y-1/2 rounded-[40%] border border-dashed border-ok/50" />
        )}
        <span className="animate-scan absolute inset-x-0 top-0 h-10 bg-gradient-to-b from-transparent via-neon/[0.07] to-transparent [animation-duration:6s]" />
      </div>
      <p className="absolute bottom-3 left-3 flex items-center gap-2 rounded-lg border border-line bg-void/70 px-3 py-1 text-xs font-semibold text-ink backdrop-blur">
        You
        <span aria-hidden className="font-mono text-[0.6rem] font-normal tracking-widest text-ink-faint">
          LOCAL ONLY
        </span>
      </p>
      {stream && trackingEyes && (
        <p className="absolute right-3 top-3 flex items-center gap-1.5 rounded-lg border border-ok/40 bg-void/70 px-3 py-1 font-mono text-[0.7rem] font-medium text-ok backdrop-blur">
          <span className="h-2 w-2 animate-pulse rounded-full bg-ok shadow-[0_0_8px_#3dffb0]" aria-hidden />
          Eye contact tracking on
        </p>
      )}
    </div>
  )
}
