import type { PoseKey } from '../three/NeuralScene'

/** Which camera pose of the background scene a page uses. */
export function poseFor(pathname: string): PoseKey {
  if (pathname === '/') return 'home'
  if (pathname === '/sign-in') return 'auth'
  if (pathname === '/history') return 'archive'
  if (pathname.startsWith('/new')) return 'setup'
  const session = pathname.match(/^\/sessions\/[^/]+\/([a-z]+)$/)
  if (session) {
    if (session[1] === 'interview') return 'call'
    if (session[1] === 'report') return 'report'
    return 'setup'
  }
  return 'lost'
}
