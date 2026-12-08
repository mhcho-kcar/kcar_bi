import { computeAutoCollect, computeDerived } from './derive.js'
import type { Company, Observation, RunEntry, TimelineItem } from './types.js'
import type { RawSource } from './data.js'

// 일간 보고서 생성: 코드만으로 표를 만든다. 해석·전망 문장과 표에 없는 수치는 쓰지 않는다.
// 같은 입력 + 같은 기준일이면 항상 같은 출력(생성 시각은 쓰지 않는다).

export interface DailyReportInput {
  companies: Company[]
  observations: Observation[]
  timeline: TimelineItem[]
  sources: RawSource[]
  runs?: RunEntry[]
}

const NEEDS_CHECK = '[확인 필요]'
const CATEGORY_LABEL: Record<string, string> = { news: '뉴스', service_change: '서비스 변경', disclosure: '공시' }

const cell = (s: string): string => s.replace(/\|/g, '\\|').replace(/\r?\n/g, ' ').trim()

function table(header: string[], rows: string[][]): string[] {
  return [
    `| ${header.join(' | ')} |`,
    `| ${header.map(() => '---').join(' | ')} |`,
    ...rows.map((r) => `| ${r.map(cell).join(' | ')} |`),
  ]
}

/** date 기준 n일 전 (YYYY-MM-DD) */
export function shiftDate(date: string, days: number): string {
  const d = new Date(`${date}T00:00:00Z`)
  d.setUTCDate(d.getUTCDate() + days)
  return d.toISOString().slice(0, 10)
}

export function buildDailyReport(input: DailyReportInput, date: string): string {
  const name = new Map(input.companies.map((c) => [c.id, c.name]))
  const companyName = (id: string): string => name.get(id) ?? id
  const from = shiftDate(date, -6)
  const out: string[] = []

  out.push(`# 일간 보고서 ${date}`, '')
  out.push('> 이 보고서는 코드가 server/data 에서 자동 생성한 표이며 해석을 포함하지 않습니다.', '')
  out.push(`- 생성 기준일: ${date}`, `- 뉴스 조회 기간: ${from} ~ ${date} (기준일 포함 7일)`, '')

  // ① 최근 7일 뉴스
  out.push('## 1. 최근 7일 뉴스', '')
  const recent = input.timeline
    .filter((t) => t.date >= from && t.date <= date)
    .sort((a, b) => b.date.localeCompare(a.date) || a.id.localeCompare(b.id))
  if (recent.length === 0) {
    out.push('최근 7일 신규 항목 없음')
  } else {
    out.push(
      ...table(
        ['제목', '기업', '분류', '게시일', '출처'],
        recent.map((t) => [
          t.title,
          companyName(t.companyId),
          CATEGORY_LABEL[t.category] ?? t.category,
          t.date,
          t.source.url ? `[${t.source.name}](${t.source.url})` : t.source.name,
        ]),
      ),
    )
  }
  out.push('')

  // ② 데이터 현황
  const flagged = input.observations.filter((o) => o.note?.includes(NEEDS_CHECK))
  out.push('## 2. 데이터 현황', '')
  out.push(
    ...table(
      ['항목', '건수'],
      [
        ['관측값 전체', String(input.observations.length)],
        ['미공개(null)', String(input.observations.filter((o) => o.value === null).length)],
        ['샘플(sample)', String(input.observations.filter((o) => o.nature === 'sample').length)],
        [`${NEEDS_CHECK} 메모`, String(flagged.length)],
      ],
    ),
    '',
  )

  // ③ [확인 필요] 목록
  out.push(`## 3. ${NEEDS_CHECK} 메모가 있는 값`, '')
  if (flagged.length === 0) {
    out.push('해당 없음')
  } else {
    const sorted = [...flagged].sort(
      (a, b) =>
        a.companyId.localeCompare(b.companyId) || a.metricId.localeCompare(b.metricId) || a.period.localeCompare(b.period),
    )
    out.push(
      ...table(
        ['기업', '지표', '기간', '값', '출처'],
        sorted.map((o) => [
          companyName(o.companyId),
          o.metricId,
          o.period,
          o.value === null ? 'null' : String(o.value),
          o.source.url ? `[${o.source.name}](${o.source.url})` : o.source.name,
        ]),
      ),
    )
  }
  out.push('')

  // ④ 소스 레지스트리
  out.push('## 4. 소스 레지스트리 요약', '')
  out.push(
    ...table(
      ['항목', '건수'],
      [
        ['전체', String(input.sources.length)],
        ['verified', String(input.sources.filter((s) => s.status === 'verified').length)],
        ['robots 확인', String(input.sources.filter((s) => !!s.robotsCheckedAt).length)],
        ['자동 수집 가능', String(input.sources.filter((s) => computeAutoCollect(s)).length)],
      ],
    ),
    '',
  )

  // ⑤ 파생 지표 계산 불가
  const failed = computeDerived(input.observations).filter((d) => d.value === null)
  out.push('## 5. 파생 지표 계산 불가', '')
  out.push(`계산 불가 건수: ${failed.length}`, '')
  if (failed.length > 0) {
    const counts = new Map<string, number>()
    for (const d of failed) {
      const r = d.reason ?? '사유 없음'
      counts.set(r, (counts.get(r) ?? 0) + 1)
    }
    out.push(
      ...table(
        ['사유', '건수'],
        [...counts.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).map(([r, n]) => [r, String(n)]),
      ),
    )
  }
  out.push('')
  return out.join('\n')
}
