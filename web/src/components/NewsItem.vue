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
@use '@/styles/tokens' as *;

.news-item {
  background: $color-bg-surface;
  border: 1px solid $color-border-default;
  border-left: 4px solid var(--accent);
  border-radius: $radius-md;
  padding: $space-3 $space-4;
}

.head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: $space-2;
  font-size: $font-size-caption;
  color: $color-text-muted;
}

.tag {
  padding: 1px $space-2;
  border-radius: $radius-pill;

  &.is-company {
    background: var(--accent);
    color: $color-text-on-company;
  }

  &.is-cat {
    background: $color-bg-page;
    color: $color-text-muted;
    border: 1px solid $color-border-default;
  }
}

h2 {
  margin: $space-2 0 $space-1;
  font-size: $font-size-h3;
  line-height: $line-height-h3;

  a {
    color: $color-text-default;
    text-decoration: none;

    &:hover {
      color: $color-text-link;
      text-decoration: underline;
    }
  }
}

.summary {
  margin: 0 0 $space-2;
  color: $color-text-default;
}

.meta {
  color: $color-text-muted;
}
</style>
