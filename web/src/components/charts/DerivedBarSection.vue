<script setup lang="ts">
import { computed, ref, watchEffect } from 'vue'
import { BarElement, CategoryScale, Chart as ChartJS, Legend, LinearScale, Tooltip } from 'chart.js'
import type { ChartData, ChartOptions } from 'chart.js'
import { Bar } from 'vue-chartjs'
import ChartSection from '@/components/charts/ChartSection.vue'
import type { Company, Derived, DerivedKind } from '@/types/api'
import { COMPANY_COLORS } from '@/utils/colors'
import { formatPercent } from '@/utils/format'

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip, Legend)

const props = defineProps<{
  title: string
  desc: string
  companies: Company[]
  derived: Derived[]
  kinds: { kind: DerivedKind; label: string }[]
}>()

const kind = ref<DerivedKind>(props.kinds[0].kind)
const rows = computed(() => props.derived.filter((d) => d.kind === kind.value))
const periods = computed(() => [...new Set(rows.value.map((d) => d.period))].sort())
// 값이 하나라도 있는 기업만 막대로 그린다
const drawn = computed(() => props.companies.filter((c) => rows.value.some((d) => d.companyId === c.id && d.value !== null)))
const nameOf = (id: string) => props.companies.find((c) => c.id === id)?.name ?? id

watchEffect(() => {
  if (!props.kinds.some((k) => k.kind === kind.value)) kind.value = props.kinds[0].kind
})

const data = computed<ChartData<'bar'>>(() => ({
  labels: periods.value,
  datasets: drawn.value.map((c) => ({
    label: c.name,
    backgroundColor: COMPANY_COLORS[c.id],
    data: periods.value.map((p) => rows.value.find((d) => d.companyId === c.id && d.period === p)?.value ?? null),
  })),
}))

const options: ChartOptions<'bar'> = {
  responsive: true,
  maintainAspectRatio: false,
  scales: { y: { title: { display: true, text: '%' } } },
}

const unavailable = computed(() => rows.value.filter((d) => d.value === null && d.inputs.length > 0))
// 계산에 실제로 쓰인 근거 값의 출처·기준일 (중복 제거)
const sourceRows = computed(() => {
  const seen = new Map<string, { name: string; asOf: string }>()
  for (const d of rows.value.filter((r) => r.value !== null)) {
    for (const i of d.inputs) seen.set(`${i.source.name}|${i.asOf}`, { name: i.source.name, asOf: i.asOf })
  }
  return [...seen.values()]
})
</script>

<template>
  <ChartSection :title="title" :desc="desc" :sources="[]">
    <div v-if="kinds.length > 1" class="controls">
      <label>
        지표
        <select v-model="kind">
          <option v-for="k in kinds" :key="k.kind" :value="k.kind">{{ k.label }}</option>
        </select>
      </label>
    </div>
    <div v-if="drawn.length" class="box"><Bar :data="data" :options="options" /></div>
    <p v-else class="state-msg">계산할 수 있는 값이 없습니다.</p>

    <details v-if="unavailable.length" class="why">
      <summary>계산하지 못한 항목 {{ unavailable.length }}건 (사유 보기)</summary>
      <ul>
        <li v-for="(d, i) in unavailable" :key="i">
          {{ nameOf(d.companyId) }} {{ d.period }}: {{ formatPercent(d.value) }} — {{ d.reason }}
        </li>
      </ul>
    </details>

    <div v-if="sourceRows.length" class="basis">
      <strong>계산 근거 값의 출처·기준일</strong> (계산은 서버 코드가 수행하며 값은 추정이 아닙니다)
      <ul>
        <li v-for="(s, i) in sourceRows" :key="i">{{ s.name }} · 기준일 {{ s.asOf }}</li>
      </ul>
    </div>
  </ChartSection>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.controls {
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

.why,
.basis {
  margin-top: $space-3;
  font-size: $font-size-caption;
  color: $color-text-muted;

  ul {
    margin: $space-1 0 0;
    padding-left: $space-5;
  }
}
</style>
