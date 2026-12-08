import express from 'express'
import { getCompanies, getMetrics, getObservations, getTimeline } from './data.js'
import { computeDerived } from './derive.js'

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

app.use('/api', (_req, res) => {
  res.status(404).json({ error: 'NOT_FOUND' })
})

app.listen(port, () => {
  console.log(`API server: http://localhost:${port}`)
})
