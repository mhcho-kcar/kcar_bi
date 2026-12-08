<script setup lang="ts">
import AppIcon, { type IconName } from '@/components/AppIcon.vue'

withDefaults(
  defineProps<{
    variant?: 'primary' | 'secondary' | 'ghost' | 'danger'
    size?: 'sm' | 'md' | 'lg'
    loading?: boolean
    disabled?: boolean
    iconLeft?: IconName
    type?: 'button' | 'submit' | 'reset'
  }>(),
  { variant: 'primary', size: 'md', loading: false, disabled: false, iconLeft: undefined, type: 'button' },
)
</script>

<template>
  <button
    class="btn"
    :class="[`is-${variant}`, `is-${size}`, { 'is-loading': loading }]"
    :type="type"
    :disabled="disabled || loading"
    :aria-busy="loading || undefined"
  >
    <span v-if="loading" class="spinner" aria-hidden="true" />
    <AppIcon v-else-if="iconLeft" :name="iconLeft" :size="16" />
    <slot />
  </button>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: $space-2;
  height: $control-height-md;
  padding: 0 $space-4;
  border: 1px solid transparent;
  border-radius: $radius-md;
  font-size: $font-size-body;
  line-height: $line-height-body;
  font-weight: $font-weight-semibold;
  cursor: pointer;
  transition: background-color $duration-fast $easing-standard, border-color $duration-fast $easing-standard;

  &.is-sm { height: $control-height-sm; padding: 0 $space-3; }
  &.is-lg { height: $control-height-lg; }

  &.is-primary {
    background: $color-action-primary;
    color: $color-text-on-primary;
    &:hover:not(:disabled) { background: $color-action-primary-hover; }
    &:active:not(:disabled) { background: $color-action-primary-active; }
  }

  &.is-secondary {
    background: $color-bg-surface;
    border-color: $color-border-strong;
    color: $color-text-default;
    &:hover:not(:disabled) { background: $color-action-primary-subtle; }
  }

  &.is-ghost {
    background: transparent;
    color: $color-text-link;
    &:hover:not(:disabled) { background: $color-action-primary-subtle; }
  }

  &.is-danger {
    background: $color-danger-solid;
    color: $color-text-on-primary;
    &:hover:not(:disabled) { background: $color-danger-text; }
  }

  &:disabled {
    cursor: not-allowed;
    background: $color-bg-subtle;
    border-color: $color-border-default;
    color: $color-text-disabled;
  }

  // 로딩 중에는 라벨을 유지하고 클릭만 막는다
  &.is-loading { cursor: progress; }
}

.spinner {
  width: 14px;
  height: 14px;
  border: 2px solid currentColor;
  border-right-color: transparent;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
