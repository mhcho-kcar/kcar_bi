import type { Derived, DerivedInput, DerivedKind, Observation } from './types.js'

// 파생 지표(증감률·영업이익률) 계산은 이 파일에서만 한다.
// 근거 값 중 하나라도 없으면(null) 값을 만들지 않고 이유를 적는다.

const YEAR = /^\d{4}$/

function toInput(o: Observation): DerivedInput {
  return { metricId: o.metricId, period: o.period, value: o.value, asOf: o.asOf, source: o.source }
}

function find(obs: Observation[], companyId: string, metricId: string, period: string) {
  return obs.find((o) => o.companyId === companyId && o.metricId === metricId && o.period === period)
}

function yoy(obs: Observation[], companyId: string, metricId: string, period: string, kind: DerivedKind): Derived {
  const base = { companyId, kind, period }
  if (!YEAR.test(period)) {
    return { ...base, value: null, reason: '연도(YYYY) 단위 기간이 아니어서 증감률을 계산하지 않음', inputs: [] }
  }
  const prevPeriod = String(Number(period) - 1)
  const cur = find(obs, companyId, metricId, period)
  const prev = find(obs, companyId, metricId, prevPeriod)
  const inputs = [prev, cur].filter((o): o is Observation => !!o).map(toInput)
  if (!cur || cur.value === null) return { ...base, value: null, reason: `${period}년 값 미공개`, inputs }
  if (!prev || prev.value === null) return { ...base, value: null, reason: `전년(${prevPeriod}) 값 미공개`, inputs }
  if (prev.value <= 0) return { ...base, value: null, reason: '전년 값이 0 이하여서 증감률 계산 불가', inputs }
  return { ...base, value: ((cur.value - prev.value) / prev.value) * 100, inputs }
}

function margin(obs: Observation[], companyId: string, period: string): Derived {
  const base = { companyId, kind: 'operating_margin' as const, period }
  const rev = find(obs, companyId, 'revenue', period)
  const oi = find(obs, companyId, 'operating_income', period)
  const inputs = [rev, oi].filter((o): o is Observation => !!o).map(toInput)
  if (!rev || rev.value === null) return { ...base, value: null, reason: '매출액 미공개', inputs }
  if (!oi || oi.value === null) return { ...base, value: null, reason: '영업이익 미공개', inputs }
  if (rev.value <= 0) return { ...base, value: null, reason: '매출액이 0 이하여서 계산 불가', inputs }
  return { ...base, value: (oi.value / rev.value) * 100, inputs }
}

/** 기업 × 기간별 파생 지표 전체를 계산한다. */
export function computeDerived(obs: Observation[]): Derived[] {
  const out: Derived[] = []
  const keys = new Set(
    obs
      .filter((o) => o.companyId !== 'market' && ['revenue', 'operating_income'].includes(o.metricId))
      .map((o) => `${o.companyId}|${o.period}`),
  )
  for (const key of [...keys].sort()) {
    const [companyId, period] = key.split('|')
    out.push(yoy(obs, companyId, 'revenue', period, 'yoy_revenue'))
    out.push(yoy(obs, companyId, 'operating_income', period, 'yoy_operating_income'))
    out.push(margin(obs, companyId, period))
  }
  return out
}

/** 자동 수집 가능 여부: verified + tos allowed + robots 확인일 있음. JSON 값은 믿지 않는다. */
export function computeAutoCollect(s: { status: string; tosStatus: string; robotsCheckedAt: string | null }): boolean {
  return s.status === 'verified' && s.tosStatus === 'allowed' && !!s.robotsCheckedAt
}
