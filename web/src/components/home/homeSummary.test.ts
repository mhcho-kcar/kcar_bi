import { describe, expect, it } from '@jest/globals'
import type { Observation, SourceEntry } from '@/types/api'
import { countDataStatus, countSources, latestAsOf, latestValued } from './homeSummary'

const src = { name: '출처', url: null }
function obs(p: Partial<Observation>): Observation {
  return { companyId: 'kcar', metricId: 'revenue', value: 1, period: '2025', asOf: '2025-12-31', source: src, nature: 'third_party', ...p }
}

describe('countDataStatus', () => {
  it('[확인 필요]·null·sample 건수를 단순 필터로 센다', () => {
    const list = [
      obs({ note: '원문 대조 전 [확인 필요]' }),
      obs({ value: null }),
      obs({ nature: 'sample' }),
      obs({ nature: 'sample', value: null, note: '[확인 필요]' }),
      obs({}),
    ]
    expect(countDataStatus(list)).toEqual({ total: 5, needsCheck: 2, undisclosed: 2, sample: 2 })
  })
  it('빈 목록은 모두 0', () => {
    expect(countDataStatus([])).toEqual({ total: 0, needsCheck: 0, undisclosed: 0, sample: 0 })
  })
})

describe('countSources', () => {
  it('verified 와 autoCollect 개수', () => {
    const s = (status: SourceEntry['status'], autoCollect: boolean) => ({ status, autoCollect }) as SourceEntry
    expect(countSources([s('verified', true), s('verified', false), s('unverified', false)])).toEqual({ total: 3, verified: 2, autoCollect: 1 })
  })
})

describe('latestAsOf / latestValued', () => {
  it('미공개·샘플 행은 신선도에서 제외한다', () => {
    const list = [obs({ asOf: '2025-12-31' }), obs({ value: null, asOf: '2026-12-08' }), obs({ nature: 'sample', asOf: '2026-12-08' })]
    expect(latestAsOf(list)).toBe('2025-12-31')
    expect(latestAsOf([])).toBeNull()
  })
  it('값이 있는 가장 최근 관측을 고르고, 없으면 null', () => {
    const list = [obs({ period: '2024', asOf: '2024-12-31', value: 5 }), obs({ period: '2025', value: null, asOf: '2026-12-08' })]
    expect(latestValued(list, 'kcar', 'revenue')?.period).toBe('2024')
    expect(latestValued(list, 'encar', 'revenue')).toBeNull()
  })
})
