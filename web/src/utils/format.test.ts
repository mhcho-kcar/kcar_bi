import { describe, expect, it } from '@jest/globals'
import { formatPercent, formatValue, NATURE_LABEL } from '@/utils/format'

describe('formatValue', () => {
  it('null 은 "미공개"로 표시한다(0 이나 빈칸이 아님)', () => {
    const text = formatValue(null, '억원')
    expect(text).toBe('미공개')
    expect(text).not.toBe('0')
    expect(text).not.toBe('')
    expect(text).not.toContain('0')
  })

  it('0 은 값으로 그대로 표시한다(미공개와 구분)', () => {
    expect(formatValue(0, '억원')).toBe('0 억원')
  })

  it('숫자는 천 단위 구분과 단위를 붙인다', () => {
    expect(formatValue(24388, '억원')).toBe('24,388 억원')
  })
})

describe('formatPercent', () => {
  it('null 은 "계산 불가"', () => {
    expect(formatPercent(null)).toBe('계산 불가')
  })

  it('소수 첫째 자리까지 표시한다', () => {
    expect(formatPercent(5.9713)).toBe('6.0%')
    expect(formatPercent(-10)).toBe('-10.0%')
    expect(formatPercent(0)).toBe('0.0%')
  })
})

describe('NATURE_LABEL', () => {
  it('sample 은 "샘플"로 구분된다', () => {
    expect(NATURE_LABEL.sample).toBe('샘플')
  })
})
