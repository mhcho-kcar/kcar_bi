import type { SourceEntry } from '@/types/api'

export interface SourceCounts {
  total: number
  verified: number
  robotsChecked: number
  autoCollect: number
}

/** 단순 개수 집계. autoCollect 는 서버가 계산한 값을 그대로 센다. */
export function countSources(rows: SourceEntry[]): SourceCounts {
  return {
    total: rows.length,
    verified: rows.filter((r) => r.status === 'verified').length,
    robotsChecked: rows.filter((r) => !!r.robotsCheckedAt).length,
    autoCollect: rows.filter((r) => r.autoCollect === true).length,
  }
}

export const KIND_LABEL: Record<SourceEntry['kind'], string> = {
  api: 'API',
  file: '파일',
  web: '웹',
  news: '뉴스',
  manual: '수동',
}

/** http/https URL 만 링크로 허용한다. */
export function safeHttpUrl(url: string | null | undefined): string | null {
  return url && /^https?:\/\//i.test(url) ? url : null
}

export interface SourceFilter {
  tier: string
  status: string
  kind: string
  query: string
}

export const EMPTY_FILTER: SourceFilter = { tier: '', status: '', kind: '', query: '' }

/** 빈 문자열은 '전체'. 소스명 검색은 대소문자 무시 부분 일치. */
export function filterSources(rows: SourceEntry[], f: SourceFilter): SourceEntry[] {
  const q = f.query.trim().toLowerCase()
  return rows.filter(
    (r) =>
      (!f.tier || String(r.tier) === f.tier) &&
      (!f.status || r.status === f.status) &&
      (!f.kind || r.kind === f.kind) &&
      (!q || r.name.toLowerCase().includes(q)),
  )
}

/** 자동 수집 안 함 사유 표시 대상(unverified / forbidden) */
export function isBlockedNotice(r: SourceEntry): boolean {
  return r.status === 'unverified' || r.tosStatus === 'forbidden'
}
