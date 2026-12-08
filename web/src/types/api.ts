// server/src/types.ts 와 같은 모양. 서버 응답 타입을 바꾸면 여기도 같이 고친다.
export type DataNature = 'official' | 'third_party' | 'estimate' | 'sample'

export interface Company {
  id: string
  name: string
  type: string
  description: string
}

export interface Metric {
  id: string
  label: string
  unit: string
  description: string
  /** company = 기업별 지표, market = 시장 전체 지표(companyId 'market') */
  scope: 'company' | 'market'
}

export interface Source {
  name: string
  url: string | null
}

export interface Observation {
  companyId: string
  metricId: string
  value: number | null
  period: string
  asOf: string
  source: Source
  nature: DataNature
  note?: string
}

export type TimelineCategory = 'news' | 'service_change' | 'disclosure'

export interface TimelineItem {
  id: string
  companyId: string
  date: string
  category: TimelineCategory
  title: string
  summary: string
  source: Source
  nature: DataNature
}

// 서버가 코드로 계산한 파생 지표. 화면은 계산하지 않고 그대로 표시한다.
export type DerivedKind = 'yoy_revenue' | 'yoy_operating_income' | 'operating_margin'

export interface DerivedInput {
  metricId: string
  period: string
  value: number | null
  asOf: string
  source: Source
}

export interface Derived {
  companyId: string
  kind: DerivedKind
  period: string
  value: number | null
  reason?: string
  inputs: DerivedInput[]
}
