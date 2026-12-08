import '@testing-library/jest-dom/jest-globals'
import { describe, expect, it, jest } from '@jest/globals'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/vue'
import type { Company, Derived, Metric, Observation } from '@/types/api'

const src = { name: '금융감독원 공시', url: 'https://example.com/d' }
const companies: Company[] = [
  { id: 'kcar', name: '케이카', type: '직영' } as Company,
  { id: 'encar', name: '엔카', type: '플랫폼' } as Company,
]
const metrics: Metric[] = [
  { id: 'revenue', label: '매출액', unit: '억원', description: '', scope: 'company' } as Metric,
]
const observations: Observation[] = [
  { companyId: 'kcar', metricId: 'revenue', value: 1000, period: '2024', asOf: '2025-03-31', source: src, nature: 'official', note: '연결 기준' },
  { companyId: 'encar', metricId: 'revenue', value: null, period: '2024', asOf: '2025-03-31', source: src, nature: 'official' },
]

jest.mock('@/api/client', () => ({
  api: {
    companies: async () => companies,
    metrics: async () => metrics,
    observations: async () => observations,
    derived: async () => [] as Derived[],
  },
}))
jest.mock('@/components/performance/PerformanceCharts.vue', () => ({
  __esModule: true,
  default: { template: '<div data-testid="charts" />' },
}))

import CompareView from '@/views/CompareView.vue'

const stubs = { 'router-link': { template: '<a><slot /></a>' } }

describe('CompareView', () => {
  it('표 탭에서 미공개·출처·기준일을 DataCell 로 표시한다', async () => {
    render(CompareView, { global: { stubs } })
    await screen.findByRole('table')
    expect(await screen.findByText('미공개')).toBeInTheDocument()
    expect(screen.getAllByText(/기준일 2025-03-31/).length).toBeGreaterThan(0)
    expect(screen.getAllByRole('link', { name: '금융감독원 공시' }).length).toBeGreaterThan(0)
    expect(screen.getByText('연결 기준')).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: '매출액' })).toHaveAttribute('scope', 'col')
  })

  it('탭을 전환하면 차트가 보이고 표는 사라진다', async () => {
    render(CompareView, { global: { stubs } })
    await waitFor(() => expect(screen.getByRole('table')).toBeInTheDocument())
    expect(screen.getByRole('tab', { name: '표' })).toHaveAttribute('aria-selected', 'true')
    await fireEvent.click(screen.getByRole('tab', { name: '차트' }))
    expect(screen.getByTestId('charts')).toBeInTheDocument()
    expect(screen.queryByRole('table')).not.toBeInTheDocument()
    expect(within(screen.getByRole('tabpanel')).getByText('중고차 시장 분석')).toBeInTheDocument()
  })

  it('기준이 섞이지 않으면 경고를 표시하지 않는다', async () => {
    render(CompareView, { global: { stubs } })
    await waitFor(() => expect(screen.getByRole('table')).toBeInTheDocument())
    expect(screen.queryByText('기준 상이 경고')).not.toBeInTheDocument()
  })
})
