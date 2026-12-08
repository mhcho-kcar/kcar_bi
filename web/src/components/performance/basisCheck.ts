// V-010: 회계 기준이 다른 값을 직접 비교하지 않도록 경고 대상을 찾는다. 문자열 검사만 하며 값은 계산하지 않는다.
export type BasisKind = '연결' | '별도' | '회계연도'

export const BASIS_KINDS: readonly BasisKind[] = ['연결', '별도', '회계연도']

export interface BasisInput {
  companyId: string
  companyName: string
  period: string
  value: number | null
  note?: string
}

export interface BasisIssue {
  /** 'mixed' = 메모의 기준 표기가 서로 다름, 'period' = 기간이 YYYY 형식이 아님 */
  reason: 'mixed' | 'period'
  companyId: string
  companyName: string
  detail: string
}

export function basisKindsOf(note: string | undefined): BasisKind[] {
  if (!note) return []
  return BASIS_KINDS.filter((k) => note.includes(k))
}

export function isYearPeriod(period: string): boolean {
  return /^\d{4}$/.test(period)
}

/** 한 지표·한 기간에서 비교 대상 값들의 기준 상이 여부를 판단한다. 값이 null 인 행은 비교 대상이 아니다. */
export function findBasisIssues(rows: BasisInput[]): BasisIssue[] {
  const target = rows.filter((r) => r.value !== null)
  const issues: BasisIssue[] = []

  for (const r of target) {
    if (!isYearPeriod(r.period)) {
      issues.push({ reason: 'period', companyId: r.companyId, companyName: r.companyName, detail: `기간 ${r.period}` })
    }
  }

  const kinds = new Set(target.flatMap((r) => basisKindsOf(r.note)))
  if (kinds.size > 1) {
    for (const r of target) {
      const k = basisKindsOf(r.note)
      if (k.length > 0) {
        issues.push({ reason: 'mixed', companyId: r.companyId, companyName: r.companyName, detail: k.join('/') })
      }
    }
  }
  return issues
}
