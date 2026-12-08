<script setup lang="ts">
import NatureBadge from '@/components/NatureBadge.vue'
import SourceLink from '@/components/SourceLink.vue'
import type { SourceLine } from '@/utils/sources'

defineProps<{ title: string; desc?: string; sources: SourceLine[] }>()
</script>

<template>
  <section class="card chart-section">
    <h2>{{ title }}</h2>
    <p v-if="desc" class="desc">{{ desc }}</p>
    <slot />
    <div v-if="sources.length" class="sources">
      <strong>출처·기준일</strong>
      <ul>
        <li v-for="(s, i) in sources" :key="i">
          <SourceLink :source="s.source" /> · 기준일 {{ s.asOf }} <NatureBadge :nature="s.nature" />
        </li>
      </ul>
    </div>
  </section>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.chart-section {
  margin-bottom: $space-4;

  h2 {
    margin: 0 0 $space-1;
    font-size: $font-size-h2;
  }

  .desc {
    margin: 0 0 $space-3;
    color: $color-text-muted;
    font-size: $font-size-small;
  }
}

.sources {
  margin-top: $space-3;
  padding-top: $space-3;
  border-top: 1px solid $color-border-default;
  font-size: $font-size-caption;
  color: $color-text-muted;

  ul {
    margin: $space-1 0 0;
    padding-left: $space-5;
  }
}
</style>
