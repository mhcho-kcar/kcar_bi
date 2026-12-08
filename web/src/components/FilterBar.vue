<script setup lang="ts">
withDefaults(defineProps<{ label?: string; resultCount?: number }>(), { label: '필터', resultCount: undefined })
</script>

<template>
  <div class="filter-bar-wrap">
    <div class="filter-bar" role="group" :aria-label="label">
      <div class="filter-fields"><slot /></div>
      <div v-if="$slots.actions" class="filter-actions"><slot name="actions" /></div>
    </div>
    <p v-if="resultCount !== undefined" class="result-count" aria-live="polite">총 <strong>{{ resultCount }}</strong>건</p>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.filter-bar-wrap { margin-bottom: $space-3; }

.filter-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: $space-3 $space-4;
}

.filter-fields {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: $space-4;

  :deep(label) {
    display: inline-flex;
    align-items: center;
    gap: $space-2;
    font-size: $font-size-small;
    color: $color-text-muted;
  }
}

.filter-actions { display: flex; gap: $space-2; }

.result-count {
  margin: $space-2 0 0;
  font-size: $font-size-small;
  color: $color-text-muted;
  strong { color: $color-text-default; font-weight: $font-weight-semibold; }
}
</style>
