import '@testing-library/jest-dom/jest-globals'
import { describe, expect, it } from '@jest/globals'
import { fireEvent, render, screen } from '@testing-library/vue'
import Banner from '@/components/Banner.vue'
import Button from '@/components/Button.vue'
import DataCell from '@/components/DataCell.vue'
import EmptyState from '@/components/EmptyState.vue'
import ErrorState from '@/components/ErrorState.vue'
import FilterBar from '@/components/FilterBar.vue'
import LoadingState from '@/components/LoadingState.vue'
import NatureBadge from '@/components/NatureBadge.vue'
import PageHeader from '@/components/PageHeader.vue'
import StatCard from '@/components/StatCard.vue'
import StatusBadge from '@/components/StatusBadge.vue'

const source = { name: '금융감독원 공시', url: 'https://example.com/d' }
const base = { source, asOf: '2025-12-31', nature: 'official' as const }

describe('DataCell', () => {
  it('값·단위·기준일·출처 링크·성격 배지를 함께 표시한다', () => {
    render(DataCell, { props: { ...base, value: 1234, unit: '억원' } })
    expect(screen.getByText(/1,234/)).toBeInTheDocument()
    expect(screen.getByText('억원', { exact: false })).toBeInTheDocument()
    expect(screen.getByText('2025-12-31')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: '금융감독원 공시' })).toHaveAttribute('href', 'https://example.com/d')
    expect(screen.getByText('공식')).toBeInTheDocument()
  })

  it('null 은 0 이 아니라 "미공개"로 표시하고 출처·기준일은 유지한다', () => {
    render(DataCell, { props: { ...base, value: null, unit: '억원' } })
    expect(screen.getByText('미공개')).toBeInTheDocument()
    expect(screen.queryByText(/^0/)).not.toBeInTheDocument()
    expect(screen.getByText('2025-12-31')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: '금융감독원 공시' })).toBeInTheDocument()
  })

  it('값 0 은 0 으로 표시한다(미공개와 구분)', () => {
    render(DataCell, { props: { ...base, value: 0, unit: '건' } })
    expect(screen.getByText(/^0/)).toBeInTheDocument()
    expect(screen.queryByText('미공개')).not.toBeInTheDocument()
  })

  it('note 를 표시한다', () => {
    render(DataCell, { props: { ...base, value: 1, note: '연결 기준' } })
    expect(screen.getByText('연결 기준')).toBeInTheDocument()
  })

  it('http 가 아닌 URL 은 링크로 만들지 않는다', () => {
    render(DataCell, { props: { ...base, source: { name: '출처', url: 'javascript:alert(1)' }, value: 1 } })
    expect(screen.queryByRole('link')).not.toBeInTheDocument()
  })

  it('샘플·관측 성격 배지를 표시한다', () => {
    const { unmount } = render(DataCell, { props: { ...base, value: 1, nature: 'sample' } })
    expect(screen.getByText('샘플')).toBeInTheDocument()
    unmount()
    render(DataCell, { props: { ...base, value: 1, nature: 'observed' } })
    expect(screen.getByText('관측')).toBeInTheDocument()
  })

  it('needs-check 는 [확인 필요] 태그를, not-computable 은 "계산 불가"를 표시한다', () => {
    const { unmount } = render(DataCell, { props: { ...base, value: 5, state: 'needs-check' } })
    expect(screen.getByText('[확인 필요]')).toBeInTheDocument()
    unmount()
    render(DataCell, { props: { ...base, value: null, state: 'not-computable' } })
    expect(screen.getByText('계산 불가')).toBeInTheDocument()
  })

  it('compact 는 null 을 미공개로, inline 은 출처·기준일을 문장에 함께 표시한다', () => {
    const { unmount } = render(DataCell, { props: { ...base, value: null, variant: 'compact' } })
    expect(screen.getByText('미공개')).toBeInTheDocument()
    unmount()
    render(DataCell, { props: { ...base, value: 3, variant: 'inline' } })
    expect(screen.getByText(/금융감독원 공시, 기준일 2025-12-31/)).toBeInTheDocument()
  })
})

describe('NatureBadge observed', () => {
  it('observed 는 "관측"', () => {
    render(NatureBadge, { props: { nature: 'observed' } })
    expect(screen.getByText('관측')).toBeInTheDocument()
  })
})

describe('StatusBadge', () => {
  const cases: [string, string][] = [
    ['verified', '확인됨'],
    ['allowed', '허용'],
    ['completed', '완료'],
    ['unverified', '미확인'],
    ['unknown', '알 수 없음'],
    ['pending', '대기'],
    ['restricted', '제한'],
    ['paused', '일시중지'],
    ['completed_with_warnings', '경고와 함께 완료'],
    ['needs_check', '확인 필요'],
    ['forbidden', '금지'],
    ['failed', '실패'],
    ['rejected', '거부됨'],
    ['conflict', '충돌'],
  ]
  it.each(cases)('%s 는 "%s" 로 표시한다', (status, label) => {
    render(StatusBadge, { props: { status: status as never } })
    expect(screen.getByText(label)).toBeInTheDocument()
  })

  it('label 로 문구를 바꿀 수 있다', () => {
    render(StatusBadge, { props: { status: 'unverified', label: '준비 중' } })
    expect(screen.getByText('준비 중')).toBeInTheDocument()
  })
})

