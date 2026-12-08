<script setup lang="ts">
import { ref } from 'vue'
import AppIcon, { type IconName } from '@/components/AppIcon.vue'

withDefaults(
  defineProps<{
    tone?: 'info' | 'warn' | 'danger' | 'success'
    title?: string
    dismissible?: boolean
    placement?: 'page' | 'inline'
  }>(),
  { tone: 'info', title: undefined, dismissible: false, placement: 'inline' },
)

const ICON: Record<string, IconName> = { info: 'info', warn: 'alert', danger: 'alert', success: 'check' }
const dismissed = ref(false)
</script>

<template>
  <div
    v-if="!dismissed"
    class="banner"
    :class="[`is-${tone}`, `is-${placement}`]"
    :role="tone === 'danger' ? 'alert' : 'note'"
  >
    <AppIcon :name="ICON[tone]" :size="16" class="banner-icon" />
    <div class="banner-body">
      <strong v-if="title" class="banner-title">{{ title }}</strong>
      <slot />
    </div>
    <button v-if="dismissible" type="button" class="banner-close" aria-label="닫기" @click="dismissed = true">
      <AppIcon name="x" :size="14" />
    </button>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.banner {
  display: flex;
  align-items: flex-start;
  gap: $space-2;
  padding: $space-2 $space-4;
  font-size: $font-size-small;
  line-height: $line-height-small;
  border: 1px solid transparent;

  &.is-inline { border-radius: $radius-md; }
  &.is-page { border-width: 0 0 1px; }

  @each $tone in (info, warn, danger, success) {
    &.is-#{$tone} {
      @if $tone == info {
        background: $color-info-bg; border-color: $color-info-border; color: $color-info-text;
      } @else if $tone == warn {
        background: $color-warn-bg; border-color: $color-warn-border; color: $color-warn-text;
      } @else if $tone == danger {
        background: $color-danger-bg; border-color: $color-danger-border; color: $color-danger-text;
      } @else {
        background: $color-success-bg; border-color: $color-success-border; color: $color-success-text;
      }
    }
  }
}

.banner-icon { margin-top: 2px; }
.banner-body { flex: 1; min-width: 0; }
.banner-title { margin-right: $space-2; }

.banner-close {
  flex: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: $control-height-sm;
  height: $control-height-sm;
  margin: (-$space-1) (-$space-2) (-$space-1) 0;
  border: 0;
  border-radius: $radius-sm;
  background: transparent;
  color: inherit;
  cursor: pointer;
}
</style>
