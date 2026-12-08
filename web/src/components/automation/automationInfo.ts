// 자동화 관리 화면의 정적 안내 상수. 출처: AUTO_BI_MASTER_PLAN.md §2.4(run 상태 전이), §2.5(실패 처리 정책), §2.8(스케줄링).

export interface ErrorPrefixInfo {
  prefix: string
  label: string
  example: string
  policy: string
}

/** §2.5 표 그대로. 접두 8종. */
export const ERROR_PREFIXES: readonly ErrorPrefixInfo[] = [
  { prefix: 'NET_', label: '네트워크', example: '타임아웃·5xx', policy: '재시도(60s→300s→900s 백오프), 초과 시 해당 task 스킵+경고' },
  { prefix: 'RATE_', label: '호출 제한', example: '429', policy: '다음 주기로 연기(재시도 금지)' },
  { prefix: 'ACCESS_', label: '접근 제한', example: '로그인·CAPTCHA·403', policy: '소스 paused 전환, 우회 금지, 사람에게 보고' },
  { prefix: 'PARSE_', label: '파싱', example: '구조 변경', policy: '값 추측 금지, 기록 후 스킵, 수정 후 reprocess' },
  { prefix: 'VALID_', label: '검증', example: '검증 위반', policy: '검증 규칙(§2.6) 위반 상태에 따름' },
  { prefix: 'LLM_', label: 'LLM', example: '스키마 실패', policy: '1회 재시도 후 코드 산출물만 발행' },
  { prefix: 'BUDGET_', label: '예산', example: '예산 초과', policy: '1회 재시도 후 코드 산출물만 발행' },
  { prefix: 'INFRA_', label: '인프라', example: '저장소·디스크', policy: 'run 중단' },
] as const

export const UNKNOWN_ERROR_LABEL = '분류 외 오류'

/** 오류 코드의 접두에 해당하는 항목. 알 수 없으면 null. */
export function errorPrefixInfo(code: string): ErrorPrefixInfo | null {
  return ERROR_PREFIXES.find((p) => code.startsWith(p.prefix)) ?? null
}

/** 오류 코드 → 의미 라벨. 알 수 없는 접두는 UNKNOWN_ERROR_LABEL. */
export function errorCodeLabel(code: string): string {
  return errorPrefixInfo(code)?.label ?? UNKNOWN_ERROR_LABEL
}

export interface RunStateInfo {
  state: string
  label: string
  note?: string
}

/** §2.4 정상 흐름. */
export const RUN_FLOW: readonly RunStateInfo[] = [
  { state: 'created', label: '생성' },
  { state: 'planning', label: '계획' },
  { state: 'collecting', label: '수집' },
  { state: 'processing', label: '처리' },
  { state: 'analyzing', label: '분석' },
  { state: 'reviewing', label: '검토' },
  { state: 'needs_human', label: '사람 확인', note: '선택: 충돌·고위험일 때만, 승인 후 publishing' },
  { state: 'publishing', label: '발행' },
] as const

/** §2.4 종료 상태. */
export const RUN_END_STATES: readonly RunStateInfo[] = [
  { state: 'completed', label: '완료' },
  { state: 'completed_with_warnings', label: '경고와 함께 완료' },
  { state: 'failed', label: '실패', note: 'collecting·processing 단계의 치명 오류' },
] as const

export interface ScheduleInfo {
  period: string
  tasks: string
  report: string
  status: string
}

/** §2.8. 현 단계는 모두 수동 실행. */
export const SCHEDULE_STATUS = '예정(수동)'
export const PLANNED_SCHEDULES: readonly ScheduleInfo[] = [
  { period: '일간', tasks: '뉴스·정책 동향, 서비스 변경 확인', report: '일간 인사이트', status: SCHEDULE_STATUS },
  { period: '주간', tasks: '서비스·기능 비교, 매물/가격 변화, VOC 변화', report: '주간 동향', status: SCHEDULE_STATUS },
  { period: '월간', tasks: '시장 통계, 실적 비교, 트래픽', report: '월간 BI 종합', status: SCHEDULE_STATUS },
  { period: '분기·연', tasks: '공시·IR 분석, 점유율, 전략 변화', report: '분기/연 전략 제안', status: SCHEDULE_STATUS },
] as const

export const RUN_TYPE_LABEL: Record<string, string> = {
  daily: '일간',
  weekly: '주간',
  monthly: '월간',
  adhoc: '수시',
}
