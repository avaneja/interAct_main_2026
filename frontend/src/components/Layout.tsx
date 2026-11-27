import { useEffect, useState } from 'react'
import { Link, NavLink, Outlet, useLocation, useMatch } from 'react-router'
import AuthProvider from '../auth/AuthProvider'
import { useAuth } from '../auth/context'
import BackgroundScene from '../fx/BackgroundScene'
import BootSequence from '../fx/BootSequence'
import Cursor from '../fx/Cursor'
import { canAnimate } from '../fx/env'
import LogoMark from '../fx/LogoMark'
import RouteTransition from '../fx/RouteTransition'
import { scrollToTop, useSmoothScroll } from '../fx/smoothScroll'
import SystemHud from '../fx/SystemHud'

const navClass = ({ isActive }: { isActive: boolean }) =>
  `relative rounded-lg px-3.5 py-1.5 text-sm font-medium transition-all duration-300 ${
    isActive
      ? 'bg-neon/10 text-white shadow-[inset_0_0_0_1px_rgba(45,226,255,0.4),0_0_20px_-6px_rgba(45,226,255,0.6)]'
      : 'text-ink-dim hover:bg-white/[0.05] hover:text-ink'
  }`

function NavItem({ to, children }: { to: string; children: string }) {
  return (
    <NavLink to={to} className={navClass}>
      {({ isActive }) => (
        <>
          {children}
          {isActive && (
            <span aria-hidden className="absolute -bottom-[7px] left-1/2 h-px w-6 -translate-x-1/2 bg-neon shadow-[0_0_8px_2px_rgba(45,226,255,0.8)]" />
          )}
        </>
      )}
    </NavLink>
  )
}

function Account() {
  const { state, signOut } = useAuth()
  const [busy, setBusy] = useState(false)
  const [failed, setFailed] = useState(false)

  if (state.status === 'signed-out') return <NavItem to="/sign-in">Sign in</NavItem>
  if (state.status !== 'signed-in') return null

  async function handleSignOut() {
    setBusy(true)
    setFailed(false)
    try {
      await signOut()
    } catch {
      setFailed(true)
    } finally {
      setBusy(false)
    }
  }

  const { user } = state
  const name = user.display_name || user.email || 'Signed in'
  return (
    <div className="flex items-center gap-2 border-l border-line pl-3">
      <span
        aria-hidden
        className="flex h-7 w-7 items-center justify-center rounded-md border border-plasma/40 bg-plasma/15 font-mono text-xs font-semibold text-[#d9ccff]"
      >
        {name.slice(0, 1).toUpperCase()}
      </span>
      <span className="hidden max-w-40 truncate text-sm font-medium text-ink-soft sm:inline" title={user.email ?? undefined}>
        {name}
      </span>
      <button
        type="button"
        onClick={handleSignOut}
        disabled={busy}
        className="rounded-lg px-3 py-1.5 text-sm font-medium text-ink-dim transition-colors hover:bg-white/[0.05] hover:text-ink disabled:text-ink-faint"
      >
        Sign out
      </button>
      {failed && (
        <span role="alert" className="text-xs font-medium text-err">
          Could not sign out. Try again.
        </span>
      )}
    </div>
  )
}

export default function Layout() {
  const { pathname } = useLocation()
  // The interview call needs room for the interviewer and the answer panel side by side, and stays calm.
  const inCall = useMatch('/sessions/:id/interview') !== null
  const home = pathname === '/'
  const [fx] = useState(canAnimate)
  useSmoothScroll(!inCall)

  useEffect(() => {
    scrollToTop()
  }, [pathname])

  return (
    <AuthProvider>
      <BackgroundScene />
      <div aria-hidden className="fx-vignette" />
      <div className="relative z-10 flex min-h-screen flex-col overflow-x-clip text-ink">
        <header className="sticky top-0 z-40 px-3 pt-3">
          <nav
            className={`mx-auto flex ${inCall ? 'max-w-6xl' : 'max-w-5xl'} flex-wrap items-center justify-between gap-3 rounded-2xl border border-line bg-void/55 px-3 py-2 shadow-[0_20px_50px_-25px_rgba(0,0,0,0.9),inset_0_1px_0_rgba(255,255,255,0.04)] backdrop-blur-xl`}
          >
            <Link to="/" className="group flex items-center gap-2.5 rounded-lg pr-2 focus:outline-none focus-visible:ring-2 focus-visible:ring-neon">
              <LogoMark size={32} className="transition-transform duration-500 group-hover:rotate-[60deg]" />
              <span className="font-display text-lg font-semibold tracking-tight text-ink">InterAct</span>
              <span aria-hidden className="hud-label hidden rounded border border-line px-1.5 py-0.5 text-[0.6rem] text-ink-faint lg:inline">
                ai·v2
              </span>
            </Link>
            <div className="flex flex-wrap items-center gap-1">
              <NavItem to="/new">New interview</NavItem>
              <NavItem to="/practice">Practice</NavItem>
              <NavItem to="/history">History</NavItem>
              <Account />
            </div>
          </nav>
        </header>
        <main className={home ? 'w-full flex-1' : `mx-auto w-full flex-1 px-4 pb-20 pt-10 ${inCall ? 'max-w-6xl pb-8' : 'max-w-5xl'}`}>
          <Outlet />
        </main>
        {!inCall && (
          <footer className="relative mx-auto flex w-full max-w-5xl flex-wrap items-center justify-between gap-2 border-t border-line px-4 pb-16 pt-6 font-mono text-[0.68rem] tracking-wider text-ink-faint">
            <span>INTERACT · AI INTERVIEW PRACTICE</span>
            <span aria-hidden>
              BUILD 2026.11 · <span className="text-ok">●</span> ALL SYSTEMS NOMINAL
            </span>
          </footer>
        )}
      </div>
      {fx && !inCall && <SystemHud path={pathname} />}
      <RouteTransition />
      <Cursor />
      {fx && <div aria-hidden className="fx-grain" />}
      <BootSequence />
    </AuthProvider>
  )
}
