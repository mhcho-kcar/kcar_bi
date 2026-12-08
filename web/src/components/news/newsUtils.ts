import type { TimelineCategory, TimelineItem } from '@/types/api'

export const CATEGORY_LABEL: Record<TimelineCategory, string> = {
  news: '뉴스',
  service_change: '서비스 변경',
  disclosure: '공시',
}

export const PAGE_SIZE = 10

/** http/https 링크만 허용한다. 그 외(javascript: 등)와 빈 값은 null. */
export function safeHttpUrl(url: string | null | undefined): string | null {
  return url && /^https?:\/\//i.test(url) ? url : null
}

export interface NewsFilter {
  company: string
  category: string
  /** YYYY-MM-DD, 포함. 빈 문자열이면 제한 없음 */
  from: string
  /** YYYY-MM-DD, 포함. 빈 문자열이면 제한 없음 */
  to: string
  query: string
}

export const EMPTY_FILTER: NewsFilter = { company: '', category: '', from: '', to: '', query: '' }

/** 기업·분류·기간(양끝 포함)·제목/요약 검색(대소문자 무시)을 모두 만족하는 항목만 남긴다. 순서는 유지한다. */
export function filterNews(items: TimelineItem[], f: NewsFilter): TimelineItem[] {
  const q = f.query.trim().toLowerCase()
  return items.filter((it) => {
    if (f.company && it.companyId !== f.company) return false
    if (f.category && it.category !== f.category) return false
    const day = it.date.slice(0, 10)
    if (f.from && day < f.from) return false
    if (f.to && day > f.to) return false
    if (q && !it.title.toLowerCase().includes(q) && !it.summary.toLowerCase().includes(q)) return false
    return true
  })
}

export function pageCountOf(total: number, size: number = PAGE_SIZE): number {
  return Math.max(1, Math.ceil(total / size))
}

export function paginate<T>(items: T[], page: number, size: number = PAGE_SIZE): T[] {
  const start = (page - 1) * size
  return items.slice(start, start + size)
}