describe('Banner', () => {
  it('danger 는 role=alert, 그 외는 role=note', () => {
    const { unmount } = render(Banner, { props: { tone: 'danger' }, slots: { default: '오류' } })
    expect(screen.getByRole('alert')).toHaveTextContent('오류')
    unmount()
    render(Banner, { props: { tone: 'warn', title: '주의' }, slots: { default: '본문' } })
    expect(screen.getByRole('note')).toHaveTextContent('주의')
    expect(screen.getByRole('note')).toHaveTextContent('본문')
  })

  it('dismissible 은 닫기 버튼으로 숨긴다', async () => {
    render(Banner, { props: { dismissible: true }, slots: { default: '안내' } })
    await fireEvent.click(screen.getByRole('button', { name: '닫기' }))
    expect(screen.queryByText('안내')).not.toBeInTheDocument()
  })
})

describe('EmptyState / ErrorState / LoadingState', () => {
  it('EmptyState 기본 문구와 설명', () => {
    render(EmptyState, { props: { description: '수집 전입니다.' } })
    expect(screen.getByRole('status')).toHaveTextContent('표시할 데이터가 없습니다.')
    expect(screen.getByText('수집 전입니다.')).toBeInTheDocument()
  })

  it('ErrorState 는 role=alert 이고 원인과 다시 시도를 보여 준다', async () => {
    const { emitted } = render(ErrorState, { props: { detail: 'HTTP 500', retryable: true } })
    expect(screen.getByRole('alert')).toHaveTextContent('HTTP 500')
    await fireEvent.click(screen.getByRole('button', { name: '다시 시도' }))
    expect(emitted()).toHaveProperty('retry')
  })

  it('ErrorState 는 retryable 이 아니면 버튼이 없다', () => {
    render(ErrorState)
    expect(screen.queryByRole('button')).not.toBeInTheDocument()
  })

  it('LoadingState 는 aria-busy 와 "불러오는 중…" 텍스트를 가진다', () => {
    render(LoadingState)
    expect(screen.getByRole('status')).toHaveAttribute('aria-busy', 'true')
    expect(screen.getByText('불러오는 중…')).toBeInTheDocument()
  })
})

describe('PageHeader / FilterBar / Button / StatCard', () => {
  it('PageHeader 는 h1, 설명, 기준일, 액션 슬롯을 표시한다', () => {
    render(PageHeader, { props: { title: '제목', description: '설명', asOf: '2026-01-01' }, slots: { actions: '<button>내보내기</button>' } })
    expect(screen.getByRole('heading', { level: 1, name: '제목' })).toBeInTheDocument()
    expect(screen.getByText('설명')).toBeInTheDocument()
    expect(screen.getByText('2026-01-01')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: '내보내기' })).toBeInTheDocument()
  })

  it('FilterBar 는 group 이고 결과 건수를 표시한다', () => {
    render(FilterBar, { props: { resultCount: 0 }, slots: { default: '<label>기업<select></select></label>' } })
    expect(screen.getByRole('group', { name: '필터' })).toBeInTheDocument()
    expect(screen.getByText('건', { exact: false })).toHaveTextContent('총 0건')
  })

  it('Button 은 loading/disabled 에서 클릭할 수 없다', () => {
    const { unmount } = render(Button, { props: { loading: true }, slots: { default: '저장' } })
    expect(screen.getByRole('button', { name: '저장' })).toBeDisabled()
    expect(screen.getByRole('button', { name: '저장' })).toHaveAttribute('aria-busy', 'true')
    unmount()
    render(Button, { props: { disabled: true }, slots: { default: '삭제' } })
    expect(screen.getByRole('button', { name: '삭제' })).toBeDisabled()
  })

  it('StatCard 는 null 값을 "미공개"로, 증감 null 을 "계산 불가"로 표시한다', () => {
    render(StatCard, { props: { ...base, label: '매출', value: null, delta: null, deltaNote: '전년 값 미공개' } })
    expect(screen.getByText('미공개')).toBeInTheDocument()
    expect(screen.getByText(/계산 불가/)).toHaveTextContent('전년 값 미공개')
    expect(screen.getByText('2025-12-31')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: '금융감독원 공시' })).toBeInTheDocument()
  })

  it('StatCard 는 값과 단위, 증감을 서버 값 그대로 표시한다', () => {
    render(StatCard, { props: { ...base, label: '매출', value: 1234, unit: '억원', delta: 3.2, deltaLabel: '전년 대비' } })
    expect(screen.getByText('1,234')).toBeInTheDocument()
    expect(screen.getByText('+3.2%')).toBeInTheDocument()
  })
})
