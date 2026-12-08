import express from 'express'
import { getCompanies, getMetrics, getObservations, getRuns, getSources, getTimeline } from './data.js'
import { listReports, readReport } from './reports.js'
import { computeAutoCollect, computeDerived } from './derive.js'

const app = express()
const port = Number(process.env.PORT ?? 3000)

app.get('/api/health', (_req, res) => {
  res.json({ ok: true })
})

app.get('/api/companies', (_req, res) => {
  res.json(getCompanies())
})

app.get('/api/metrics', (_req, res) => {
  res.json(getMetrics())
})

// ?metric=revenue&company=kcar&period=2024  (모두 선택)
app.get('/api/observations', (req, res) => {
  const { metric, company, period } = req.query
  const rows = getObservations().filter(
    (o) =>
      (typeof metric !== 'string' || o.metricId === metric) &&
      (typeof company !== 'string' || o.companyId === company) &&
      (typeof period !== 'string' || o.period === period),
  )
  res.json(rows)
})

// 파생 지표(증감률·영업이익률). ?kind=operating_margin&company=kcar (모두 선택)
app.get('/api/derived', (req, res) => {
  const { kind, company } = req.query
  const rows = computeDerived(getObservations()).filter(
    (d) => (typeof kind !== 'string' || d.kind === kind) && (typeof company !== 'string' || d.companyId === company),
  )
  res.json(rows)
})

// ?company=kcar&category=news  (모두 선택). 최신순.
app.get('/api/timeline', (req, res) => {
  const { company, category } = req.query
  const rows = getTimeline()
    .filter(
      (t) =>
        (typeof company !== 'string' || t.companyId === company) &&
        (typeof category !== 'string' || t.category === category),
    )
    .sort((a, b) => b.date.localeCompare(a.date))
  res.json(rows)
})

// ?status=verified&tier=1  (모두 선택). autoCollect 는 서버 계산.
app.get('/api/sources', (req, res) => {
  const { status, tier } = req.query
  const rows = getSources()
    .filter((s) => (typeof status !== 'string' || s.status === status) && (typeof tier !== 'string' || String(s.tier) === tier))
    .map((s) => ({ ...s, autoCollect: computeAutoCollect(s) }))
  res.json(rows)
})

// 수집 이력. 최신순.
app.get('/api/runs', (_req, res) => {
  res.json(getRuns().sort((a, b) => b.startedAt.localeCompare(a.startedAt)))
})

// 보고서 목록(최신순). reports/ 가 없으면 빈 배열.
app.get('/api/reports', (_req, res) => {
  res.json(listReports())
})

// type=daily|weekly|monthly, date=YYYY-MM-DD 만 허용(그 외 400, 파일 없음 404)
app.get('/api/reports/:type/:date', (req, res) => {
  const r = readReport(req.params.type, req.params.date)
  if (!r.ok) {
    res.status(r.status).json({ error: r.error })
    return
  }
  res.json({ meta: r.meta, markdown: r.markdown })
})

app.use('/api', (_req, res) => {
  res.status(404).json({ error: 'NOT_FOUND' })
})

app.listen(port, () => {
  console.log(`API server: http://localhost:${port}`)
})
