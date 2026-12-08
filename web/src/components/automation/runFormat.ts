/** 종료-시작 소요 시간(ms). 종료 전이거나 시각이 올바르지 않으면 null. */
export function durationMs(startedAt: string, finishedAt: string | null): number | null {
  if (finishedAt === null) return null
  const s = Date.parse(startedAt)
  const f = Date.parse(finishedAt)
  if (Number.isNaN(s) || Number.isNaN(f) || f < s) return null
  return f - s
}

/** ms → "1시간 2분 3초" 형태. 1초 미만은 "1초 미만". */
export function formatDuration(ms: number): string {
  const total = Math.floor(ms / 1000)
  if (total < 1) return '1초 미만'
  const h = Math.floor(total / 3600)
  const m = Math.floor((total % 3600) / 60)
  const s = total % 60
  const parts: string[] = []
  if (h) parts.push(`${h}시간`)
  if (m) parts.push(`${m}분`)
  if (s) parts.push(`${s}초`)
  return parts.join(' ')
}

export function runDurationLabel(startedAt: string, finishedAt: string | null): string {
  const ms = durationMs(startedAt, finishedAt)
  return ms === null ? '—' : formatDuration(ms)
}
