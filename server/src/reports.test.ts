import { afterAll, beforeAll, describe, expect, it } from '@jest/globals'
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { listReports, readReport } from './reports.js'
import { buildDailyReport, type DailyReportInput } from './report-daily.js'
import type { Observation } from './types.js'

let dir: string

beforeAll(() => {
  dir = mkdtempSync(path.join(os.tmpdir(), 'reports-test-'))
  mkdirSync(path.join(dir, 'daily'))
  mkdirSync(path.join(dir, 'weekly'))
  writeFileSync(path.join(dir, 'daily', '2026-12-07.md'), '# 어제\n\n본문')
  writeFileSync(path.join(dir, 'daily', '2026-12-08.md'), '\n# 오늘 보고서\n\n본문')
  writeFileSync(path.join(dir, 'daily', 'notes.md'), '# 무시')
  writeFileSync(path.join(dir, 'weekly', '2026-12-06.md'), '# 주간')
  writeFileSync(path.join(dir, 'secret.md'), '# 비밀')
})
afterAll(() => rmSync(dir, { recursive: true, force: true }))

describe('listReports / readReport', () => {
  it('최신순 목록, 형식 아닌 파일은 제외', () => {
    const l = listReports(dir)
    expect(l.map((r) => r.id)).toEqual(['daily/2026-12-08', 'daily/2026-12-07', 'weekly/2026-12-06'])
    expect(l[0]).toEqual({ id: 'daily/2026-12-08', type: 'daily', date: '2026-12-08', title: '오늘 보고서' })
  })
  it('reports 폴더가 없으면 빈 배열', () => {
    expect(listReports(path.join(dir, 'nope'))).toEqual([])
  })
  it('정상 조회', () => {
    const r = readReport('daily', '2026-12-07', dir)
    expect(r.ok && r.markdown).toContain('본문')
  })
  it('없는 파일은 404', () => {
    expect(readReport('daily', '2026-01-01', dir)).toMatchObject({ ok: false, status: 404 })
  })
  it.each([
    ['daily', '..'],
    ['daily', '../secret'],
    ['daily', '2026-12-08/../../secret'],
    ['daily', '/etc/passwd'],
    ['daily', '2026-13-45'],
    ['daily', '2026-12-8'],
    ['..', '2026-12-08'],
    ['yearly', '2026-12-08'],
    ['/etc', '2026-12-08'],
  ])('경로 조작·형식 오류 차단 %s %s', (t, d) => {
    expect(readReport(t, d, dir)).toMatchObject({ ok: false, status: 400 })
  })
})

const o = (companyId: string, metricId: string, period: string, value: number | null, note?: string): Observation => ({
  companyId,
  metricId,
  period,
  value,
  asOf: '2026-01-01',
  source: { name: '출처', url: null },
  nature: note ? 'third_party' : 'sample',
  note,
})

const input: DailyReportInput = {
  companies: [{ id: 'kcar', name: '케이카', type: 't', description: 'd' }],
  observations: [
    o('kcar', 'revenue', '2024', 100),
    o('kcar', 'revenue', '2025', 110, '원문 대조 전 [확인 필요]'),
    o('kcar', 'operating_income', '2025', null),
  ],
  timeline: [
    { id: 'a', companyId: 'kcar', date: '2026-12-08', category: 'news', title: '새 소식', summary: '', source: { name: '매체', url: 'https://x.test/1' }, nature: 'third_party' },
    { id: 'b', companyId: 'kcar', date: '2026-12-02', category: 'news', title: '경계 포함', summary: '', source: { name: '매체', url: null }, nature: 'third_party' },
    { id: 'c', companyId: 'kcar', date: '2026-12-01', category: 'news', title: '범위 밖', summary: '', source: { name: '매체', url: null }, nature: 'third_party' },
  ],
  sources: [
    { id: 's1', name: 'S1', tier: 1, kind: 'api', url: null, status: 'verified', tosStatus: 'allowed', robotsCheckedAt: '2026-12-01' },
    { id: 's2', name: 'S2', tier: 1, kind: 'web', url: null, status: 'unverified', tosStatus: 'unknown', robotsCheckedAt: null },
  ],
}

describe('buildDailyReport', () => {
  it('같은 입력이면 같은 출력', () => {
    expect(buildDailyReport(input, '2026-12-08')).toBe(buildDailyReport(input, '2026-12-08'))
  })
  it('7일 창(기준일 포함)만 뉴스에 포함', () => {
    const md = buildDailyReport(input, '2026-12-08')
    expect(md).toContain('새 소식')
    expect(md).toContain('경계 포함')
    expect(md).not.toContain('범위 밖')
  })
  it('뉴스가 없으면 안내 문구', () => {
    expect(buildDailyReport(input, '2027-01-30')).toContain('최근 7일 신규 항목 없음')
  })
  it('[확인 필요]·null·sample·소스 건수를 집계', () => {
    const md = buildDailyReport(input, '2026-12-08')
    expect(md).toContain('| 관측값 전체 | 3 |')
    expect(md).toContain('| 미공개(null) | 1 |')
    expect(md).toContain('| 샘플(sample) | 2 |')
    expect(md).toContain('| [확인 필요] 메모 | 1 |')
    expect(md).toContain('| 전체 | 2 |')
    expect(md).toContain('| 자동 수집 가능 | 1 |')
    expect(md).toContain('| 케이카 | revenue | 2025 | 110 |')
  })
  it('파생 지표 계산 불가 건수를 사유와 함께 표기', () => {
    const md = buildDailyReport(input, '2026-12-08')
    expect(md).toMatch(/계산 불가 건수: [1-9]/)
    expect(md).toContain('영업이익 미공개')
  })
  it('안내 문구와 기준일 포함', () => {
    const md = buildDailyReport(input, '2026-12-08')
    expect(md).toContain('해석을 포함하지 않습니다')
    expect(md).toContain('생성 기준일: 2026-12-08')
  })
})
