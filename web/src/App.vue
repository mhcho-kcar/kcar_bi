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
@use '@/styles/variables' as *;

.app-header {
  background: $color-surface;
  border-bottom: 1px solid $color-border;

  .inner {
    display: flex;
    align-items: center;
    gap: 32px;
    max-width: $content-width;
    margin: 0 auto;
    padding: 0 $gap;
    height: 56px;
  }

  .brand {
    font-size: 16px;
  }

  nav {
    display: flex;
    gap: 20px;

    a {
      color: $color-muted;
      text-decoration: none;
      padding: 18px 0;
      border-bottom: 2px solid transparent;

      &.router-link-active {
        color: $color-text;
        border-bottom-color: $color-primary;
        font-weight: 600;
      }
    }
  }
}

.app-main {
  max-width: $content-width;
  margin: 0 auto;
  padding: 24px $gap 48px;
}
</style>
