<script setup lang="ts">
import { RouterLink, RouterView } from 'vue-router'
import SampleBanner from '@/components/SampleBanner.vue'
</script>

<template>
  <header class="app-header">
    <div class="inner">
      <strong class="brand">케이카 경쟁사 분석</strong>
      <nav>
        <RouterLink to="/compare">기업 비교</RouterLink>
        <RouterLink to="/dashboard">차트 대시보드</RouterLink>
        <RouterLink to="/timeline">뉴스·변경 타임라인</RouterLink>
      </nav>
    </div>
  </header>
  <SampleBanner />
  <main class="app-main">
    <RouterView />
  </main>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.app-header {
  background: $color-bg-surface;
  border-bottom: 1px solid $color-border-default;

  .inner {
    display: flex;
    align-items: center;
    gap: $space-8;
    max-width: $content-width;
    margin: 0 auto;
    padding: 0 $space-4;
    height: $header-height;
  }

  .brand {
    font-size: $font-size-h3;
  }

  nav {
    display: flex;
    gap: $space-5;

    a {
      color: $color-text-muted;
      text-decoration: none;
      padding: 18px 0;
      border-bottom: 2px solid transparent;

      &:hover {
        color: $color-text-default;
      }

      &.router-link-active {
        color: $color-text-default;
        border-bottom-color: $color-action-primary;
        font-weight: $font-weight-semibold;
      }
    }
  }
}

.app-main {
  max-width: $content-width;
  margin: 0 auto;
  padding: $space-6 $space-4 $space-12;
}
</style>
