<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { CategoryScale, Chart as ChartJS, Legend, LinearScale, LineElement, PointElement, Tooltip } from 'chart.js'
import type { ChartData, ChartOptions } from 'chart.js'
import { Line } from 'vue-chartjs'
import { api } from '@/api/client'
import { useAsync } from '@/composables/useAsync'
import NatureBadge from '@/components/NatureBadge.vue'
import SourceLink from '@/components/SourceLink.vue'
import StateMessage from '@/components/StateMessage.vue'
import type { Company, Metric, Observation } from '@/types/api'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend)

// _variables.scss 의 $company-colors 와 같은 값
const COLORS: Record<string, string> = {
  kcar: '#1b64da',
  encar: '#f59f00',
  kbchachacha: '#2f9e44',
  heydealer: '#9c36b5',
  daangn_car: '#e8590c',
}

const base = useAsync(async () => {
  const [companies, metrics] = await Promise.all([api.companies(), api.metrics()])
  return { companies, metrics }
})
const obs = useAsync<Observation[]>(() => api.observations({ metric: metricId.value }))

const metricId = ref('')
const metric = computed<Metric | undefined>(() => base.data.value?.metrics.find((m) => m.id === metricId.value))
const companies = computed<Company[]>(() => base.data.value?.companies ?? [])

onMounted(async () => {
  await base.run()
  metricId.value = base.data.value?.metrics[0]?.id ?? ''
})
watch(metricId, (id) => {
  if (id) void obs.run()
})

const periods = computed(() => [...new Set((obs.data.value ?? []).map((o) => o.period))].sort())

const chartData = computed<ChartData<'line'>>(() => ({
  labels: periods.value,
  datasets: companies.value.map((c) => ({
    label: c.name,
    borderColor: COLORS[c.id],
    backgroundColor: COLORS[c.id],
    borderWidth: c.id === 'kcar' ? 3 : 2,
    // 미공개(null)는 0 으로 그리지 않고 선을 끊는다
    spanGaps: false,
    data: periods.value.map(
      (p) => (obs.data.value ?? []).find((o) => o.companyId === c.id && o.period === p)?.value ?? null,
    ),
  })),
}))

const chartOptions = computed<ChartOptions<'line'>>(() => ({
  responsive: true,
  maintainAspectRatio: false,
  scales: { y: { title: { display: true, text: metric.value?.unit ?? '' } } },
}))

const sourceRows = computed(() => {
  const seen = new Map<string, Observation>()
  for (const o of obs.data.value ?? []) {
    seen.set(`${o.source.name}|${o.asOf}|${o.nature}`, o)
  }
  return [...seen.values()]
})
</script>

<template>
  <h1>차트 대시보드</h1>
  <p class="page-desc">지표를 고르면 기업별 연도 추이를 선 그래프로 보여줍니다.</p>

  <StateMessage :loading="base.loading.value" :error="base.error.value" />

  <template v-if="base.data.value">
    <label class="metric-select">
      지표
      <select v-model="metricId">
        <option v-for="m in base.data.value.metrics" :key="m.id" :value="m.id">
          {{ m.label }} ({{ m.unit }})
        </option>
      </select>
    </label>

    <p v-if="metric" class="metric-desc">{{ metric.description }}</p>

    <StateMessage :loading="obs.loading.value" :error="obs.error.value" />

    <div v-if="obs.data.value" class="card chart-box">
      <Line :data="chartData" :options="chartOptions" />
    </div>

    <div v-if="sourceRows.length" class="card sources">
      <strong>이 차트의 출처·기준일</strong>
      <ul>
        <li v-for="o in sourceRows" :key="`${o.source.name}${o.asOf}${o.nature}`">
          <SourceLink :source="o.source" /> · 기준일 {{ o.asOf }} <NatureBadge :nature="o.nature" />
        </li>
      </ul>
      <small>끊어진 선은 미공개 값입니다(0이 아님).</small>
    </div>
  </template>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.metric-select {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: $color-muted;
}

.metric-desc {
  margin: 4px 0 12px;
  font-size: 13px;
  color: $color-muted;
}

.chart-box {
  height: 380px;
  margin-bottom: $gap;
}

.sources {
  ul {
    margin: 8px 0;
    padding-left: 18px;
  }

  small {
    color: $color-muted;
  }
}
</style>
