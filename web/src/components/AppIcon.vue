<script setup lang="ts">
// 라이브러리 없이 쓰는 24x24 선(stroke) 아이콘. 장식용이므로 항상 aria-hidden.
export type IconName =
  | 'home' | 'chart' | 'market' | 'car' | 'globe' | 'layers' | 'layout' | 'message' | 'news' | 'bulb'
  | 'file' | 'database' | 'cog' | 'palette' | 'menu' | 'chevron-left' | 'chevron-right' | 'check'
  | 'question' | 'pause' | 'ban' | 'alert' | 'info' | 'x' | 'eye' | 'doc' | 'tilde' | 'arrow-up'
  | 'arrow-down' | 'search' | 'clock'

const PATHS: Record<IconName, string> = {
  home: 'M3 11l9-8 9 8M5 10v10h5v-6h4v6h5V10',
  chart: 'M4 20V10M10 20V4M16 20v-7M22 20H2',
  market: 'M3 17l6-6 4 4 8-8M15 7h6v6',
  car: 'M4 16v-4l2-5h12l2 5v4M4 16h16M4 16v2M20 16v2M7.5 13.5h.01M16.5 13.5h.01',
  globe: 'M12 3a9 9 0 100 18 9 9 0 000-18zM3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18',
  layers: 'M12 3l9 5-9 5-9-5 9-5zM3 13l9 5 9-5',
  layout: 'M4 4h16v16H4zM4 9h16M9 9v11',
  message: 'M4 5h16v11H9l-5 4V5z',
  news: 'M5 4h12v16H5zM17 8h3v10a2 2 0 01-2 2M8 8h6M8 12h6M8 16h4',
  bulb: 'M9 18h6M10 21h4M12 3a6 6 0 00-4 10.5c.7.7 1 1.5 1 2.5h6c0-1 .3-1.8 1-2.5A6 6 0 0012 3z',
  file: 'M6 3h8l4 4v14H6zM14 3v4h4M9 13h6M9 17h6',
  database: 'M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3zM4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3',
  cog: 'M12 9a3 3 0 100 6 3 3 0 000-6zM19 12l2-1-2-4-2 .6a7 7 0 00-1.6-.9L15 5h-4l-.4 1.7a7 7 0 00-1.6.9L7 7.0 5 11l2 1a7 7 0 000 2l-2 1 2 4 2-.6c.5.4 1 .7 1.6.9L11 21h4l.4-1.7c.6-.2 1.1-.5 1.6-.9l2 .6 2-4-2-1a7 7 0 000-2z',
  palette: 'M12 3a9 9 0 100 18c1.5 0 2-1 1.5-2s0-2 1.5-2h2a3 3 0 003-3 9 9 0 00-8-11zM7.5 11h.01M10 7.5h.01M14.5 7.5h.01',
  menu: 'M4 6h16M4 12h16M4 18h16',
  'chevron-left': 'M15 5l-7 7 7 7',
  'chevron-right': 'M9 5l7 7-7 7',
  check: 'M5 12l5 5 9-10',
  question: 'M9 9a3 3 0 115 2c-1 .8-2 1.3-2 3M12 17.5h.01',
  pause: 'M8 5v14M16 5v14',
  ban: 'M12 3a9 9 0 100 18 9 9 0 000-18zM5.6 5.6l12.8 12.8',
  alert: 'M12 4l9 16H3L12 4zM12 10v4M12 17h.01',
  info: 'M12 3a9 9 0 100 18 9 9 0 000-18zM12 11v6M12 7.5h.01',
  x: 'M6 6l12 12M18 6L6 18',
  eye: 'M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12zM12 9a3 3 0 100 6 3 3 0 000-6z',
  doc: 'M6 3h8l4 4v14H6zM14 3v4h4',
  tilde: 'M4 14c2-5 4-5 8-2s6 3 8-2',
  'arrow-up': 'M12 19V5M6 11l6-6 6 6',
  'arrow-down': 'M12 5v14M6 13l6 6 6-6',
  search: 'M11 4a7 7 0 100 14 7 7 0 000-14zM16 16l5 5',
  clock: 'M12 3a9 9 0 100 18 9 9 0 000-18zM12 7v5l3 2',
}

withDefaults(defineProps<{ name: IconName; size?: number }>(), { size: 16 })
</script>

<template>
  <svg
    class="app-icon"
    :width="size"
    :height="size"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="2"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
    focusable="false"
  >
    <path :d="PATHS[name]" />
  </svg>
</template>

<style scoped lang="scss">
.app-icon {
  flex: none;
}
</style>
