<script setup lang="ts">
withDefaults(
  defineProps<{ as?: string; interactive?: boolean; dense?: boolean; selected?: boolean }>(),
  { as: 'section', interactive: false, dense: false, selected: false },
)
</script>

<template>
  <component :is="as" class="base-card" :class="{ 'is-interactive': interactive, 'is-dense': dense, 'is-selected': selected }">
    <header v-if="$slots.header" class="card-header"><slot name="header" /></header>
    <div class="card-body"><slot /></div>
    <footer v-if="$slots.footer" class="card-footer"><slot name="footer" /></footer>
  </component>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.base-card {
  background: $color-bg-surface;
  border: 1px solid $color-border-default;
  border-radius: $radius-md;
  padding: $space-4;

  &.is-dense { padding: $space-3; }
  &.is-selected { background: $color-bg-selected; }
  &.is-interactive:hover { box-shadow: $shadow-sm; }
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: $space-3;
  margin-bottom: $space-3;
  font-size: $font-size-h3;
  line-height: $line-height-h3;
  font-weight: $font-weight-h3;
}

.card-footer {
  margin-top: $space-3;
  padding-top: $space-3;
  border-top: 1px solid $color-border-default;
  font-size: $font-size-caption;
  color: $color-text-muted;
}
</style>
