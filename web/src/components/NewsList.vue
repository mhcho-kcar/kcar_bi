<script setup lang="ts">
import NewsItem from '@/components/NewsItem.vue'
import type { TimelineItem } from '@/types/api'

defineProps<{ items: TimelineItem[]; nameOf: (companyId: string) => string }>()
</script>

<template>
  <ol class="news-list">
    <li v-for="t in items" :key="t.id">
      <NewsItem :item="t" :company-name="nameOf(t.companyId)" />
    </li>
  </ol>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.news-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: $space-3;
}
</style>
