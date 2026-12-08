<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import AppIcon from '@/components/AppIcon.vue'
import NatureBadge from '@/components/NatureBadge.vue'
import SourceLink from '@/components/SourceLink.vue'
import type { DataNature, Source } from '@/types/api'
import { COMPANY_COLORS } from '@/utils/colors'

const props = withDefaults(
  defineProps<{
    label: string
    value: number | null
    unit?: string
    /** undefined = 증감 표시 안 함, null = 계산 불가(서버가 null 로 준 경우) */
    delta?: number | null
    deltaLabel?: string
    /** 증감이 null 일 때 사유 */
    deltaNote?: string
    /** 수치 데이터면 출처·기준일·성격을 함께 준다. 레지스트리 개수 같은 집계 카드는 생략 가능 */
    source?: Source
    asOf?: string
    nature?: DataNature | 'observed'
    to?: string
    tone?: 'neutral' | 'success' | 'warn' | 'danger'
    company?: string
    loading?: boolean
  }>(),
  { unit: '', delta: undefined, deltaLabel: undefined, deltaNote: undefined, source: undefined, asOf: undefined, nature: undefined, to: undefined, tone: 'neutral', company: undefined, loading: false },
)

const accent = computed(() => (props.company ? COMPANY_COLORS[props.company] : undefined))
const showDelta = computed(() => props.delta !== undefined)
const deltaText = computed(() => {
  if (props.delta === null || props.delta === undefined) return '계산 불가'
  return `${props.delta > 0 ? '+' : ''}${props.delta.toLocaleString('ko-KR')}%`
})
</script>

<template>
  <article class="stat-card" :class="[`tone-${tone}`, { 'has-accent': accent }]" :style="accent ? { '--accent': accent } : undefined" :aria-busy="loading || undefined">
    <template v-if="loading">
      <span class="sr-only">불러오는 중…</span>
      <div class="skeleton wide" aria-hidden="true" />
      <div class="skeleton" aria-hidden="true" />
    </template>
    <template v-else>
      <div class="label">{{ label }}</div>
      <div class="value-row">
        <span v-if="value !== null" class="value num">{{ value.toLocaleString('ko-KR') }}</span>
        <span v-else class="value is-muted">미공개</span>
        <span v-if="value !== null && unit" class="unit">{{ unit }}</span>
      </div>
      <div v-if="showDelta" class="delta">
        <template v-if="delta !== null && delta !== undefined">
          <AppIcon :name="delta >= 0 ? 'arrow-up' : 'arrow-down'" :size="12" />
          <span class="num">{{ deltaText }}</span>
        </template>
        <span v-else>계산 불가<template v-if="deltaNote"> · {{ deltaNote }}</template></span>
        <span v-if="deltaLabel" class="delta-label">{{ deltaLabel }}</span>
      </div>
      <div v-if="source && asOf && nature" class="meta">
        <NatureBadge :nature="nature" />
        <span>기준일 <time :datetime="asOf">{{ asOf }}</time></span>
        <span>출처: <SourceLink :source="source" /></span>
      </div>
      <RouterLink v-if="to" class="more" :to="to">자세히 보기</RouterLink>
    </template>
  </article>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.stat-card {
  display: flex;
  flex-direction: column;
  gap: $space-1;
  min-width: 200px;
  padding: $space-4;
  background: $color-bg-surface;
  border: 1px solid $color-border-default;
  border-radius: $radius-md;

  &.has-accent { border-left: 4px solid var(--accent); }
}

.label {
  font-size: $font-size-small;
  line-height: $line-height-small;
  color: $color-text-muted;
}

.value-row { display: flex; align-items: baseline; gap: $space-1; }

.value {
  @include tabular-nums;
  font-size: $font-size-number-lg;
  line-height: $line-height-number-lg;
  font-weight: $font-weight-number-lg;
  &.is-muted { font-size: $font-size-h2; font-weight: $font-weight-regular; color: $color-text-muted; }
}

.unit { color: $color-text-muted; }

.delta {
  display: flex;
  align-items: center;
  gap: $space-1;
  font-size: $font-size-small;
  color: $color-text-muted;
  .tone-success & { color: $color-success-text; }
  .tone-warn & { color: $color-warn-text; }
  .tone-danger & { color: $color-danger-text; }
}
.delta-label { color: $color-text-muted; }

.meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: $space-1 $space-2;
  font-size: $font-size-caption;
  line-height: $line-height-caption;
  color: $color-text-muted;
}

.more { font-size: $font-size-small; }

.skeleton {
  height: $space-5;
  width: 60%;
  border-radius: $radius-sm;
  background: $color-bg-subtle;
  &.wide { width: 90%; height: $space-8; }
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
}
</style>
