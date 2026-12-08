<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { api } from '@/api/client'
import { useAsync } from '@/composables/useAsync'
import Button from '@/components/Button.vue'
import EmptyState from '@/components/EmptyState.vue'
import FilterBar from '@/components/FilterBar.vue'
import NewsList from '@/components/NewsList.vue'
import PageHeader from '@/components/PageHeader.vue'
import Pagination from '@/components/Pagination.vue'
import StateMessage from '@/components/StateMessage.vue'
import {
  CATEGORY_LABEL,
  EMPTY_FILTER,
  PAGE_SIZE,
  filterNews,
  pageCountOf,
  paginate,
} from '@/components/news/newsUtils'
import type { TimelineItem } from '@/types/api'

const company = ref(EMPTY_FILTER.company)
const category = ref(EMPTY_FILTER.category)
const from = ref(EMPTY_FILTER.from)
const to = ref(EMPTY_FILTER.to)
const query = ref(EMPTY_FILTER.query)
const page = ref(1)

const companies = useAsync(() => api.companies())
// API 가 전체를 내려주므로 한 번만 받고 화면에서 거른다
const items = useAsync<TimelineItem[]>(() => api.timeline())

const nameOf = computed(() => {
  const map = new Map((companies.data.value ?? []).map((c) => [c.id, c.name]))
  return (id: string) => map.get(id) ?? id
})

const filtered = computed(() =>
  filterNews(items.data.value ?? [], {
    company: company.value,
    category: category.value,
    from: from.value,
    to: to.value,
    query: query.value,
  }),
)
const pageCount = computed(() => pageCountOf(filtered.value.length))
const visible = computed(() => paginate(filtered.value, page.value))
const rangeInvalid = computed(() => !!from.value && !!to.value && from.value > to.value)
const isFiltered = computed(() => !!(company.value || category.value || from.value || to.value || query.value))

watch([company, category, from, to, query], () => {
  page.value = 1
})

function reset(): void {
  company.value = EMPTY_FILTER.company
  category.value = EMPTY_FILTER.category
  from.value = EMPTY_FILTER.from
  to.value = EMPTY_FILTER.to
  query.value = EMPTY_FILTER.query
}

onMounted(async () => {
  await Promise.all([companies.run(), items.run()])
})
</script>

<template>
  <PageHeader
    title="산업·기술 동향"
    description="경쟁사 뉴스와 서비스 변경, 공시를 최신순으로 봅니다. 제목과 자체 요약만 보여주고 원문은 제목 링크로 연결합니다."
  />

  <FilterBar label="동향 필터" :result-count="items.data.value ? filtered.length : undefined">
    <label>
      기업
      <select v-model="company">
        <option value="">전체</option>
        <option v-for="c in companies.data.value ?? []" :key="c.id" :value="c.id">{{ c.name }}</option>
      </select>
    </label>
    <label>
      분류
      <select v-model="category">
        <option value="">전체</option>
        <option v-for="(label, key) in CATEGORY_LABEL" :key="key" :value="key">{{ label }}</option>
      </select>
    </label>
    <label>
      시작일
      <input v-model="from" type="date" :max="to || undefined" />
    </label>
    <label>
      종료일
      <input v-model="to" type="date" :min="from || undefined" />
    </label>
    <label>
      검색
      <input v-model="query" type="search" placeholder="제목·요약" />
    </label>
    <template #actions>
      <Button variant="ghost" :disabled="!isFiltered" @click="reset">필터 초기화</Button>
    </template>
  </FilterBar>
  <p v-if="rangeInvalid" class="range-warn" role="alert">시작일이 종료일보다 늦어 결과가 없습니다.</p>

  <StateMessage
    :loading="items.loading.value"
    :error="items.error.value"
    :empty="!!items.data.value && items.data.value.length === 0"
  />

  <template v-if="items.data.value?.length">
    <EmptyState
      v-if="filtered.length === 0"
      title="조건에 맞는 항목이 없습니다."
      description="기업·분류·기간·검색어를 바꾸거나 필터를 초기화해 보세요."
    >
      <Button variant="secondary" @click="reset">필터 초기화</Button>
    </EmptyState>
    <template v-else>
      <p class="notice">요약은 자체 요약이며, 원문은 제목 링크에서 확인하세요. 페이지당 {{ PAGE_SIZE }}건.</p>
      <NewsList :items="visible" :name-of="nameOf" />
      <Pagination v-model:page="page" :page-count="pageCount" />
    </template>
  </template>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.notice {
  margin: 0 0 $space-3;
  font-size: $font-size-small;
  color: $color-text-muted;
}

.range-warn {
  margin: 0 0 $space-3;
  font-size: $font-size-small;
  color: $color-warn-text;
}
</style>
