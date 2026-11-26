import { useState } from 'react'
import { Navigate, useSearchParams } from 'react-router'
import { ApiError, api, signInUrl } from '../api/client'
import type { SignInProvider } from '../api/types'
import { useAuth } from '../auth/context'
import { Alert, Button, Card, PageTitle, Spinner } from '../components/ui'
import { safeNext } from '../lib/nextPath'
import { ghostClass } from '../lib/styles'
import { useLoad } from '../lib/useLoad'

const PROVIDER_LABELS: Record<SignInProvider, string> = {
  google: 'Continue with Google',
  github: 'Continue with GitHub',
}

function ProviderIcon({ provider }: { provider: SignInProvider }) {
  if (provider === 'github') {
    return (
      <svg aria-hidden viewBox="0 0 16 16" className="h-4 w-4 fill-current">
        <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z" />
      </svg>
    )
  }
  return (
    <svg aria-hidden viewBox="0 0 48 48" className="h-4 w-4">
      <path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z" />
      <path fill="#FF3D00" d="m6.3 14.7 6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z" />
      <path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z" />
      <path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z" />
    </svg>
  )
}

export default function SignInPage() {
  const { state } = useAuth()
  const [params] = useSearchParams()
  const next = safeNext(params.get('next'))

  if (state.status === 'signed-in') return <Navigate to={next} replace />
  if (state.status === 'loading') {
    return (
      <div className="flex justify-center py-16 text-ink-dim">
        <Spinner />
      </div>
    )
  }
  return <SignInOptions next={next} failed={params.get('error') === 'failed'} />
}

function SignInOptions({ next, failed }: { next: string; failed: boolean }) {
  const { refresh } = useAuth()
  const options = useLoad((signal) => api.signInOptions(signal), 'sign-in-options')
  const [devBusy, setDevBusy] = useState(false)
  const [devError, setDevError] = useState<string | null>(null)

  async function devSignIn() {
    setDevBusy(true)
    setDevError(null)
    try {
      await api.devSignIn()
      refresh()
    } catch (caught) {
      setDevError(caught instanceof ApiError ? caught.message : 'Something went wrong. Try again.')
    } finally {
      setDevBusy(false)
    }
  }

  const available = options.data
  const nothingSetUp = available && available.providers.length === 0 && !available.dev_login

  return (
    <section className="mx-auto max-w-md">
      <PageTitle kicker="auth · secure channel" title="Sign in to InterAct" subtitle="Your interviews and reports are saved to your account." />

      <div className="space-y-4">
        {failed && (
          <Alert title="Sign-in did not finish">
            You may have cancelled it, or the provider could not be reached. Try again.
          </Alert>
        )}

        <Card className="space-y-3">
          <div aria-hidden className="-mx-6 -mt-6 mb-5 flex items-center justify-between rounded-t-[0.95rem] border-b border-line bg-white/[0.02] px-6 py-3 font-mono text-[0.65rem] uppercase tracking-[0.18em] text-ink-faint">
            <span className="flex items-center gap-2 text-ok">
              <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-ok shadow-[0_0_8px_#3dffb0]" />
              channel secure
            </span>
            <span>oauth 2.0 · tls</span>
          </div>
          {options.loading && (
            <div className="flex justify-center py-4 text-ink-dim">
              <Spinner />
            </div>
          )}
          {options.error && (
            <Alert
              action={
                <Button variant="secondary" onClick={options.reload}>
                  Try again
                </Button>
              }
            >
              {options.error.message}
            </Alert>
          )}
          {available?.providers.map((provider) => (
            <a
              key={provider}
              href={signInUrl(provider, next)}
              className={`${ghostClass} w-full py-3`}
            >
              <ProviderIcon provider={provider} />
              {PROVIDER_LABELS[provider]}
            </a>
          ))}
          {available?.dev_login && (
            <div className="space-y-2 border-t border-line pt-3">
              <p className="text-xs text-ink-dim">Development only. Not available on the deployed site.</p>
              <Button variant="secondary" className="w-full" busy={devBusy} onClick={devSignIn}>
                Continue as local test user
              </Button>
            </div>
          )}
          {devError && <Alert>{devError}</Alert>}
          {nothingSetUp && (
            <Alert kind="info" title="No sign-in method is set up">
              Add Google or GitHub keys to backend/.env, as described in docs/oauth-setup.md.
            </Alert>
          )}
        </Card>

        <p className="text-xs text-ink-dim">
          InterAct keeps only your name and email address from Google or GitHub. It never sees your password.
        </p>
      </div>
    </section>
  )
}
