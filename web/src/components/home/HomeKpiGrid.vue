<script setup lang="ts">
import { computed } from 'vue'
import StatCard from '@/components/StatCard.vue'
import type { DataNature, Derived, Observation, Source } from '@/types/api'
import { findDerived, latestValued } from './homeSummary'

const props = defineProps<{ observations: Observation[]; derived: Derived[] }>()

interface Kpi {
  key: string
  label: string
  value: number | null
  unit: string
  delta?: number | null
  deltaNote?: string
  deltaLabel?: string
  source: Source
  asOf: string
  nature: DataNature
  to: string
  basis: string
  note?: string
}

const NO_SOURCE: Source = { name: '입력된 값 없음', url: null }

function fromObs(key: string, label: string, o: Observation | null, unit: string, to: string): Kpi {
  return {
    key,
    label,
    value: o?.value ?? null,
    unit,
    source: o?.source ?? NO_SOURCE,
    asOf: o?.asOf ?? '-',
    nature: o?.nature ?? 'estimate',
    to,
    basis: o ? `${o.period} 기준` : '',
    note: o?.note,
  }
}

const cards = computed<Kpi[]>(() => {
  const obs = props.observations
  const rev = latestValued(obs, 'kcar', 'revenue')
  const oi = latestValued(obs, 'kcar', 'operating_income')
  const revCard = fromObs('rev', '케이카 매출액', rev, '억원', '/performance')
  const oiCard = fromObs('oi', '케이카 영업이익', oi, '억원', '/performance')
  const yoyRev = rev ? findDerived(props.derived, 'kcar', 'yoy_revenue', rev.period) : null
  const yoyOi = oi ? findDerived(props.derived, 'kcar', 'yoy_operating_income', oi.period) : null
  if (yoyRev) Object.assign(revCard, { delta: yoyRev.value, deltaNote: yoyRev.reason, deltaLabel: '전년 대비' })
  if (yoyOi) Object.assign(oiCard, { delta: yoyOi.value, deltaNote: yoyOi.reason, deltaLabel: '전년 대비' })

  // 영업이익률은 서버가 계산한 값 그대로. 출처·기준일은 입력 관측값 기준.
  const marginPeriod = oi?.period ?? rev?.period ?? ''
  const margin = findDerived(props.derived, 'kcar', 'operating_margin', marginPeriod)
  const marginInput = margin?.inputs[0]
  const marginCard: Kpi = {
    key: 'margin',
    label: '케이카 영업이익률',
    value: margin?.value ?? null,
    unit: '%',
    source: marginInput?.source ?? NO_SOURCE,
    asOf: marginInput?.asOf ?? '-',
    nature: oi?.nature ?? 'estimate',
    to: '/performance',
    basis: margin ? `${margin.period} 기준` : '',
    note: margin && margin.value === null ? `계산 불가${margin.reason ? `: ${margin.reason}` : ''}` : undefined,
  }

  return [
    revCard,
    oiCard,
    marginCard,
    fromObs('press', '시장 거래량 (보도 기준)', latestValued(obs, 'market', 'used_car_trades_press'), '대', '/market'),
    fromObs('kaizyou', '시장 실거래 대수 (카이즈유 집계)', latestValued(obs, 'market', 'used_car_trades_kaizyou'), '대', '/market'),
  ]
})
</script>

<template>
  <div class="kpi-grid">
    <div v-for="c in cards" :key="c.key" class="kpi">
      <StatCard
        :label="c.label"
        :value="c.value"
        :unit="c.unit"
        :delta="c.delta"
        :delta-note="c.deltaNote"
        :delta-label="c.deltaLabel"
        :source="c.source"
        :as-of="c.asOf"
        :nature="c.nature"
        :to="c.to"
      />
      <p v-if="c.basis" class="basis">{{ c.basis }}</p>
      <p v-if="c.note" class="note">{{ c.note }}</p>
    </div>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: $space-4;
}
.kpi { display: flex; flex-direction: column; gap: $space-1; }
.basis, .note {
  margin: 0;
  font-size: $font-size-caption;
  line-height: $line-height-caption;
  color: $color-text-muted;
}
.note { color: $color-warn-text; }
</style>
