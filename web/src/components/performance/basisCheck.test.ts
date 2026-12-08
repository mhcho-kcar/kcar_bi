import { describe, expect, it } from '@jest/globals'
import { basisKindsOf, findBasisIssues, isYearPeriod } from '@/components/performance/basisCheck'

const row = (companyId: string, note?: string, period = '2024', value: number | null = 1) => ({
  companyId,
  companyName: companyId,
  period,
  value,
  note,
})

describe('V-010 기준 상이 판단', () => {
  it('메모에서 연결/별도/회계연도 표기를 찾는다', () => {
    expect(basisKindsOf('연결 기준')).toEqual(['연결'])
    expect(basisKindsOf('별도 재무제표, 회계연도 12월')).toEqual(['별도', '회계연도'])
    expect(basisKindsOf(undefined)).toEqual([])
  })

  it('YYYY 기간만 연도로 본다', () => {
    expect(isYearPeriod('2024')).toBe(true)
    expect(isYearPeriod('2024-Q3')).toBe(false)
  })

  it('연결과 별도가 섞이면 해당 기업을 반환한다', () => {
    const issues = findBasisIssues([row('a', '연결 기준'), row('b', '별도 기준'), row('c')])
    expect(issues.map((i) => [i.companyId, i.reason])).toEqual([
      ['a', 'mixed'],
      ['b', 'mixed'],
    ])
  })

  it('기준이 모두 같으면 경고하지 않는다', () => {
    expect(findBasisIssues([row('a', '연결 기준'), row('b', '연결 기준')])).toEqual([])
    expect(findBasisIssues([])).toEqual([])
  })

  it('YYYY 가 아닌 기간은 경고한다', () => {
    const issues = findBasisIssues([row('a', undefined, '2024-Q3'), row('b')])
    expect(issues).toHaveLength(1)
    expect(issues[0]).toMatchObject({ companyId: 'a', reason: 'period' })
  })

  it('값이 null 인 행은 비교 대상이 아니다', () => {
    expect(findBasisIssues([row('a', '연결', '2024', 1), row('b', '별도', '2024', null)])).toEqual([])
  })
})
