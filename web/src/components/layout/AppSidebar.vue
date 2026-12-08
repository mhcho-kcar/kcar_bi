<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import AppIcon from '@/components/AppIcon.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import { DEV_MENU_ITEM, isMenuActive, MENU_GROUPS, MENU_ITEMS, type MenuItem } from '@/config/menu'

defineProps<{ collapsed: boolean; open: boolean }>()
const emit = defineEmits<{ navigate: [] }>()

const route = useRoute()

const groups = computed(() =>
  MENU_GROUPS.map((g) => ({
    ...g,
    items: [...MENU_ITEMS.filter((m) => m.group === g.id), ...(g.id === 'operations' ? [DEV_MENU_ITEM] : [])],
  })),
)

function ariaCurrent(item: MenuItem): 'page' | undefined {
  return isMenuActive(item, route.path) ? 'page' : undefined
}
</script>

<template>
  <aside class="sidebar" :class="{ 'is-collapsed': collapsed, 'is-open': open }">
    <div class="brand"><strong class="brand-text">케이카 경쟁사 분석</strong></div>
    <nav aria-label="주 메뉴">
      <section v-for="g in groups" :key="g.id" class="group" :aria-labelledby="`menu-group-${g.id}`">
        <h2 :id="`menu-group-${g.id}`" class="group-label">{{ g.label }}</h2>
        <ul>
          <li v-for="item in g.items" :key="item.id">
            <RouterLink
              :to="item.path"
              class="item"
              :class="{ 'is-active': ariaCurrent(item) }"
              :aria-current="ariaCurrent(item)"
              :title="collapsed ? item.label : item.description"
              @click="emit('navigate')"
            >
              <AppIcon :name="item.icon" :size="20" />
              <span class="item-label">{{ item.label }}</span>
              <span v-if="item.id === 'design'" class="dev-tag">개발용</span>
              <StatusBadge
                v-else-if="item.status === 'planned'"
                class="item-badge"
                status="unverified"
                label="준비 중"
              />
              <span v-else-if="item.status === 'partial'" class="item-badge partial">일부</span>
              <span v-else class="sr-only">구현됨</span>
            </RouterLink>
          </li>
        </ul>
      </section>
    </nav>
  </aside>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.sidebar {
  position: fixed;
  inset: 0 auto 0 0;
  z-index: $z-sidebar;
  display: flex;
  flex-direction: column;
  width: $sidebar-width;
  background: $color-bg-surface;
  border-right: 1px solid $color-border-default;
  overflow-y: auto;
  // 태블릿(<lg): 햄버거로 여는 드로어. 닫혀 있으면 포커스도 받지 않는다
  transform: translateX(-100%);
  visibility: hidden;
  transition: transform $duration-base $easing-standard, visibility $duration-base;

  &.is-open {
    transform: none;
    visibility: visible;
    box-shadow: $shadow-lg;
  }

  @include up($breakpoint-lg) {
    transform: none;
    visibility: visible;
    box-shadow: none;
    transition: width $duration-base $easing-standard;

    &.is-collapsed { width: $sidebar-width-collapsed; }
  }
}

.brand {
  display: flex;
  align-items: center;
  height: $header-height;
  padding: 0 $space-4;
  border-bottom: 1px solid $color-border-default;
  font-size: $font-size-h3;
  white-space: nowrap;
}

nav { padding: $space-2 0 $space-4; }
ul { list-style: none; margin: 0; padding: 0; }

.group { margin-top: $space-3; }

.group-label {
  margin: 0;
  padding: $space-1 $space-4;
  font-size: $font-size-caption;
  line-height: $line-height-caption;
  font-weight: $font-weight-regular;
  color: $color-text-muted;
}

.item {
  position: relative;
  display: flex;
  align-items: center;
  gap: $space-3;
  height: $control-height-md;
  padding: 0 $space-3 0 $space-4;
  color: $color-text-default;
  text-decoration: none;
  white-space: nowrap;

  &:hover { background: $color-bg-page; color: $color-text-default; }

  &.is-active {
    background: $color-bg-selected;
    color: $color-primary-700;
    font-weight: $font-weight-semibold;

    &::before {
      content: '';
      position: absolute;
      inset: 0 auto 0 0;
      width: 3px;
      background: $color-action-primary;
    }
  }
}

.item-label { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; }

.item-badge.partial,
.dev-tag {
  padding: 0 $space-2;
  border: 1px solid $color-border-default;
  border-radius: $radius-pill;
  font-size: $font-size-caption;
  line-height: $line-height-caption;
  font-weight: $font-weight-regular;
  color: $color-text-muted;
}

@mixin sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
}

.sr-only { @include sr-only; }

// 접힘(64px): 아이콘만. 라벨·배지는 스크린리더용으로만 남긴다
@include up($breakpoint-lg) {
  .is-collapsed {
    .brand { padding: 0; justify-content: center; }
    .brand-text, .group-label { @include sr-only; }
    .item { padding: 0; justify-content: center; }
    .item-label, .item-badge, .dev-tag { @include sr-only; }
  }
}
</style>
