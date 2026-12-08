import type { DataNature, Observation, Source } from '@/types/api'

export interface SourceLine {
  source: Source
  asOf: string
  nature: DataNature
}

/** 관측값 목록에서 중복을 뺀 출처·기준일 목록을 만든다. */
export function toSourceLines(rows: Pick<Observation, 'source' | 'asOf' | 'nature'>[]): SourceLine[] {
  const seen = new Map<string, SourceLine>()
  for (const r of rows) {
    seen.set(`${r.source.name}|${r.source.url ?? ''}|${r.asOf}|${r.nature}`, {
      source: r.source,
      asOf: r.asOf,
      nature: r.nature,
    })
  }
  return [...seen.values()]
}
