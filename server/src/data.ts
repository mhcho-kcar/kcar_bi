import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import path from 'node:path'
import type { Company, Metric, Observation, TimelineItem } from './types.js'

const dataDir = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'data')

function load<T>(file: string): T {
  return JSON.parse(readFileSync(path.join(dataDir, file), 'utf-8')) as T
}

// 파일을 요청마다 다시 읽는다: 데이터 파일을 고치면 서버 재시작 없이 반영된다.
export const getCompanies = (): Company[] => load<Company[]>('companies.json')
export const getMetrics = (): Metric[] => load<Metric[]>('metrics.json')
export const getObservations = (): Observation[] => load<Observation[]>('observations.json')
export const getTimeline = (): TimelineItem[] => load<TimelineItem[]>('timeline.json')
