import { Link } from 'react-router'
import { ghostClass } from '../lib/styles'

export default function NotFoundPage() {
  return (
    <section className="relative mx-auto flex min-h-[60vh] max-w-lg flex-col items-center justify-center text-center">
      <div aria-hidden className="pointer-events-none absolute -inset-16 -z-10 bg-[radial-gradient(closest-side,rgba(3,4,10,0.7),transparent)]" />
      <p aria-hidden className="font-display text-[8rem] font-bold leading-none tracking-tighter">
        <span className="text-outline">4</span>
        <span className="text-brand">0</span>
        <span className="text-outline">4</span>
      </p>
      <p aria-hidden className="hud-label mt-2 text-err">signal lost · route not mapped</p>
      <h1 className="mt-6 font-display text-3xl font-semibold text-ink">Page not found</h1>
      <p className="mt-2 text-ink-dim">This address does not match any InterAct page.</p>
      <Link to="/" className={`${ghostClass} mt-8`}>
        Go to the home page
      </Link>
    </section>
  )
}
