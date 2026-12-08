<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { api } from '@/api/client'
import { useAsync } from '@/composables/useAsync'
import NatureBadge from '@/components/NatureBadge.vue'
import SourceLink from '@/components/SourceLink.vue'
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
  <p class="page-desc">경쟁사 소식과 서비스 변경, 공시를 최신순으로 봅니다. 제목과 요약만 보여주고 원문은 출처 링크로 연결합니다.</p>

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

  <ol v-if="items.data.value?.length" class="timeline">
    <li v-for="t in items.data.value" :key="t.id" class="card">
      <div class="head">
        <time>{{ t.date }}</time>
        <span class="tag">{{ nameOf(t.companyId) }}</span>
        <span class="tag is-cat">{{ CATEGORY_LABEL[t.category] }}</span>
        <NatureBadge :nature="t.nature" />
      </div>
      <h2>{{ t.title }}</h2>
      <p>{{ t.summary }}</p>
      <small>출처: <SourceLink :source="t.source" /> · 게시일 {{ t.date }}</small>
    </li>
  </ol>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.filters {
  display: flex;
  gap: $gap;
  margin-bottom: 12px;

  label {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    color: $color-muted;
  }
}

.timeline {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 12px;

  h2 {
    margin: 6px 0 4px;
    font-size: 16px;
  }

  p {
    margin: 0 0 6px;
  }

  small {
    color: $color-muted;
  }
}

.head {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: $color-muted;
}

.tag {
  padding: 1px 8px;
  border-radius: 10px;
  background: #e7f0ff;
  color: $color-primary;

  &.is-cat {
    background: #f1f3f5;
    color: #495057;
  }
}
</style>
