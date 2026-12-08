<script setup lang="ts">
import { computed } from 'vue'
import DataCell from '@/components/DataCell.vue'
import type { Company, Observation } from '@/types/api'
import { latestAny, latestValued } from './homeSummary'

const props = defineProps<{ companies: Company[]; observations: Observation[] }>()

const rows = computed(() =>
  props.companies.map((c) => {
    const o = latestValued(props.observations, c.id, 'revenue') ?? latestAny(props.observations, c.id, 'revenue')
    return { company: c, obs: o }
  }),
)
</script>

<template>
  <ul class="glance">
    <li v-for="r in rows" :key="r.company.id">
      <span class="name">{{ r.company.name }}</span>
      <span v-if="r.obs" class="period">{{ r.obs.period }}</span>
      <DataCell
        v-if="r.obs"
        variant="compact"
        :value="r.obs.value"
        unit="억원"
        :source="r.obs.source"
        :as-of="r.obs.asOf"
        :nature="r.obs.nature"
      />
      <span v-else class="muted">미공개</span>
    </li>
  </ul>
  <p class="hint">회계 기준(연결/별도/회계연도)이 서로 달라 순위·합계는 만들지 않습니다. 기준은 실적 분석 화면에서 확인하세요.</p>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.glance {
  list-style: none;
  margin: 0;
  padding: 0;
  li {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: $space-2 $space-3;
    padding: $space-2 0;
    border-bottom: 1px solid $color-border-default;
  }
}
.name { min-width: 96px; font-weight: $font-weight-semibold; }
.period, .muted { font-size: $font-size-caption; color: $color-text-muted; }
.hint {
  margin: $space-2 0 0;
  font-size: $font-size-caption;
  color: $color-text-muted;
}
</style>
