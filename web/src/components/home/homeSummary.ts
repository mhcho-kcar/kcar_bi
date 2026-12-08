import type { Derived, DerivedKind, Observation, SourceEntry } from '@/types/api'

/** 단순 필터·비교만 쓰는 집계 함수 모음. 값 가공·추정 없음. */

const CHECK_TAG = '[확인 필요]'

export interface DataStatusCounts {
  total: number
  needsCheck: number
  undisclosed: number
  sample: number
}

export function countDataStatus(observations: Observation[]): DataStatusCounts {
  return {
    total: observations.length,
    needsCheck: observations.filter((o) => (o.note ?? '').includes(CHECK_TAG)).length,
    undisclosed: observations.filter((o) => o.value === null).length,
    sample: observations.filter((o) => o.nature === 'sample').length,
  }
}

export interface SourceCounts {
  total: number
  verified: number
  autoCollect: number
}

export function countSources(sources: SourceEntry[]): SourceCounts {
  return {
    total: sources.length,
    verified: sources.filter((s) => s.status === 'verified').length,
    autoCollect: sources.filter((s) => s.autoCollect).length,
  }
}

/**
 * 데이터 신선도: 실제 값이 있는 비샘플 관측의 가장 최근 asOf.
 * (미공개·샘플 행의 asOf 는 입력 등록일이라 제외한다.) 없으면 null.
 */
export function latestAsOf(observations: Observation[]): string | null {
  let max: string | null = null
  for (const o of observations) {
    if (o.value === null || o.nature === 'sample') continue
    if (max === null || o.asOf > max) max = o.asOf
  }
  return max
}

/** 해당 기업·지표에서 값이 있는 가장 최근 기간의 관측. 값이 있는 행이 없으면 null. */
export function latestValued(observations: Observation[], companyId: string, metricId: string): Observation | null {
  let best: Observation | null = null
  for (const o of observations) {
    if (o.companyId !== companyId || o.metricId !== metricId || o.value === null) continue
    if (best === null || o.asOf > best.asOf) best = o
  }
  return best
}

/** 값이 없는 기업 표시에 쓸 미공개 행(가장 최근 기간). */
export function latestAny(observations: Observation[], companyId: string, metricId: string): Observation | null {
  let best: Observation | null = null
  for (const o of observations) {
    if (o.companyId !== companyId || o.metricId !== metricId) continue
    if (best === null || o.period > best.period) best = o
  }
  return best
}

export function findDerived(derived: Derived[], companyId: string, kind: DerivedKind, period: string): Derived | null {
  return derived.find((d) => d.companyId === companyId && d.kind === kind && d.period === period) ?? null
}
