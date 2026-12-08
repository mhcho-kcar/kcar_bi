<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { RouterView, useRoute } from 'vue-router'
import SampleBanner from '@/components/SampleBanner.vue'
import AppSidebar from '@/components/layout/AppSidebar.vue'
import AppTopBar from '@/components/layout/AppTopBar.vue'

const route = useRoute()
const collapsed = ref(false)
const menuOpen = ref(false)
const title = computed(() => (typeof route.meta.title === 'string' ? route.meta.title : ''))

watch(() => route.path, () => (menuOpen.value = false))

function onKeydown(e: KeyboardEvent) {
  if (e.key === 'Escape') menuOpen.value = false
}
onMounted(() => window.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown))
</script>

<template>
  <a class="skip-link" href="#main">본문으로 건너뛰기</a>
  <div id="app-sidebar">
    <AppSidebar :collapsed="collapsed" :open="menuOpen" @navigate="menuOpen = false" />
  </div>
  <div v-if="menuOpen" class="scrim" aria-hidden="true" @click="menuOpen = false" />
  <div class="shell" :class="{ 'is-collapsed': collapsed }">
    <AppTopBar
      :title="title"
      :collapsed="collapsed"
      :menu-open="menuOpen"
      @toggle-sidebar="collapsed = !collapsed"
      @toggle-menu="menuOpen = !menuOpen"
    />
    <SampleBanner />
    <main id="main" class="app-main" tabindex="-1">
      <RouterView />
    </main>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.skip-link {
  position: absolute;
  left: $space-2;
  top: -100px;
  z-index: $z-tooltip;
  padding: $space-2 $space-3;
  background: $color-bg-surface;
  border-radius: $radius-md;

  &:focus { top: $space-2; }
}

.scrim {
  position: fixed;
  inset: 0;
  z-index: $z-sidebar - 1;
  background: $color-bg-overlay;

  @include up($breakpoint-lg) { display: none; }
}

.shell {
  min-height: 100vh;

  @include up($breakpoint-lg) {
    margin-left: $sidebar-width;
    transition: margin-left $duration-base $easing-standard;

    &.is-collapsed { margin-left: $sidebar-width-collapsed; }
  }
}

.app-main {
  max-width: $content-width;
  margin: 0 auto;
  padding: $space-6 $space-4 $space-12;

  &:focus { outline: none; }
}
</style>
