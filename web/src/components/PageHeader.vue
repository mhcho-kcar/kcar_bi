<script setup lang="ts">
defineProps<{ title: string; description?: string; asOf?: string }>()
</script>

<template>
  <header class="page-header">
    <div class="page-header-text">
      <h1>{{ title }}</h1>
      <p v-if="description" class="page-desc">{{ description }}</p>
    </div>
    <div v-if="asOf || $slots.actions" class="page-header-actions">
      <span v-if="asOf" class="as-of">데이터 기준일 <time :datetime="asOf">{{ asOf }}</time></span>
      <slot name="actions" />
    </div>
  </header>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.page-header {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: $space-3 $space-4;
  margin-bottom: $space-4;

  .page-desc { margin-bottom: 0; }
}

.page-header-actions {
  display: flex;
  align-items: center;
  gap: $space-3;
}

.as-of {
  font-size: $font-size-caption;
  color: $color-text-muted;
}
</style>
