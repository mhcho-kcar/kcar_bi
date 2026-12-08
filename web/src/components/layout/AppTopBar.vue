<script setup lang="ts">
import AppIcon from '@/components/AppIcon.vue'

defineProps<{ title: string; collapsed: boolean; menuOpen: boolean }>()
defineEmits<{ toggleSidebar: []; toggleMenu: [] }>()
</script>

<template>
  <header class="topbar">
    <button
      type="button"
      class="icon-btn only-narrow"
      aria-label="메뉴 열기"
      aria-controls="app-sidebar"
      :aria-expanded="menuOpen"
      @click="$emit('toggleMenu')"
    >
      <AppIcon name="menu" :size="20" />
    </button>
    <button
      type="button"
      class="icon-btn only-wide"
      :aria-label="collapsed ? '사이드바 펼치기' : '사이드바 접기'"
      :aria-expanded="!collapsed"
      @click="$emit('toggleSidebar')"
    >
      <AppIcon :name="collapsed ? 'chevron-right' : 'chevron-left'" :size="20" />
    </button>
    <span class="topbar-title">{{ title }}</span>
  </header>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.topbar {
  position: sticky;
  top: 0;
  z-index: $z-sticky;
  display: flex;
  align-items: center;
  gap: $space-3;
  height: $header-height;
  padding: 0 $space-4;
  background: $color-bg-surface;
  border-bottom: 1px solid $color-border-default;
}

.icon-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: $control-height-md;
  height: $control-height-md;
  border: 0;
  border-radius: $radius-md;
  background: transparent;
  cursor: pointer;

  &:hover { background: $color-bg-page; }
}

.only-wide { display: none; }

@include up($breakpoint-lg) {
  .only-narrow { display: none; }
  .only-wide { display: inline-flex; }
}

.topbar-title {
  font-weight: $font-weight-semibold;
  color: $color-text-muted;
}
</style>
