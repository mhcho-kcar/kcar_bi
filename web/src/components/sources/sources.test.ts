import '@testing-library/jest-dom/jest-globals'
import { describe, expect, it, jest } from '@jest/globals'
import { fireEvent, render, screen, waitFor } from '@testing-library/vue'
import type { SourceEntry } from '@/types/api'
import { EMPTY_FILTER, countSources, filterSources, safeHttpUrl } from './sourceStats'
import SourceTable from './SourceTable.vue'

const mockSources = jest.fn<() => Promise<SourceEntry[]>>()
jest.mock('@/api/client', () => ({ api: { sources: () => mockSources() } }))

import SourcesPanel from './SourcesPanel.vue'

const mk = (o: Partial<SourceEntry>): SourceEntry => ({
  id: 'a', name: 'A', tier: 1, kind: 'api', url: 'https://a.example', status: 'unverified',
  tosStatus: 'unknown', robotsCheckedAt: null, autoCollect: false, ...o,
})
const ROWS = [
  mk({ id: '1', name: 'OpenDART', status: 'verified', tosStatus: 'allowed', robotsCheckedAt: '2026-12-01', autoCollect: true }),
  mk({ id: '2', name: 'KOSIS', tier: 2, kind: 'file', status: 'verified', robotsCheckedAt: '2026-12-02' }),
  mk({ id: '3', name: 'Naver News', tier: 2, kind: 'news', tosStatus: 'forbidden', url: 'javascript:alert(1)' }),
]

describe('countSources', () => {
  it('개수를 센다', () => {
    expect(countSources(ROWS)).toEqual({ total: 3, verified: 2, robotsChecked: 2, autoCollect: 1 })
  })
  it('빈 목록은 모두 0', () => {
    expect(countSources([])).toEqual({ total: 0, verified: 0, robotsChecked: 0, autoCollect: 0 })
  })
})

describe('filterSources', () => {
  it('필터 없음', () => expect(filterSources(ROWS, EMPTY_FILTER)).toHaveLength(3))
  it('티어/상태/종류', () => {
    expect(filterSources(ROWS, { ...EMPTY_FILTER, tier: '2' }).map((r) => r.id)).toEqual(['2', '3'])
    expect(filterSources(ROWS, { ...EMPTY_FILTER, status: 'verified' })).toHaveLength(2)
    expect(filterSources(ROWS, { ...EMPTY_FILTER, kind: 'news' }).map((r) => r.id)).toEqual(['3'])
  })
  it('이름 검색은 대소문자 무시', () => {
    expect(filterSources(ROWS, { ...EMPTY_FILTER, query: ' open' }).map((r) => r.id)).toEqual(['1'])
  })
  it('결합 조건과 무결과', () => {
    expect(filterSources(ROWS, { ...EMPTY_FILTER, tier: '1', kind: 'news' })).toEqual([])
  })
})

describe('safeHttpUrl', () => {
  it('http/https 만 허용', () => {
    expect(safeHttpUrl('https://a.b')).toBe('https://a.b')
    expect(safeHttpUrl('http://a.b')).toBe('http://a.b')
    expect(safeHttpUrl('javascript:alert(1)')).toBeNull()
    expect(safeHttpUrl('ftp://a.b')).toBeNull()
    expect(safeHttpUrl(null)).toBeNull()
  })
})

describe('SourceTable', () => {
  it('autoCollect true/false 표시와 미확인·URL 규칙', () => {
    const { container } = render(SourceTable, { props: { rows: ROWS } })
    expect(container.querySelectorAll('[data-auto="true"]')).toHaveLength(1)
    expect(container.querySelectorAll('[data-auto="false"]')).toHaveLength(2)
    expect(screen.getByText('허용', { selector: '.auto' })).toBeInTheDocument()
    expect(screen.getAllByText('미확인', { selector: '.muted' })).toHaveLength(1)
    expect(screen.getAllByText('자동 수집 안 함')).toHaveLength(1) // 2번은 verified+unknown 이라 별도 표시 없음
    expect(container.querySelectorAll('td a')).toHaveLength(2)
    expect(screen.getByText(/javascript:alert/)).toBeInTheDocument()
    expect(container.querySelectorAll('a[href^="javascript"]')).toHaveLength(0)
  })
  it('긴 메모는 details 로 접는다', () => {
    const { container } = render(SourceTable, { props: { rows: [mk({ note: 'x'.repeat(100) })] } })
    expect(container.querySelector('details')).not.toBeNull()
  })
})

describe('SourcesPanel', () => {
  it('요약 카드와 0개 자동 수집 사실을 표시한다', async () => {
    mockSources.mockResolvedValueOnce([mk({ id: '9' })])
    render(SourcesPanel)
    expect(await screen.findByText('자동 수집 가능')).toBeInTheDocument()
    expect(screen.getByText(/자동 수집 가능한 소스가 0개/)).toBeInTheDocument()
  })
  it('빈 상태', async () => {
    mockSources.mockResolvedValueOnce([])
    render(SourcesPanel)
    expect(await screen.findByText('등록된 소스가 없습니다.')).toBeInTheDocument()
  })
  it('에러 후 재시도', async () => {
    mockSources.mockRejectedValueOnce(new Error('boom'))
    mockSources.mockResolvedValueOnce(ROWS)
    render(SourcesPanel)
    await fireEvent.click(await screen.findByRole('button', { name: '다시 시도' }))
    await waitFor(() => expect(screen.getByText('OpenDART')).toBeInTheDocument())
  })
})
