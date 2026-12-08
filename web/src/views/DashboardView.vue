<script setup lang="ts">
import { onMounted } from 'vue'
import { api } from '@/api/client'
import { useAsync } from '@/composables/useAsync'
import MarketSection from '@/components/charts/MarketSection.vue'
import PerformanceCharts from '@/components/performance/PerformanceCharts.vue'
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
</script>

<template>
  <h1>차트 대시보드</h1>
  <p class="page-desc">
    기업 비교, 연도별 추이, 증감률, 영업이익률, 시장 통계를 한 화면에서 봅니다. 증감률·영업이익률은 서버가 코드로 계산하며,
    근거 값이 없으면 계산하지 않습니다.
  </p>

  <StateMessage :loading="state.loading.value" :error="state.error.value" />

  <template v-if="state.data.value">
    <PerformanceCharts
      :companies="state.data.value.companies"
      :metrics="state.data.value.metrics"
      :observations="state.data.value.observations"
      :derived="state.data.value.derived"
    />
    <MarketSection :metrics="state.data.value.metrics" :observations="state.data.value.observations" />
  </template>
</template>
