<script setup lang="ts">
import { computed, ref, watchEffect } from 'vue'
import { BarElement, CategoryScale, Chart as ChartJS, Legend, LinearScale, Tooltip } from 'chart.js'
import { toSourceLines } from '@/utils/sources'
import type { ChartData, ChartOptions } from 'chart.js'
import { Bar } from 'vue-chartjs'
import ChartSection from '@/components/charts/ChartSection.vue'
import MissingList from '@/components/charts/MissingList.vue'
import type { Company, Metric, Observation } from '@/types/api'
import { COMPANY_COLORS } from '@/utils/colors'

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip, Legend)

const props = defineProps<{ companies: Company[]; metrics: Metric[]; observations: Observation[] }>()

const metricId = ref('')
const period = ref('')

const companyMetrics = computed(() => props.metrics.filter((m) => m.scope === 'company'))
const metric = computed(() => companyMetrics.value.find((m) => m.id === metricId.value))
const rows = computed(() => props.observations.filter((o) => o.metricId === metricId.value && o.companyId !== 'market'))
const periods = computed(() =>
  [...new Set(rows.value.filter((o) => o.value !== null).map((o) => o.period))].sort().reverse(),
)

watchEffect(() => {
  if (!metricId.value) metricId.value = companyMetrics.value.find((m) => m.id === 'revenue')?.id ?? companyMetrics.value[0]?.id ?? ''
  if (!periods.value.includes(period.value)) period.value = periods.value[0] ?? ''
})

const picked = computed(() =>
  props.companies.map((c) => ({
    company: c,
    obs: rows.value.find((o) => o.companyId === c.id && o.period === period.value),
  })),
)
const withValue = computed(() => picked.value.filter((p) => p.obs && p.obs.value !== null))
const missing = computed(() => picked.value.filter((p) => !p.obs || p.obs.value === null).map((p) => p.company.name))

const data = computed<ChartData<'bar'>>(() => ({
  labels: withValue.value.map((p) => p.company.name),
  datasets: [
    {
      label: metric.value ? `${metric.value.label} (${metric.value.unit})` : '',
      data: withValue.value.map((p) => p.obs!.value),
      backgroundColor: withValue.value.map((p) => COMPANY_COLORS[p.company.id]),
    },
  ],
}))

const options = computed<ChartOptions<'bar'>>(() => ({
  responsive: true,
  maintainAspectRatio: false,
  plugins: { legend: { display: false } },
  scales: { y: { beginAtZero: true, title: { display: true, text: metric.value?.unit ?? '' } } },
}))
</script>

<template>
  <ChartSection
    title="기업 비교 (막대)"
    desc="선택한 기간·지표를 기업별 막대로 비교합니다. 기업마다 연결/별도, 회계연도 기준이 다를 수 있어 메모를 확인하세요."
    :sources="toSourceLines(withValue.map((p) => p.obs!))"
  >
    <div class="controls">
      <label>
        지표
        <select v-model="metricId">
          <option v-for="m in companyMetrics" :key="m.id" :value="m.id">{{ m.label }}</option>
        </select>
      </label>
      <label>
        기간
        <select v-model="period">
          <option v-for="p in periods" :key="p" :value="p">{{ p }}</option>
        </select>
      </label>
    </div>
    <div v-if="withValue.length" class="box"><Bar :data="data" :options="options" /></div>
    <p v-else class="state-msg">이 지표·기간에 표시할 값이 없습니다.</p>
    <MissingList :names="missing" />
    <ul v-if="withValue.some((p) => p.obs?.note)" class="notes">
      <li v-for="p in withValue.filter((q) => q.obs?.note)" :key="p.company.id">
        <strong>{{ p.company.name }}</strong>: {{ p.obs!.note }}
      </li>
    </ul>
  </ChartSection>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.controls {
  display: flex;
  gap: $space-4;
  margin-bottom: $space-2;

  label {
    display: inline-flex;
    align-items: center;
    gap: $space-2;
    color: $color-text-muted;
  }
}

.box {
  height: 300px;
}

.notes {
  margin: $space-2 0 0;
  padding-left: $space-5;
  font-size: $font-size-caption;
  color: $color-warn-text;
}
</style>
