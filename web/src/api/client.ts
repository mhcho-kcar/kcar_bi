import type { Company, Derived, Metric, Observation, RunEntry, SourceEntry, TimelineItem } from '@/types/api'

async function get<T>(path: string, params: Record<string, string | undefined> = {}): Promise<T> {
  const qs = new URLSearchParams()
  for (const [k, v] of Object.entries(params)) {
    if (v) qs.set(k, v)
  }
  const query = qs.size ? `?${qs.toString()}` : ''
  const res = await fetch(`/api${path}${query}`)
  if (!res.ok) throw new Error(`API ${res.status}: ${path}`)
  return (await res.json()) as T
}

export const api = {
  companies: () => get<Company[]>('/companies'),
  metrics: () => get<Metric[]>('/metrics'),
  observations: (p: { metric?: string; company?: string; period?: string } = {}) =>
    get<Observation[]>('/observations', p),
  derived: (p: { kind?: string; company?: string } = {}) => get<Derived[]>('/derived', p),
  sources: (p: { status?: string; tier?: string } = {}) => get<SourceEntry[]>('/sources', p),
  runs: () => get<RunEntry[]>('/runs'),
  timeline: (p: { company?: string; category?: string } = {}) => get<TimelineItem[]>('/timeline', p),
}
