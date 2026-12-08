<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api } from '@/api/client'
import { useAsync } from '@/composables/useAsync'
import Banner from '@/components/Banner.vue'
import FilterBar from '@/components/FilterBar.vue'
import PageHeader from '@/components/PageHeader.vue'
import StateMessage from '@/components/StateMessage.vue'
import { findBasisIssues } from '@/components/performance/basisCheck'
import CompareTable from '@/components/performance/CompareTable.vue'
import PerformanceCharts from '@/components/performance/PerformanceCharts.vue'

const state = useAsync(async () => {
  const [companies, metrics, observations, derived] = await Promise.all([
    api.companies(),
    api.metrics(),
    api.observations(),
    api.derived(),
  ])
  return { companies, metrics: metrics.filter((m) => m.scope === 'company'), observations, derived }
})

type Tab = 'table' | 'chart'
const TABS: { id: Tab; label: string }[] = [
  { id: 'table', label: '표' },
  { id: 'chart', label: '차트' },
]
const tab = ref<Tab>('table')
const period = ref('')

const periods = computed(() =>
  Array.from(new Set((state.data.value?.observations ?? []).map((o) => o.period)))
    .sort()
    .reverse(),
)

onMounted(async () => {
  await state.run()
  period.value = periods.value[0] ?? ''
})

// V-010: 선택한 기간에서 지표별로 기준이 섞여 있는지 검사한다(문자열 검사만).
const basisWarnings = computed(() => {
  const d = state.data.value
  if (!d) return []
  const names = new Map(d.companies.map((c) => [c.id, c.name]))
  return d.metrics.flatMap((m) => {
    const rows = d.observations
      .filter((o) => o.metricId === m.id && o.period === period.value && names.has(o.companyId))
      .map((o) => ({ companyId: o.companyId, companyName: names.get(o.companyId) ?? o.companyId, period: o.period, value: o.value, note: o.note }))
    const issues = findBasisIssues(rows)
    return issues.length ? [{ metric: m.label, issues }] : []
  })
})

function onKey(e: KeyboardEvent): void {
  if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return
  tab.value = tab.value === 'table' ? 'chart' : 'table'
  document.getElementById(`perf-tab-${tab.value}`)?.focus()
}
</script>

<template>
  <PageHeader
    title="기업 실적 분석"
    description="기업별 지표를 표와 차트로 비교합니다. 모든 값에 기준일과 출처를 함께 표시합니다."
  />

  <StateMessage :loading="state.loading.value" :error="state.error.value" />

  <template v-if="state.data.value">
    <div class="tabs" role="tablist" aria-label="보기 방식" @keydown="onKey">
      <button
        v-for="t in TABS"
        :id="`perf-tab-${t.id}`"
        :key="t.id"
        type="button"
        role="tab"
        class="tab"
        :class="{ 'is-active': tab === t.id }"
        :aria-selected="tab === t.id"
        :aria-controls="`perf-panel-${t.id}`"
        :tabindex="tab === t.id ? 0 : -1"
        @click="tab = t.id"
      >
        {{ t.label }}
      </button>
    </div>

    <section v-if="tab === 'table'" id="perf-panel-table" role="tabpanel" aria-labelledby="perf-tab-table">
      <FilterBar label="기간 선택">
        <label>
          집계 기간
          <select v-model="period">
            <option v-for="p in periods" :key="p" :value="p">{{ p }}</option>
          </select>
        </label>
      </FilterBar>

      <Banner v-if="basisWarnings.length" tone="warn" title="기준 상이 경고">
        기업마다 회계 기준(연결/별도/회계연도)이 달라 직접 비교할 수 없습니다.
        <ul class="warn-list">
          <li v-for="w in basisWarnings" :key="w.metric">
            <strong>{{ w.metric }}</strong>:
            <span v-for="(i, idx) in w.issues" :key="`${i.companyId}-${i.reason}`">
              {{ idx > 0 ? ', ' : '' }}{{ i.companyName }}({{ i.detail }})
            </span>
          </li>
        </ul>
      </Banner>

      <CompareTable
        :companies="state.data.value.companies"
        :metrics="state.data.value.metrics"
        :observations="state.data.value.observations"
        :period="period"
      />
      <p class="footnote">
        '미공개'는 확인된 값이 없는 경우이며 0이 아닙니다. 등록 매물 수는 판매량이 아닙니다. 기업마다 연결/별도, 회계연도
        기준이 다를 수 있으니 각 칸의 메모를 확인하세요.
      </p>
    </section>

    <section v-else id="perf-panel-chart" role="tabpanel" aria-labelledby="perf-tab-chart">
      <PerformanceCharts
        :companies="state.data.value.companies"
        :metrics="state.data.value.metrics"
        :observations="state.data.value.observations"
        :derived="state.data.value.derived"
      />
      <p class="footnote">
        시장 규모·거래량 같은 시장 통계는 <router-link to="/market">중고차 시장 분석</router-link>에서 확인하세요.
      </p>
    </section>
  </template>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.tabs {
  display: flex;
  gap: $space-1;
  margin-bottom: $space-4;
  border-bottom: 1px solid $color-border-default;
}

.tab {
  padding: $space-2 $space-4;
  border: 0;
  border-bottom: 2px solid transparent;
  background: transparent;
  color: $color-text-muted;
  font: inherit;
  cursor: pointer;

  &.is-active {
    color: $color-text-default;
    font-weight: $font-weight-semibold;
    border-bottom-color: $color-text-default;
  }
}

.warn-list {
  margin: $space-1 0 0;
  padding-left: $space-4;
}

.banner {
  margin-bottom: $space-3;
}

.footnote {
  margin-top: $space-3;
  font-size: $font-size-caption;
  color: $color-text-muted;
}
</style>
