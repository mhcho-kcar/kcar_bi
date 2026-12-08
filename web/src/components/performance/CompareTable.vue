<script setup lang="ts">
import DataCell from '@/components/DataCell.vue'
import SourceLink from '@/components/SourceLink.vue'
import type { Company, Metric, Observation } from '@/types/api'

const props = defineProps<{ companies: Company[]; metrics: Metric[]; observations: Observation[]; period: string }>()

function cell(companyId: string, metricId: string): Observation | undefined {
  return props.observations.find((o) => o.companyId === companyId && o.metricId === metricId && o.period === props.period)
}
</script>

<template>
  <div class="card table-wrap">
    <table>
      <caption class="sr-only">
        기업별 지표 비교 ({{ period }})
      </caption>
      <thead>
        <tr>
          <th scope="col">기업</th>
          <th v-for="m in metrics" :key="m.id" scope="col" :title="m.description">{{ m.label }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="c in companies" :key="c.id" :class="{ 'is-self': c.id === 'kcar' }">
          <th scope="row">
            {{ c.name }}
            <span v-if="c.id === 'kcar'" class="self-tag">자사</span>
            <small>{{ c.type }}</small>
          </th>
          <td v-for="m in metrics" :key="m.id">
            <template v-if="cell(c.id, m.id)">
              <DataCell
                variant="compact"
                :value="cell(c.id, m.id)!.value"
                :unit="m.unit"
                :source="cell(c.id, m.id)!.source"
                :as-of="cell(c.id, m.id)!.asOf"
                :nature="cell(c.id, m.id)!.nature"
              />
              <div class="meta">
                기준일 {{ cell(c.id, m.id)!.asOf }} · 출처: <SourceLink :source="cell(c.id, m.id)!.source" />
              </div>
              <div v-if="cell(c.id, m.id)!.note" class="meta note">{{ cell(c.id, m.id)!.note }}</div>
            </template>
            <span v-else class="meta">데이터 없음</span>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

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

tbody th {
  min-width: 7rem;
}

tbody th small {
  display: block;
  font-weight: $font-weight-regular;
  color: $color-text-muted;
}

.is-self {
  background: $color-bg-selected;
}

.self-tag {
  margin-left: $space-1;
  padding: 0 $space-1;
  border: 1px solid $color-border-default;
  border-radius: $radius-sm;
  font-size: $font-size-caption;
  font-weight: $font-weight-regular;
}

.meta {
  margin-top: $space-1;
  font-size: $font-size-caption;
  color: $color-text-muted;
}

.note {
  color: $color-warn-text;
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
}
</style>
