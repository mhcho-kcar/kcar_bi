<script setup lang="ts">
import { onMounted } from 'vue'
import { api } from '@/api/client'
import { useAsync } from '@/composables/useAsync'
import CompareBarSection from '@/components/charts/CompareBarSection.vue'
import DerivedBarSection from '@/components/charts/DerivedBarSection.vue'
import MarketSection from '@/components/charts/MarketSection.vue'
import TrendSection from '@/components/charts/TrendSection.vue'
import StateMessage from '@/components/StateMessage.vue'

const state = useAsync(async () => {
  const [companies, metrics, observations, derived] = await Promise.all([
    api.companies(),
    api.metrics(),
    api.observations(),
    api.derived(),
  ])
  return { companies, metrics, observations, derived }
})

onMounted(() => void state.run())

const YOY_KINDS = [
  { kind: 'yoy_revenue', label: '매출액 증감률(YoY)' },
  { kind: 'yoy_operating_income', label: '영업이익 증감률(YoY)' },
] as const
const MARGIN_KINDS = [{ kind: 'operating_margin', label: '영업이익률' }] as const
</script>

<template>
  <h1>차트 대시보드</h1>
  <p class="page-desc">
    기업 비교, 연도별 추이, 증감률, 영업이익률, 시장 통계를 한 화면에서 봅니다. 증감률·영업이익률은 서버가 코드로 계산하며,
    근거 값이 없으면 계산하지 않습니다.
  </p>

  <StateMessage :loading="state.loading.value" :error="state.error.value" />

  <template v-if="state.data.value">
    <CompareBarSection
      :companies="state.data.value.companies"
      :metrics="state.data.value.metrics"
      :observations="state.data.value.observations"
    />
    <TrendSection
      :companies="state.data.value.companies"
      :metrics="state.data.value.metrics"
      :observations="state.data.value.observations"
    />
    <DerivedBarSection
      title="증감률 (전년 대비, YoY)"
      desc="전년 값과 해당 연도 값이 모두 있을 때만 계산합니다. 연도(YYYY) 단위 기간만 대상입니다."
      :companies="state.data.value.companies"
      :derived="state.data.value.derived"
      :kinds="[...YOY_KINDS]"
    />
    <DerivedBarSection
      title="영업이익률 (영업이익 ÷ 매출액)"
      desc="같은 기간의 매출액과 영업이익이 모두 있는 기업만 표시합니다. 연결/별도 기준이 서로 다를 수 있습니다."
      :companies="state.data.value.companies"
      :derived="state.data.value.derived"
      :kinds="[...MARGIN_KINDS]"
    />
    <MarketSection :metrics="state.data.value.metrics" :observations="state.data.value.observations" />
  </template>
</template>
