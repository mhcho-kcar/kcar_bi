import type { DataNature } from '@/types/api'

export const NATURE_LABEL: Record<DataNature, string> = {
  official: '공식',
  third_party: '외부 조사',
  estimate: '추정',
  sample: '샘플',
}

/** 값을 있는 그대로 표시한다. null 은 '미공개'로 표시(0 이나 빈칸으로 대체하지 않는다). */
export function formatValue(value: number | null, unit: string): string {
  if (value === null) return '미공개'
  return `${value.toLocaleString('ko-KR')} ${unit}`
}
