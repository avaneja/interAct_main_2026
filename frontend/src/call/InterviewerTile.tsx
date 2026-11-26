import type { InterviewerActivity } from './CallStage'
import OrbCanvas from './OrbCanvas'

const STATUS: Record<InterviewerActivity, string> = {
  speaking: 'Speaking',
  listening: 'Listening',
  thinking: 'Thinking…',
  idle: 'Camera off',
}

const DOT: Record<InterviewerActivity, string> = {
  speaking: 'bg-neon shadow-[0_0_8px_#2de2ff]',
  listening: 'bg-ok shadow-[0_0_8px_#3dffb0]',
  thinking: 'bg-plasma shadow-[0_0_8px_#8c5cff]',
  idle: 'bg-ink-faint',
}

/**
 * The interviewer's tile, as in a video call where they keep their camera off.
 * There is no face: a living particle orb (WebGL, with a CSS orb underneath as
 * the fallback) shows what she is doing: churning while she speaks, breathing
 * while she listens, spinning while she thinks. Only her voice is heard.
 */
export default function InterviewerTile({ name, activity = 'idle' }: { name: string; activity?: InterviewerActivity }) {
  const speaking = activity === 'speaking'
  return (
    <div className="bg-call-host relative flex h-full w-full items-center justify-center overflow-hidden rounded-2xl border border-line shadow-[0_0_60px_-20px_rgba(45,226,255,0.45)] [&:has([data-ready])_.css-orb]:opacity-0">
      <div aria-hidden className="bg-grid absolute inset-0 opacity-60 [mask-image:radial-gradient(circle_at_center,black,transparent_75%)]" />

      {/* The CSS orb: always present beneath the WebGL one, and the whole orb where WebGL is missing. */}
      <div className="relative flex h-32 w-32 items-center justify-center sm:h-56 sm:w-56">
        {speaking && (
          <>
            <span className="animate-speaking absolute inset-0 rounded-full border border-neon/60" aria-hidden />
            <span className="animate-speaking absolute inset-0 rounded-full border border-plasma/50 [animation-delay:0.7s]" aria-hidden />
          </>
        )}
        <span
          aria-hidden
          className={`css-orb absolute inset-[18%] rounded-full bg-[radial-gradient(circle_at_35%_30%,rgba(255,255,255,0.9),rgba(45,226,255,0.55)_30%,rgba(140,92,255,0.35)_65%,transparent_72%)] blur-[2px] transition-[transform,opacity] duration-700 ${
            speaking ? 'scale-110' : activity === 'thinking' ? 'scale-95' : 'scale-100'
          }`}
        />
      </div>
      <OrbCanvas activity={activity} />

      {/* HUD frame */}
      <span aria-hidden className="pointer-events-none absolute left-3 top-3 h-5 w-5 border-l border-t border-neon/60" />
      <span aria-hidden className="pointer-events-none absolute bottom-3 right-3 h-5 w-5 border-b border-r border-neon/60" />

      <p className="absolute bottom-3 left-3 flex items-center gap-2 rounded-lg border border-line bg-void/70 py-1 pl-1 pr-3 text-xs font-semibold text-ink backdrop-blur">
        <span className="flex h-6 w-6 items-center justify-center rounded-md bg-gradient-to-br from-neon to-plasma font-display text-sm font-bold text-void">
          {(name[0] ?? 'I').toUpperCase()}
        </span>
        <span>{name} · AI interviewer</span>
      </p>
      <p
        className="absolute right-3 top-3 flex items-center gap-1.5 rounded-lg border border-line bg-void/70 px-3 py-1 font-mono text-[0.7rem] font-medium tracking-wide text-ink-soft backdrop-blur"
        role="status"
      >
        <span className={`h-2 w-2 rounded-full ${DOT[activity]} ${activity !== 'idle' ? 'animate-pulse' : ''}`} aria-hidden />
        {STATUS[activity]}
      </p>
    </div>
  )
}
