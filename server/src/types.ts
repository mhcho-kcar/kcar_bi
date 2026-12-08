/** 데이터 성격. sample = 화면 확인용 임시 값(실제 수치 아님) */
export type DataNature = 'official' | 'third_party' | 'observed' | 'estimate' | 'sample'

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

/** 서버가 코드로 계산한 파생 지표. LLM·화면이 계산하지 않는다. */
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
  /** 퍼센트(%) 값. 계산할 수 없으면 null */
  value: number | null
  /** value 가 null 일 때 이유 */
  reason?: string
  /** 계산에 쓴 근거 값(출처·기준일 포함) */
  inputs: DerivedInput[]
}

export type SourceStatus = 'unverified' | 'verified' | 'paused'
export type TosStatus = 'allowed' | 'restricted' | 'unknown' | 'forbidden'

/** 소스 레지스트리 항목(API 응답). autoCollect 는 서버가 규칙으로 계산한다. */
export interface SourceEntry {
  id: string
  name: string
  tier: 1 | 2 | 3 | 4
  kind: 'api' | 'file' | 'web' | 'news' | 'manual'
  url: string | null
  status: SourceStatus
  tosStatus: TosStatus
  robotsCheckedAt: string | null
  /** verified + tosStatus allowed + robotsCheckedAt 있음 일 때만 true (서버 계산) */
  autoCollect: boolean
  note?: string
  auditDoc?: string | null
}

export type RunType = 'daily' | 'weekly' | 'monthly' | 'adhoc'
export type RunStatus = 'created' | 'collecting' | 'processing' | 'completed' | 'completed_with_warnings' | 'failed'

export interface RunError {
  /** 접두: NET_ RATE_ ACCESS_ PARSE_ VALID_ LLM_ BUDGET_ INFRA_ */
  code: string
  message: string
}

export interface RunEntry {
  id: string
  type: RunType
  status: RunStatus
  startedAt: string
  finishedAt: string | null
  summary: string
  errors: RunError[]
}

export type ReportType = 'daily' | 'weekly' | 'monthly'

/** GET /api/reports 항목. id 는 reports/ 기준 상대경로에서 .md 를 뺀 값(예: daily/2026-12-08) */
export interface ReportMeta {
  id: string
  type: ReportType
  /** YYYY-MM-DD (파일명에서) */
  date: string
  /** 마크다운 첫 번째 # 제목 */
  title: string
}

/** GET /api/reports/:type/:date 응답 */
export interface ReportDetail {
  meta: ReportMeta
  markdown: string
}
