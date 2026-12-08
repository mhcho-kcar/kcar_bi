import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import path from 'node:path'
import type { ReportMeta, ReportType } from './types.js'

export const REPORT_TYPES: readonly ReportType[] = ['daily', 'weekly', 'monthly']
const DATE_RE = /^\d{4}-\d{2}-\d{2}$/

/** 저장소 루트의 reports/ (기본값). 테스트에서는 다른 경로를 넘긴다. */
export const defaultReportsDir = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..', 'reports')

export function isReportType(v: string): v is ReportType {
  return (REPORT_TYPES as readonly string[]).includes(v)
}

/** YYYY-MM-DD 형식이면서 실제 달력에 있는 날짜인지 */
export function isValidDate(v: string): boolean {
  if (!DATE_RE.test(v)) return false
  const d = new Date(`${v}T00:00:00Z`)
  return !Number.isNaN(d.getTime()) && d.toISOString().slice(0, 10) === v
}

function titleOf(markdown: string, fallback: string): string {
  const m = /^#\s+(.+?)\s*$/m.exec(markdown)
  return m ? m[1] : fallback
}

function metaOf(type: ReportType, date: string, markdown: string): ReportMeta {
  return { id: `${type}/${date}`, type, date, title: titleOf(markdown, `${type}/${date}`) }
}

/** reports/<type>/<YYYY-MM-DD>.md 목록, 최신순. 폴더가 없으면 빈 배열. */
export function listReports(dir: string = defaultReportsDir): ReportMeta[] {
  const out: ReportMeta[] = []
  for (const type of REPORT_TYPES) {
    const sub = path.join(dir, type)
    if (!existsSync(sub) || !statSync(sub).isDirectory()) continue
    for (const file of readdirSync(sub)) {
      if (!file.endsWith('.md')) continue
      const date = file.slice(0, -3)
      if (!isValidDate(date)) continue
      out.push(metaOf(type, date, readFileSync(path.join(sub, file), 'utf-8')))
    }
  }
  return out.sort((a, b) => b.date.localeCompare(a.date) || a.type.localeCompare(b.type))
}

export type ReadResult =
  | { ok: true; meta: ReportMeta; markdown: string }
  | { ok: false; status: 400 | 404; error: string }

/** 입력을 화이트리스트(type 목록 + 날짜 형식)로 검증한 뒤에만 파일 경로를 만든다. */
export function readReport(type: string, date: string, dir: string = defaultReportsDir): ReadResult {
  if (!isReportType(type)) return { ok: false, status: 400, error: 'INVALID_TYPE' }
  if (!isValidDate(date)) return { ok: false, status: 400, error: 'INVALID_DATE' }
  const file = path.join(dir, type, `${date}.md`)
  if (!existsSync(file) || !statSync(file).isFile()) return { ok: false, status: 404, error: 'NOT_FOUND' }
  const markdown = readFileSync(file, 'utf-8')
  return { ok: true, meta: metaOf(type, date, markdown), markdown }
}
