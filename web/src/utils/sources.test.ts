import { describe, expect, it } from '@jest/globals'
import { toSourceLines } from '@/utils/sources'

const a = { name: '출처 A', url: 'https://example.com/a' }
const b = { name: '출처 B', url: null }

describe('toSourceLines', () => {
  it('같은 출처·기준일·성격은 한 줄로 합친다', () => {
    const lines = toSourceLines([
      { source: a, asOf: '2026-01-01', nature: 'official' },
      { source: { ...a }, asOf: '2026-01-01', nature: 'official' },
    ])
    expect(lines).toHaveLength(1)
    expect(lines[0]).toEqual({ source: a, asOf: '2026-01-01', nature: 'official' })
  })

  it('기준일이나 성격이 다르면 별도 줄이다', () => {
    const lines = toSourceLines([
      { source: a, asOf: '2026-01-01', nature: 'official' },
      { source: a, asOf: '2026-02-01', nature: 'official' },
      { source: a, asOf: '2026-01-01', nature: 'sample' },
      { source: b, asOf: '2026-01-01', nature: 'official' },
    ])
    expect(lines).toHaveLength(4)
  })

  it('빈 목록은 빈 배열', () => {
    expect(toSourceLines([])).toEqual([])
  })
})
