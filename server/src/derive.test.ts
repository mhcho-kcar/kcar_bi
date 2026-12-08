import { describe, expect, it } from '@jest/globals'
import { computeAutoCollect, computeDerived } from './derive.js'
import type { DataNature, Observation } from './types.js'

const src = { name: '테스트 출처', url: null }

function obs(companyId: string, metricId: string, period: string, value: number | null, nature: DataNature = 'sample'): Observation {
  return { companyId, metricId, period, value, asOf: '2026-01-01', source: src, nature }
}

function pick(rows: ReturnType<typeof computeDerived>, companyId: string, kind: string, period: string) {
  const r = rows.find((d) => d.companyId === companyId && d.kind === kind && d.period === period)
  if (!r) throw new Error(`missing ${companyId} ${kind} ${period}`)
  return r
}

describe('computeDerived - 증감률', () => {
  it('정상 YoY: 24388 vs 23015 는 약 5.97%', () => {
    const rows = computeDerived([obs('kcar', 'revenue', '2024', 23015), obs('kcar', 'revenue', '2025', 24388)])
    const r = pick(rows, 'kcar', 'yoy_revenue', '2025')
    expect(r.value).toBeCloseTo(5.97, 2)
    expect(r.reason).toBeUndefined()
    expect(r.inputs).toHaveLength(2)
  })

  it('전년 값이 null 이면 값을 만들지 않고 사유를 적는다', () => {
    const rows = computeDerived([obs('kcar', 'revenue', '2024', null), obs('kcar', 'revenue', '2025', 24388)])
    const r = pick(rows, 'kcar', 'yoy_revenue', '2025')
    expect(r.value).toBeNull()
    expect(r.reason).toContain('전년')
  })

  it('전년 관측이 아예 없으면 계산 불가', () => {
    const r = pick(computeDerived([obs('kcar', 'revenue', '2025', 100)]), 'kcar', 'yoy_revenue', '2025')
    expect(r.value).toBeNull()
    expect(r.reason).toBeTruthy()
  })

  it('당해 값이 null 이면 계산 불가', () => {
    const rows = computeDerived([obs('kcar', 'revenue', '2024', 100), obs('kcar', 'revenue', '2025', null)])
    const r = pick(rows, 'kcar', 'yoy_revenue', '2025')
    expect(r.value).toBeNull()
    expect(r.reason).toContain('2025')
  })

  it('전년 값이 0 이하이면 계산 불가', () => {
    const rows = computeDerived([obs('kcar', 'revenue', '2024', 0), obs('kcar', 'revenue', '2025', 100)])
    expect(pick(rows, 'kcar', 'yoy_revenue', '2025').value).toBeNull()
  })

  it('연도(YYYY)가 아닌 기간은 YoY 를 계산하지 않는다', () => {
    const rows = computeDerived([obs('kcar', 'revenue', '2024Q1', 100), obs('kcar', 'revenue', '2024Q2', 120)])
    const r = pick(rows, 'kcar', 'yoy_revenue', '2024Q2')
    expect(r.value).toBeNull()
    expect(r.reason).toContain('YYYY')
    expect(r.inputs).toEqual([])
  })

  it('영업이익 YoY 도 같은 규칙을 따른다(적자 → 흑자 전환 값 포함)', () => {
    const rows = computeDerived([obs('kcar', 'operating_income', '2024', 200), obs('kcar', 'operating_income', '2025', 100)])
    expect(pick(rows, 'kcar', 'yoy_operating_income', '2025').value).toBeCloseTo(-50, 5)
  })
})

describe('computeDerived - 영업이익률', () => {
  it('영업이익 / 매출 x 100', () => {
    const rows = computeDerived([obs('kcar', 'revenue', '2025', 1000), obs('kcar', 'operating_income', '2025', 50)])
    expect(pick(rows, 'kcar', 'operating_margin', '2025').value).toBeCloseTo(5, 5)
  })

  it('매출이 0 이하이면 계산 불가', () => {
    for (const rev of [0, -10]) {
      const rows = computeDerived([obs('kcar', 'revenue', '2025', rev), obs('kcar', 'operating_income', '2025', 50)])
      const r = pick(rows, 'kcar', 'operating_margin', '2025')
      expect(r.value).toBeNull()
      expect(r.reason).toContain('0 이하')
    }
  })

  it('영업이익 또는 매출이 null 이면 계산 불가(0 으로 취급하지 않음)', () => {
    const a = computeDerived([obs('kcar', 'revenue', '2025', 1000), obs('kcar', 'operating_income', '2025', null)])
    expect(pick(a, 'kcar', 'operating_margin', '2025').value).toBeNull()
    const b = computeDerived([obs('kcar', 'revenue', '2025', null), obs('kcar', 'operating_income', '2025', 5)])
    expect(pick(b, 'kcar', 'operating_margin', '2025').value).toBeNull()
  })

  it('영업이익 관측이 없으면 계산 불가', () => {
    const r = pick(computeDerived([obs('kcar', 'revenue', '2025', 1000)]), 'kcar', 'operating_margin', '2025')
    expect(r.value).toBeNull()
    expect(r.reason).toContain('영업이익')
  })

  it('적자(음수 영업이익)는 음수 이익률로 계산된다', () => {
    const rows = computeDerived([obs('kcar', 'revenue', '2025', 1000), obs('kcar', 'operating_income', '2025', -100)])
    expect(pick(rows, 'kcar', 'operating_margin', '2025').value).toBeCloseTo(-10, 5)
  })
})

describe('computeDerived - 대상 범위', () => {
  it('market 은 제외한다', () => {
    const rows = computeDerived([obs('market', 'revenue', '2024', 1), obs('market', 'revenue', '2025', 2)])
    expect(rows).toEqual([])
  })

  it('매출·영업이익 외 지표만 있으면 아무것도 만들지 않는다', () => {
    expect(computeDerived([obs('kcar', 'units_sold', '2025', 10)])).toEqual([])
  })

  it('기업별로 분리해서 계산한다', () => {
    const rows = computeDerived([
      obs('kcar', 'revenue', '2024', 100),
      obs('kcar', 'revenue', '2025', 110),
      obs('encar', 'revenue', '2024', 200),
      obs('encar', 'revenue', '2025', 180),
    ])
    expect(pick(rows, 'kcar', 'yoy_revenue', '2025').value).toBeCloseTo(10, 5)
    expect(pick(rows, 'encar', 'yoy_revenue', '2025').value).toBeCloseTo(-10, 5)
  })
})

describe('computeAutoCollect', () => {
  const ok = { status: 'verified', tosStatus: 'allowed', robotsCheckedAt: '2026-01-01' }

  it('verified + allowed + robots 확인일이 모두 있을 때만 true', () => {
    expect(computeAutoCollect(ok)).toBe(true)
  })

  it('하나라도 빠지면 false', () => {
    expect(computeAutoCollect({ ...ok, status: 'unverified' })).toBe(false)
    expect(computeAutoCollect({ ...ok, status: 'paused' })).toBe(false)
    for (const tos of ['restricted', 'unknown', 'forbidden']) {
      expect(computeAutoCollect({ ...ok, tosStatus: tos })).toBe(false)
    }
    expect(computeAutoCollect({ ...ok, robotsCheckedAt: null })).toBe(false)
    expect(computeAutoCollect({ ...ok, robotsCheckedAt: '' })).toBe(false)
  })
})
