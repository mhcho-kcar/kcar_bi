<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api } from '@/api/client'
import { useAsync } from '@/composables/useAsync'
import NatureBadge from '@/components/NatureBadge.vue'
import SourceLink from '@/components/SourceLink.vue'
import StateMessage from '@/components/StateMessage.vue'
import type { Company, Metric, Observation } from '@/types/api'
import { formatValue } from '@/utils/format'

interface Bundle {
  companies: Company[]
  metrics: Metric[]
  observations: Observation[]
}

const state = useAsync<Bundle>(async () => {
  const [companies, metrics, observations] = await Promise.all([api.companies(), api.metrics(), api.observations()])
  return { companies, metrics: metrics.filter((m) => m.scope === 'company'), observations }
})

const period = ref('')

const periods = computed(() =>
  [...new Set((state.data.value?.observations ?? []).map((o) => o.period))].sort().reverse(),
)

onMounted(async () => {
  await state.run()
  period.value = periods.value[0] ?? ''
})

function cell(companyId: string, metricId: string): Observation | undefined {
  return state.data.value?.observations.find(
    (o) => o.companyId === companyId && o.metricId === metricId && o.period === period.value,
  )
}
</script>

<template>
  <h1>기업 비교</h1>
  <p class="page-desc">기업별 지표를 한 표에서 비교합니다. 모든 값에 기준일과 출처를 함께 표시합니다.</p>

  <StateMessage :loading="state.loading.value" :error="state.error.value" />

  <template v-if="state.data.value">
    <label class="period-select">
      집계 기간
      <select v-model="period">
        <option v-for="p in periods" :key="p" :value="p">{{ p }}</option>
      </select>
    </label>

    <div class="card table-wrap">
      <table>
        <thead>
          <tr>
            <th>기업</th>
            <th v-for="m in state.data.value.metrics" :key="m.id" :title="m.description">
              {{ m.label }}
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="c in state.data.value.companies" :key="c.id" :class="{ 'is-self': c.id === 'kcar' }">
            <th scope="row">
              {{ c.name }}
              <small>{{ c.type }}</small>
            </th>
            <td v-for="m in state.data.value.metrics" :key="m.id">
              <template v-if="cell(c.id, m.id)">
                <div class="value" :class="{ 'is-null': cell(c.id, m.id)?.value === null }">
                  {{ formatValue(cell(c.id, m.id)!.value, m.unit) }}
                </div>
                <div v-if="cell(c.id, m.id)!.value !== null" class="meta">
                  <NatureBadge :nature="cell(c.id, m.id)!.nature" />
                  기준일 {{ cell(c.id, m.id)!.asOf }}
                </div>
                <div v-if="cell(c.id, m.id)!.value !== null" class="meta">
                  출처: <SourceLink :source="cell(c.id, m.id)!.source" />
                </div>
                <div v-if="cell(c.id, m.id)!.note" class="meta note">{{ cell(c.id, m.id)!.note }}</div>
              </template>
              <span v-else class="meta">데이터 없음</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p class="footnote">
      '미공개'는 확인된 값이 없는 경우이며 0이 아닙니다. 등록 매물 수는 판매량이 아닙니다. 기업마다
      연결/별도, 회계연도 기준이 다를 수 있으니 각 칸의 메모를 확인하세요.
    </p>
  </template>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.period-select {
  display: inline-flex;
  align-items: center;
  gap: $space-2;
  margin-bottom: $space-3;
  color: $color-text-muted;
}

.table-wrap {
  padding: 0;
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  padding: $space-3 $space-4;
  text-align: left;
  vertical-align: top;
  border-bottom: 1px solid $color-border-default;
}

thead th {
  background: $color-bg-subtle;
  font-weight: $font-weight-semibold;
  white-space: nowrap;
}

tbody tr:last-child th,
tbody tr:last-child td {
  border-bottom: 0;
}

tbody th small {
  display: block;
  font-weight: $font-weight-regular;
  color: $color-text-muted;
}

.is-self {
  background: $color-bg-selected;
}

.value {
  font-weight: $font-weight-semibold;

  &.is-null {
    color: $color-text-muted;
    font-weight: $font-weight-regular;
  }
}

.meta {
  font-size: $font-size-caption;
  color: $color-text-muted;
}

.note {
  margin-top: $space-1;
  color: $color-warn-text;
}

.footnote {
  margin-top: $space-3;
  font-size: $font-size-caption;
  color: $color-text-muted;
}
</style>
