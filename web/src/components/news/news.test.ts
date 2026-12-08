import '@testing-library/jest-dom/jest-globals'
import { describe, expect, it } from '@jest/globals'
import { fireEvent, render, screen } from '@testing-library/vue'
import NewsItem from '@/components/NewsItem.vue'
import Pagination from '@/components/Pagination.vue'
import { EMPTY_FILTER, filterNews, pageCountOf, paginate, safeHttpUrl } from '@/components/news/newsUtils'
import type { TimelineItem } from '@/types/api'

function mk(id: string, companyId: string, date: string, category: TimelineItem['category'], title: string, summary = ''): TimelineItem {
  return { id, companyId, date, category, title, summary, source: { name: '매체', url: 'https://example.com/a' }, nature: 'official' }
}
const data = [
  mk('1', 'kcar', '2026-03-01', 'news', '케이카 인증', '요약 A'),
  mk('2', 'encar', '2026-03-10', 'disclosure', '엔카 공시', '실적 Hello'),
  mk('3', 'kcar', '2026-04-01', 'service_change', '앱 개편', '원문은 읽지 못함'),
]

describe('filterNews', () => {
  it('빈 필터는 전부 통과시킨다', () => {
    expect(filterNews(data, EMPTY_FILTER)).toHaveLength(3)
  })
  it('기업·분류를 조합한다', () => {
    expect(filterNews(data, { ...EMPTY_FILTER, company: 'kcar', category: 'news' }).map((i) => i.id)).toEqual(['1'])
  })
  it('기간은 시작일·종료일을 포함한다', () => {
    const r = filterNews(data, { ...EMPTY_FILTER, from: '2026-03-01', to: '2026-03-10' })
    expect(r.map((i) => i.id)).toEqual(['1', '2'])
    expect(filterNews(data, { ...EMPTY_FILTER, from: '2026-03-02', to: '2026-03-09' })).toHaveLength(0)
  })
  it('시작일>종료일이면 결과가 없다', () => {
    expect(filterNews(data, { ...EMPTY_FILTER, from: '2026-04-01', to: '2026-03-01' })).toHaveLength(0)
  })
  it('검색은 제목·요약에서 대소문자 무시, 공백 제거', () => {
    expect(filterNews(data, { ...EMPTY_FILTER, query: ' hello ' }).map((i) => i.id)).toEqual(['2'])
    expect(filterNews(data, { ...EMPTY_FILTER, query: '앱' }).map((i) => i.id)).toEqual(['3'])
  })
  it('모든 조건을 함께 적용한다', () => {
    expect(filterNews(data, { company: 'kcar', category: 'service_change', from: '2026-03-15', to: '', query: '개편' })).toHaveLength(1)
    expect(filterNews(data, { company: 'encar', category: 'news', from: '', to: '', query: '' })).toHaveLength(0)
  })
})

describe('paginate', () => {
  it('페이지 수와 구간', () => {
    expect(pageCountOf(0)).toBe(1)
    expect(pageCountOf(10)).toBe(1)
    expect(pageCountOf(11)).toBe(2)
    const nums = Array.from({ length: 23 }, (_, i) => i)
    expect(paginate(nums, 1)).toHaveLength(10)
    expect(paginate(nums, 3)).toEqual([20, 21, 22])
  })
})

describe('safeHttpUrl / NewsItem', () => {
  it('http/https 만 허용한다', () => {
    expect(safeHttpUrl('https://a.com')).toBe('https://a.com')
    expect(safeHttpUrl('http://a.com')).toBe('http://a.com')
    expect(safeHttpUrl('javascript:alert(1)')).toBeNull()
    expect(safeHttpUrl('')).toBeNull()
    expect(safeHttpUrl(null)).toBeNull()
  })
  it('위험한 URL 은 링크가 아닌 텍스트로, 요약 문구는 그대로 표시한다', () => {
    const item = { ...mk('9', 'kcar', '2026-01-01', 'news', '제목', '요약 (원문은 읽지 못함)'), source: { name: '매체', url: 'javascript:alert(1)' } }
    render(NewsItem, { props: { item, companyName: '케이카' } })
    expect(screen.queryByRole('link')).toBeNull()
    expect(screen.getByText('제목')).toBeInTheDocument()
    expect(screen.getByText('요약 (원문은 읽지 못함)')).toBeInTheDocument()
    expect(screen.getByText(/출처: 매체/)).toBeInTheDocument()
  })
  it('https URL 은 새 탭 링크', () => {
    render(NewsItem, { props: { item: data[0], companyName: '케이카' } })
    const a = screen.getByRole('link', { name: '케이카 인증' })
    expect(a).toHaveAttribute('href', 'https://example.com/a')
    expect(a).toHaveAttribute('rel', 'noopener noreferrer')
  })
})

describe('Pagination', () => {
  it('현재 페이지에 aria-current, 경계에서 이전/다음 비활성', () => {
    render(Pagination, { props: { page: 1, pageCount: 3 } })
    expect(screen.getByRole('button', { name: '1페이지' })).toHaveAttribute('aria-current', 'page')
    expect(screen.getByRole('button', { name: '이전' })).toBeDisabled()
    expect(screen.getByRole('button', { name: '다음' })).toBeEnabled()
  })
  it('클릭·화살표 키로 update:page 를 낸다', async () => {
    const { emitted } = render(Pagination, { props: { page: 2, pageCount: 3 } })
    await fireEvent.click(screen.getByRole('button', { name: '3페이지' }))
    await fireEvent.keyDown(screen.getByRole('navigation'), { key: 'ArrowLeft' })
    expect(emitted()['update:page']).toEqual([[3], [1]])
  })
  it('마지막 페이지에서는 다음이 비활성, 현재 페이지 재클릭은 이벤트 없음', async () => {
    const { emitted } = render(Pagination, { props: { page: 3, pageCount: 3 } })
    expect(screen.getByRole('button', { name: '다음' })).toBeDisabled()
    await fireEvent.click(screen.getByRole('button', { name: '3페이지' }))
    expect(emitted()['update:page']).toBeUndefined()
  })
  it('페이지가 많으면 생략 표시', () => {
    render(Pagination, { props: { page: 5, pageCount: 20 } })
    expect(screen.getAllByText('…').length).toBe(2)
  })
})
