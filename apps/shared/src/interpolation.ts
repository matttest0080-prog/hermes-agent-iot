export const INTERPOLATION_RE = /\{!([^}\n]+)\}/g

/** Linear-time `{!...}` check: no regex backtracking on strings with many `{!` openers. */
export const hasInterpolation = (s: string): boolean => {
  let open = -1
  for (let i = 0; i < s.length; i++) {
    const ch = s[i]
    if (open >= 0) {
      if (ch === '\n') {
        open = -1
      } else if (ch === '}' && i > open + 2) {
        return true
      }
    } else if (ch === '{' && s[i + 1] === '!') {
      open = i
      i += 1
    }
  }
  return false
}
