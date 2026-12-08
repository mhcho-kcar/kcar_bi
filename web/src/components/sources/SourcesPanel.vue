<script setup lang="ts">
import { computed, onMounted, reactive } from 'vue'
import Banner from '@/components/Banner.vue'
import EmptyState from '@/components/EmptyState.vue'
import ErrorState from '@/components/ErrorState.vue'
import FilterBar from '@/components/FilterBar.vue'
import LoadingState from '@/components/LoadingState.vue'
import StatCard from '@/components/StatCard.vue'
import { api } from '@/api/client'
import { useAsync } from '@/composables/useAsync'
import type { SourceEntry } from '@/types/api'
import SourceTable from './SourceTable.vue'
import { EMPTY_FILTER, KIND_LABEL, countSources, filterSources } from './sourceStats'

const state = useAsync<SourceEntry[]>(() => api.sources())
const filter = reactive({ ...EMPTY_FILTER })

const rows = computed(() => state.data.value ?? [])
const counts = computed(() => countSources(rows.value))
const filtered = computed(() => filterSources(rows.value, filter))
const hasFilter = computed(() => Object.values(filter).some((v) => v !== ''))


function reset() {
  Object.assign(filter, EMPTY_FILTER)
}

onMounted(state.run)
</script>

<template>
  <LoadingState v-if="state.loading.value && !state.data.value" :rows="4" />
  <ErrorState v-else-if="state.error.value" :detail="state.error.value" retryable @retry="state.run" />
  <template v-else-if="state.data.value">
    <div class="stats">
      <StatCard label="전체 소스" :value="counts.total" unit="개" />
      <StatCard label="verified" :value="counts.verified" unit="개" />
      <StatCard label="robots.txt 확인 완료" :value="counts.robotsChecked" unit="개" />
      <StatCard label="자동 수집 가능" :value="counts.autoCollect" unit="개" :tone="counts.autoCollect === 0 ? 'warn' : 'success'" />
    </div>
    <p class="registry-note">위 숫자는 소스 레지스트리(<code>server/data/sources.json</code>)에 등록된 항목의 개수이며, 수치 데이터가 아니라서 별도 기준일을 두지 않습니다.</p>

    <Banner tone="info" class="gap">
      자동 수집은 상태가 verified 이고 이용약관이 allowed 이며 robots.txt 확인일이 있는 소스만 허용됩니다. 그 외에는 자동 수집하지 않습니다(CLAUDE.md 규칙).
    </Banner>
    <Banner v-if="counts.autoCollect === 0" tone="warn" class="gap">
      현재 자동 수집 가능한 소스가 0개입니다. 모든 소스가 실사 전이거나 조건을 충족하지 못했습니다.
    </Banner>

    <div class="card">
      <FilterBar label="소스 필터" :result-count="filtered.length">
        <label>티어
          <select v-model="filter.tier" aria-label="티어">
            <option value="">전체</option>
            <option v-for="t in ['1', '2', '3', '4']" :key="t" :value="t">{{ t }}</option>
          </select>
        </label>
        <label>상태
          <select v-model="filter.status" aria-label="상태">
            <option value="">전체</option>
            <option value="verified">확인됨(verified)</option>
            <option value="unverified">미확인(unverified)</option>
            <option value="paused">일시중지(paused)</option>
          </select>
        </label>
        <label>종류
          <select v-model="filter.kind" aria-label="종류">
            <option value="">전체</option>
            <option v-for="(label, k) in KIND_LABEL" :key="k" :value="k">{{ label }}</option>
          </select>
        </label>
        <label>소스명
          <input v-model="filter.query" type="search" placeholder="소스명 검색" aria-label="소스명 검색" />
        </label>
        <template #actions>
          <button v-if="hasFilter" type="button" class="reset" @click="reset">필터 초기화</button>
        </template>
      </FilterBar>

      <EmptyState v-if="rows.length === 0" title="등록된 소스가 없습니다." />
      <EmptyState v-else-if="filtered.length === 0" title="조건에 맞는 소스가 없습니다." description="필터를 바꾸거나 초기화하세요." />
      <SourceTable v-else :rows="filtered" />
    </div>
  </template>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.registry-note {
  margin: 0 0 $space-4;
  font-size: $font-size-caption;
  color: $color-text-muted;
}


.stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: $space-3;
  margin-bottom: $space-4;
}
.gap { margin-bottom: $space-3; }
.reset {
  border: 0;
  background: none;
  color: $color-text-muted;
  text-decoration: underline;
  cursor: pointer;
}
</style>
