// 사용: tsx scripts/generate-report.ts daily [YYYY-MM-DD]
// 코드만으로 reports/daily/<date>.md 를 만든다 (LLM·외부 호출 없음).
import { mkdirSync, writeFileSync } from 'node:fs'
import path from 'node:path'
import { getCompanies, getObservations, getRuns, getSources, getTimeline } from '../server/src/data.js'
import { buildDailyReport } from '../server/src/report-daily.js'
import { defaultReportsDir, isValidDate } from '../server/src/reports.js'

function main(): void {
  const [kind, dateArg] = process.argv.slice(2)
  if (kind !== 'daily') {
    console.error('사용법: generate-report.ts daily [YYYY-MM-DD]')
    process.exit(1)
  }
  const date = dateArg ?? new Date().toISOString().slice(0, 10)
  if (!isValidDate(date)) {
    console.error(`날짜 형식 오류: ${date} (YYYY-MM-DD)`)
    process.exit(1)
  }
  const md = buildDailyReport(
    { companies: getCompanies(), observations: getObservations(), timeline: getTimeline(), sources: getSources(), runs: getRuns() },
    date,
  )
  const dir = path.join(defaultReportsDir, 'daily')
  mkdirSync(dir, { recursive: true })
  const file = path.join(dir, `${date}.md`)
  writeFileSync(file, md, 'utf-8')
  console.log(`생성: ${file}`)
}

main()
