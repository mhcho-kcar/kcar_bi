import '@testing-library/jest-dom/jest-globals'
import { describe, expect, it } from '@jest/globals'
import { fireEvent, render, screen } from '@testing-library/vue'
import RunHistory from './RunHistory.vue'
import { errorCodeLabel, ERROR_PREFIXES, PLANNED_SCHEDULES, RUN_FLOW } from './automationInfo'
import { durationMs, formatDuration, runDurationLabel } from './runFormat'
import type { RunEntry } from '@/types/api'

describe('duration', () => {
  it('종료-시작을 계산한다', () => {
    expect(durationMs('2026-01-01T00:00:00Z', '2026-01-01T00:01:05Z')).toBe(65000)
  })
  it('종료 전이거나 잘못된 값이면 null', () => {
    expect(durationMs('2026-01-01T00:00:00Z', null)).toBeNull()
    expect(durationMs('x', '2026-01-01T00:00:00Z')).toBeNull()
    expect(durationMs('2026-01-02T00:00:00Z', '2026-01-01T00:00:00Z')).toBeNull()
  })
  it.each([
    [500, '1초 미만'],
    [65000, '1분 5초'],
    [3723000, '1시간 2분 3초'],
    [3600000, '1시간'],
  ])('%d ms -> %s', (ms, label) => expect(formatDuration(ms)).toBe(label))
  it('미종료는 대시', () => expect(runDurationLabel('2026-01-01T00:00:00Z', null)).toBe('—'))
})

describe('error code label', () => {
  it.each(ERROR_PREFIXES.map((p) => [p.prefix, p.label]))('%s -> %s', (prefix, label) => {
    expect(errorCodeLabel(`${prefix}TEST`)).toBe(label)
  })
  it('8개 접두를 모두 포함한다', () => expect(ERROR_PREFIXES).toHaveLength(8))
  it('알 수 없는 접두는 분류 외', () => expect(errorCodeLabel('FOO_1')).toBe('분류 외 오류'))
})

describe('static info', () => {
  it('상태 전이와 주기', () => {
    expect(RUN_FLOW.map((s) => s.state)).toContain('needs_human')
    expect(PLANNED_SCHEDULES.every((s) => s.status === '예정(수동)')).toBe(true)
  })
})

describe('RunHistory', () => {
  it('빈 이력이면 EmptyState', () => {
    render(RunHistory, { props: { runs: [] } })
    expect(screen.getByText('아직 수집 실행 이력이 없습니다')).toBeInTheDocument()
    expect(screen.queryByRole('table')).not.toBeInTheDocument()
  })

  it('이력이 있으면 최신순 표와 오류 펼치기', async () => {
    const runs: RunEntry[] = [
      { id: 'old', type: 'daily', status: 'completed', startedAt: '2026-01-01T00:00:00Z', finishedAt: '2026-01-01T00:01:05Z', summary: '오래된 실행', errors: [] },
      { id: 'new', type: 'weekly', status: 'completed_with_warnings', startedAt: '2026-01-08T00:00:00Z', finishedAt: '2026-01-08T00:00:30Z', summary: '최신 실행', errors: [{ code: 'RATE_429', message: '429 응답을 받았습니다' }] },
    ]
    render(RunHistory, { props: { runs } })
    const rows = screen.getAllByRole('row')
    expect(rows[1]).toHaveTextContent('최신 실행')
    expect(rows[2]).toHaveTextContent('오래된 실행')
    expect(rows[1]).toHaveTextContent('주간')
    expect(rows[1]).toHaveTextContent('30초')
    expect(rows[2]).toHaveTextContent('1분 5초')
    await fireEvent.click(screen.getByRole('button', { name: /오류 목록 펼치기/ }))
    expect(screen.getByText('RATE_429')).toBeInTheDocument()
    expect(screen.getByText('429 응답을 받았습니다')).toBeInTheDocument()
    expect(screen.getByText('호출 제한')).toBeInTheDocument()
  })
})
