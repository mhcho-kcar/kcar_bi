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
@use '@/styles/variables' as *;

.chart-section {
  margin-bottom: $gap;

  h2 {
    margin: 0 0 4px;
    font-size: 17px;
  }

  .desc {
    margin: 0 0 12px;
    color: $color-muted;
    font-size: 13px;
  }
}

.sources {
  margin-top: 12px;
  padding-top: 10px;
  border-top: 1px solid $color-border;
  font-size: 12px;
  color: $color-muted;

  ul {
    margin: 4px 0 0;
    padding-left: 18px;
  }
}
</style>
