/** 데이터 성격. sample = 화면 확인용 임시 값(실제 수치 아님) */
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
}

export interface Source {
  name: string
  url: string | null
}

export interface Observation {
  companyId: string
  metricId: string
  /** 공개되지 않았거나 수집하지 못한 값은 null (값을 지어내지 않는다) */
  value: number | null
  /** 집계 기간. 예: 2024 */
  period: string
  /** 기준일 (YYYY-MM-DD) */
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
