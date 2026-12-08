<script setup lang="ts">
import { computed } from 'vue'
import NatureBadge from '@/components/NatureBadge.vue'
import { COMPANY_COLORS } from '@/utils/colors'
import type { TimelineCategory, TimelineItem } from '@/types/api'

const CATEGORY_LABEL: Record<TimelineCategory, string> = {
  news: '뉴스',
  service_change: '서비스 변경',
  disclosure: '공시',
}

const props = defineProps<{ item: TimelineItem; companyName: string }>()

// http/https 링크만 허용한다
const safeUrl = computed(() =>
  props.item.source.url && /^https?:\/\//.test(props.item.source.url) ? props.item.source.url : null,
)
const accent = computed(() => COMPANY_COLORS[props.item.companyId] ?? COMPANY_COLORS.market)
</script>

<template>
  <article class="news-item" :style="{ '--accent': accent }">
    <div class="head">
      <time :datetime="item.date">{{ item.date }}</time>
      <span class="tag is-company">{{ companyName }}</span>
      <span class="tag is-cat">{{ CATEGORY_LABEL[item.category] }}</span>
      <NatureBadge :nature="item.nature" />
    </div>
    <h2>
      <a v-if="safeUrl" :href="safeUrl" target="_blank" rel="noopener noreferrer">{{ item.title }}</a>
      <template v-else>{{ item.title }}</template>
    </h2>
    <p class="summary">{{ item.summary }}</p>
    <small class="meta">출처: {{ item.source.name }} · 게시일 {{ item.date }}</small>
  </article>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.news-item {
  background: $color-surface;
  border: 1px solid $color-border;
  border-left: 4px solid var(--accent);
  border-radius: $radius;
  padding: 14px 16px;
}

.head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: $color-muted;
}

.tag {
  padding: 1px 8px;
  border-radius: 10px;

  &.is-company {
    background: var(--accent);
    color: $color-surface;
  }

  &.is-cat {
    background: $color-bg;
    color: $color-muted;
    border: 1px solid $color-border;
  }
}

h2 {
  margin: 8px 0 4px;
  font-size: 16px;
  line-height: 1.4;

  a {
    color: $color-text;
    text-decoration: none;

    &:hover {
      color: $color-primary;
      text-decoration: underline;
    }
  }
}

.summary {
  margin: 0 0 6px;
  color: $color-text;
}

.meta {
  color: $color-muted;
}
</style>
