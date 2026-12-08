<script setup lang="ts">
import { computed, ref, watchEffect } from 'vue'
import { CategoryScale, Chart as ChartJS, Legend, LinearScale, LineElement, PointElement, Tooltip } from 'chart.js'
import { toSourceLines } from '@/utils/sources'
import type { ChartData, ChartOptions } from 'chart.js'
import { Line } from 'vue-chartjs'
import ChartSection from '@/components/charts/ChartSection.vue'
import MissingList from '@/components/charts/MissingList.vue'
import type { Company, Metric, Observation } from '@/types/api'
import { COMPANY_COLORS } from '@/utils/colors'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend)

const props = defineProps<{ companies: Company[]; metrics: Metric[]; observations: Observation[] }>()

const metricId = ref('')
const companyMetrics = computed(() => props.metrics.filter((m) => m.scope === 'company'))
const metric = computed(() => companyMetrics.value.find((m) => m.id === metricId.value))
const rows = computed(() => props.observations.filter((o) => o.metricId === metricId.value && o.companyId !== 'market'))
// 달력 연도(YYYY) 기간만 추이로 그린다. 회계연도 등은 비교 막대에서 확인한다.
const periods = computed(() => [...new Set(rows.value.map((o) => o.period))].filter((p) => /^\d{4}$/.test(p)).sort())

watchEffect(() => {
  if (!metricId.value) metricId.value = companyMetrics.value[0]?.id ?? ''
})

const drawn = computed(() =>
  props.companies.filter((c) => rows.value.some((o) => o.companyId === c.id && o.value !== null && /^\d{4}$/.test(o.period))),
)
const missing = computed(() =>
  props.companies.filter((c) => !drawn.value.some((d) => d.id === c.id)).map((c) => c.name),
)

const data = computed<ChartData<'line'>>(() => ({
  labels: periods.value,
  datasets: drawn.value.map((c) => ({
    label: c.name,
    borderColor: COMPANY_COLORS[c.id],
    backgroundColor: COMPANY_COLORS[c.id],
    borderWidth: c.id === 'kcar' ? 3 : 2,
    // 미공개(null)는 0 으로 그리지 않고 선을 끊는다
    spanGaps: false,
    data: periods.value.map((p) => rows.value.find((o) => o.companyId === c.id && o.period === p)?.value ?? null),
  })),
}))

const options = computed<ChartOptions<'line'>>(() => ({
  responsive: true,
  maintainAspectRatio: false,
  scales: { y: { title: { display: true, text: metric.value?.unit ?? '' } } },
}))
</script>

<template>
  <ChartSection
    title="연도별 추이"
    desc="지표를 고르면 기업별 연도 추이를 보여줍니다. 끊어진 선은 값이 없는 해이며 0이 아닙니다."
    :sources="toSourceLines(rows.filter((o) => o.value !== null))"
  >
    <label class="select">
      지표
      <select v-model="metricId">
        <option v-for="m in companyMetrics" :key="m.id" :value="m.id">{{ m.label }} ({{ m.unit }})</option>
      </select>
    </label>
    <p v-if="metric" class="def">{{ metric.description }}</p>
    <div v-if="drawn.length" class="box"><Line :data="data" :options="options" /></div>
    <p v-else class="state-msg">이 지표는 표시할 실제 값이 없습니다.</p>
    <MissingList :names="drawn.length ? missing : []" />
  </ChartSection>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.select {
  display: inline-flex;
  align-items: center;
  gap: $space-2;
  color: $color-text-muted;
}

.def {
  margin: $space-1 0 $space-2;
  font-size: $font-size-caption;
  color: $color-text-muted;
}

.box {
  height: 320px;
}
</style>
