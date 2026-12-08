import '@testing-library/jest-dom/jest-globals'
import { describe, expect, it, jest } from '@jest/globals'
import { render, screen, waitFor } from '@testing-library/vue'
import { createRouter, createMemoryHistory } from 'vue-router'
import type { Company, Derived, Observation, SourceEntry, TimelineItem } from '@/types/api'

const src = { name: '테스트 출처', url: 'https://example.com/a' }
const observations: Observation[] = [
  { companyId: 'kcar', metricId: 'revenue', value: 24388, period: '2025', asOf: '2025-12-31', source: src, nature: 'third_party', note: '대조 전 [확인 필요]' },
  { companyId: 'kcar', metricId: 'operating_income', value: 760, period: '2025', asOf: '2025-12-31', source: src, nature: 'third_party' },
  { companyId: 'encar', metricId: 'revenue', value: null, period: '2025', asOf: '2026-12-08', source: { name: '미수집', url: null }, nature: 'official' },
  { companyId: 'market', metricId: 'used_car_trades_press', value: 2530000, period: '2024', asOf: '2024-12-31', source: src, nature: 'third_party' },
]
const derived: Derived[] = [
  { companyId: 'kcar', kind: 'yoy_revenue', period: '2025', value: 6, inputs: [] },
  { companyId: 'kcar', kind: 'yoy_operating_income', period: '2025', value: null, reason: '전년 값 없음', inputs: [] },
  { companyId: 'kcar', kind: 'operating_margin', period: '2025', value: 3.1, inputs: [{ metricId: 'revenue', period: '2025', value: 24388, asOf: '2025-12-31', source: src }] },
]
const companies: Company[] = [
  { id: 'kcar', name: '케이카', type: '', description: '' },
  { id: 'encar', name: '엔카', type: '', description: '' },
]
const timeline: TimelineItem[] = [
  { id: 'n1', companyId: 'kcar', date: '2026-05-27', category: 'news', title: '뉴스 제목', summary: '요약', source: src, nature: 'third_party' },
]
const sources = [{ id: 's', status: 'verified', autoCollect: false }, { id: 't', status: 'unverified', autoCollect: false }] as SourceEntry[]

jest.mock('@/api/client', () => ({
  api: {
    observations: () => Promise.resolve(observations),
    derived: () => Promise.resolve(derived),
    timeline: () => Promise.resolve(timeline),
    sources: () => Promise.resolve(sources),
    companies: () => Promise.resolve(companies),
  },
}))

import HomeView from '@/views/HomeView.vue'

describe('HomeView', () => {
  

  it('값·출처·기준일, 미공개, 계산 불가 사유, 변화 감지 준비 중을 표시한다', async () => {
    const router = createRouter({ history: createMemoryHistory(), routes: ['/', '/performance', '/market', '/trends', '/sources'].map((path) => ({ path, component: HomeView })) })
    await router.push('/')
    render(HomeView, { global: { plugins: [router] } })
    await waitFor(() => expect(screen.getByText('케이카 매출액')).toBeInTheDocument())
    expect(screen.getAllByText('24,388').length).toBeGreaterThan(0)
    expect(screen.getAllByText('2025-12-31').length).toBeGreaterThan(0)
    expect(screen.getAllByRole('link', { name: '테스트 출처' }).length).toBeGreaterThan(0)
    expect(screen.getByText(/계산 불가 · 전년 값 없음/)).toBeInTheDocument()
    expect(screen.getAllByText('미공개').length).toBeGreaterThan(0)
    expect(screen.getByText('변화 감지는 준비 중입니다.')).toBeInTheDocument()
    expect(screen.getByText('뉴스 제목')).toBeInTheDocument()
    expect(screen.getByText('1 / 2')).toBeInTheDocument()
  })
})
