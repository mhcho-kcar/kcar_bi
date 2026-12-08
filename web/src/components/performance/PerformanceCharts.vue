<script setup lang="ts">
import CompareBarSection from '@/components/charts/CompareBarSection.vue'
import DerivedBarSection from '@/components/charts/DerivedBarSection.vue'
import TrendSection from '@/components/charts/TrendSection.vue'
import type { Company, Derived, Metric, Observation } from '@/types/api'

defineProps<{ companies: Company[]; metrics: Metric[]; observations: Observation[]; derived: Derived[] }>()

const YOY_KINDS = [
  { kind: 'yoy_revenue', label: '매출액 증감률(YoY)' },
  { kind: 'yoy_operating_income', label: '영업이익 증감률(YoY)' },
] as const
const MARGIN_KINDS = [{ kind: 'operating_margin', label: '영업이익률' }] as const
</script>

<template>
  <div>
    <CompareBarSection :companies="companies" :metrics="metrics" :observations="observations" />
    <TrendSection :companies="companies" :metrics="metrics" :observations="observations" />
    <DerivedBarSection
      title="증감률 (전년 대비, YoY)"
      desc="전년 값과 해당 연도 값이 모두 있을 때만 계산합니다. 연도(YYYY) 단위 기간만 대상입니다."
      :companies="companies"
      :derived="derived"
      :kinds="[...YOY_KINDS]"
    />
    <DerivedBarSection
      title="영업이익률 (영업이익 ÷ 매출액)"
      desc="같은 기간의 매출액과 영업이익이 모두 있는 기업만 표시합니다. 연결/별도 기준이 서로 다를 수 있습니다."
      :companies="companies"
      :derived="derived"
      :kinds="[...MARGIN_KINDS]"
    />
  </div>
</template>
