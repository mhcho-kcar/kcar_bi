<script setup lang="ts">
withDefaults(defineProps<{ rows?: number }>(), { rows: 3 })
</script>

<template>
  <div class="loading state-msg" role="status" aria-busy="true">
    <span class="sr-only">불러오는 중…</span>
    <div v-for="n in rows" :key="n" class="skeleton" aria-hidden="true" />
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.loading {
  display: flex;
  flex-direction: column;
  gap: $space-2;
  padding: $space-4;
}

.skeleton {
  height: $space-5;
  border-radius: $radius-sm;
  background: linear-gradient(90deg, $color-bg-subtle 25%, $color-border-default 50%, $color-bg-subtle 75%);
  background-size: 200% 100%;
  animation: shimmer 1.2s linear infinite;

  &:last-child { width: 60%; }
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
}

@keyframes shimmer {
  from { background-position: 200% 0; }
  to { background-position: -200% 0; }
}

@media (prefers-reduced-motion: reduce) {
  .skeleton { animation: none; }
}
</style>
