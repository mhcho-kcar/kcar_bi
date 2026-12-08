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
