<script setup lang="ts">
import { computed } from 'vue'
import NatureBadge from '@/components/NatureBadge.vue'
import SourceLink from '@/components/SourceLink.vue'
import type { DataNature, Source } from '@/types/api'

export type DataCellState = 'value' | 'undisclosed' | 'needs-check' | 'not-computable' | 'loading' | 'error'

const props = withDefaults(
  defineProps<{
    value: number | null
    unit?: string
    source: Source
    asOf: string
    nature: DataNature | 'observed'
    note?: string
    state?: DataCellState
    variant?: 'full' | 'compact' | 'inline'
  }>(),
  { unit: '', note: undefined, state: undefined, variant: 'full' },
)

// state 를 지정하지 않으면 value 로 결정한다. null 은 절대 0 이나 빈칸으로 바꾸지 않는다.
const effectiveState = computed<DataCellState>(() => props.state ?? (props.value === null ? 'undisclosed' : 'value'))
const hasValue = computed(() => props.value !== null && ['value', 'needs-check'].includes(effectiveState.value))
const placeholder = computed(() => (effectiveState.value === 'not-computable' ? '계산 불가' : '미공개'))
const formatted = computed(() => (props.value === null ? '' : props.value.toLocaleString('ko-KR')))
const sourceText = computed(() => `출처: ${props.source.name}, 기준일 ${props.asOf}`)
</script>

<template>
  <div v-if="effectiveState === 'loading'" class="data-cell is-loading" role="status" aria-busy="true">
    <span class="sr-only">불러오는 중…</span>
    <span class="skeleton" aria-hidden="true" />
  </div>
  <div v-else-if="effectiveState === 'error'" class="data-cell is-error" role="alert">값을 불러오지 못했습니다.</div>

  <span v-else-if="variant === 'inline'" class="data-cell is-inline">
    <span v-if="hasValue" class="value">{{ formatted }}<template v-if="unit"> {{ unit }}</template></span>
    <span v-else class="value is-muted">{{ placeholder }}</span>
    <template v-if="effectiveState === 'needs-check'"> <span class="check-tag">[확인 필요]</span></template>
    <span class="meta"> ({{ source.name }}, 기준일 {{ asOf }})</span>
  </span>

  <div v-else-if="variant === 'compact'" class="data-cell is-compact" :title="sourceText">
    <span v-if="hasValue" class="value">{{ formatted }}<span v-if="unit" class="unit"> {{ unit }}</span></span>
    <span v-else class="value is-muted">{{ placeholder }}</span>
    <span v-if="effectiveState === 'needs-check'" class="check-tag">[확인 필요]</span>
    <NatureBadge :nature="nature" />
    <span class="sr-only">{{ sourceText }}</span>
  </div>

  <div v-else class="data-cell is-full">
    <div class="value-row">
      <span v-if="hasValue" class="value">{{ formatted }}<span v-if="unit" class="unit"> {{ unit }}</span></span>
      <span v-else class="value is-muted">{{ placeholder }}</span>
      <span v-if="effectiveState === 'needs-check'" class="check-tag">[확인 필요]</span>
    </div>
    <div class="meta">
      <NatureBadge :nature="nature" />
      <span>기준일 <time :datetime="asOf">{{ asOf }}</time></span>
    </div>
    <div class="meta">출처: <SourceLink :source="source" /></div>
    <div v-if="note" class="note">{{ note }}</div>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.data-cell.is-full {
  display: flex;
  flex-direction: column;
  gap: $space-1;
}

.data-cell.is-compact {
  display: inline-flex;
  align-items: center;
  gap: $space-2;
}

.value {
  @include tabular-nums;
  font-weight: $font-weight-semibold;
  &.is-muted {
    font-weight: $font-weight-regular;
    color: $color-text-muted;
  }
}

.unit {
  font-weight: $font-weight-regular;
  color: $color-text-muted;
}

.meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: $space-2;
  font-size: $font-size-caption;
  line-height: $line-height-caption;
  color: $color-text-muted;
}

.is-inline .meta { font-size: inherit; color: $color-text-muted; }

.note {
  font-size: $font-size-caption;
  line-height: $line-height-caption;
  color: $color-warn-text;
}

.check-tag {
  padding: 0 $space-1;
  border: 1px dashed $color-warn-border;
  border-radius: $radius-sm;
  background: $color-warn-bg;
  color: $color-warn-text;
  font-size: $font-size-caption;
}

.is-error { color: $color-text-danger; }

.skeleton {
  display: block;
  width: 96px;
  height: $space-5;
  border-radius: $radius-sm;
  background: $color-bg-subtle;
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
