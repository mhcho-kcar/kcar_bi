<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { api } from '@/api/client'
import { useAsync } from '@/composables/useAsync'
import NewsList from '@/components/NewsList.vue'
import StateMessage from '@/components/StateMessage.vue'
import type { TimelineCategory, TimelineItem } from '@/types/api'

const CATEGORY_LABEL: Record<TimelineCategory, string> = {
  news: '뉴스',
  service_change: '서비스 변경',
  disclosure: '공시',
}

const company = ref('')
const category = ref('')

const companies = useAsync(() => api.companies())
const items = useAsync<TimelineItem[]>(() =>
  api.timeline({ company: company.value || undefined, category: category.value || undefined }),
)

const nameOf = computed(() => {
  const map = new Map((companies.data.value ?? []).map((c) => [c.id, c.name]))
  return (id: string) => map.get(id) ?? id
})

onMounted(async () => {
  await companies.run()
  await items.run()
})
watch([company, category], () => void items.run())
</script>

<template>
  <h1>뉴스·변경 타임라인</h1>
  <p class="page-desc">경쟁사 뉴스와 서비스 변경, 공시를 최신순으로 봅니다. 제목과 자체 요약만 보여주고 원문은 제목 링크로 연결합니다.</p>

  <div class="filters">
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
  </div>

  <StateMessage
    :loading="items.loading.value"
    :error="items.error.value"
    :empty="!!items.data.value && items.data.value.length === 0"
  />

  <template v-if="items.data.value?.length">
    <p class="count">총 {{ items.data.value.length }}건</p>
    <p class="notice">요약은 자체 요약이며, 원문은 제목 링크에서 확인하세요.</p>
    <NewsList :items="items.data.value" :name-of="nameOf" />
  </template>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.filters {
  display: flex;
  gap: $space-4;
  margin-bottom: $space-3;

  label {
    display: inline-flex;
    align-items: center;
    gap: $space-2;
    color: $color-text-muted;
  }
}

.count {
  margin: 0 0 $space-1;
  font-weight: $font-weight-semibold;
}

.notice {
  margin: 0 0 $space-3;
  font-size: $font-size-small;
  color: $color-text-muted;
}
</style>
