import '@testing-library/jest-dom/jest-globals'
import { describe, expect, it } from '@jest/globals'
import { render, screen } from '@testing-library/vue'
import NatureBadge from '@/components/NatureBadge.vue'
import SourceLink from '@/components/SourceLink.vue'
import StateMessage from '@/components/StateMessage.vue'
import type { DataNature } from '@/types/api'

describe('SourceLink', () => {
  it.each(['https://example.com/x', 'http://example.com/x'])('%s 는 링크로 렌더링한다', (url) => {
    render(SourceLink, { props: { source: { name: '공시', url } } })
    expect(screen.getByRole('link', { name: '공시' })).toHaveAttribute('href', url)
  })

  it.each(['javascript:alert(1)', 'data:text/html,x', 'ftp://example.com', '//example.com', ''])(
    '%s 는 링크가 아니라 텍스트로만 표시한다',
    (url) => {
      render(SourceLink, { props: { source: { name: '공시', url } } })
      expect(screen.queryByRole('link')).not.toBeInTheDocument()
      expect(screen.getByText('공시')).toBeInTheDocument()
    },
  )

  it('url 이 null 이면 링크가 아니다', () => {
    render(SourceLink, { props: { source: { name: '공시', url: null } } })
    expect(screen.queryByRole('link')).not.toBeInTheDocument()
    expect(screen.getByText('공시')).toBeInTheDocument()
  })
})

describe('NatureBadge', () => {
  const cases: [DataNature, string][] = [
    ['official', '공식'],
    ['third_party', '외부 자료'],
    ['estimate', '추정'],
    ['sample', '샘플'],
  ]
  it.each(cases)('%s 는 "%s" 로 표시한다', (nature, label) => {
    render(NatureBadge, { props: { nature } })
    expect(screen.getByText(label)).toBeInTheDocument()
  })
})

describe('StateMessage', () => {
  it('로딩 상태', () => {
    render(StateMessage, { props: { loading: true, error: null } })
    expect(screen.getByText('불러오는 중…')).toBeInTheDocument()
  })

  it('에러 상태는 에러 내용을 보여준다', () => {
    render(StateMessage, { props: { loading: false, error: 'HTTP 500' } })
    expect(screen.getByText(/데이터를 불러오지 못했습니다/)).toHaveTextContent('HTTP 500')
  })

  it('빈 상태', () => {
    render(StateMessage, { props: { loading: false, error: null, empty: true } })
    expect(screen.getByText('표시할 데이터가 없습니다.')).toBeInTheDocument()
  })

  it('로딩이 에러·빈 상태보다 우선한다', () => {
    render(StateMessage, { props: { loading: true, error: 'x', empty: true } })
    expect(screen.getByText('불러오는 중…')).toBeInTheDocument()
    expect(screen.queryByText(/불러오지 못했습니다/)).not.toBeInTheDocument()
  })

  it('정상 데이터가 있으면 아무것도 표시하지 않는다', () => {
    const { container } = render(StateMessage, { props: { loading: false, error: null, empty: false } })
    expect(container).toHaveTextContent('')
  })
})
