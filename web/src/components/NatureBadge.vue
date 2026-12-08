<script setup lang="ts">
import type { DataNature } from '@/types/api'
import { NATURE_LABEL } from '@/utils/format'

defineProps<{ nature: DataNature }>()
</script>

<template>
  <span class="badge" :class="`is-${nature}`">{{ NATURE_LABEL[nature] }}</span>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.badge {
  display: inline-block;
  padding: 1px $space-2;
  border: 1px solid $color-nature-observed-border;
  border-radius: $radius-pill;
  font-size: $font-size-caption;
  line-height: $line-height-caption;
  background: $color-nature-observed-bg;
  color: $color-nature-observed-text;

  &.is-official {
    background: $color-nature-official-bg;
    border-color: $color-nature-official-border;
    color: $color-nature-official-text;
  }

  &.is-third_party {
    background: $color-nature-third-party-bg;
    border-color: $color-nature-third-party-border;
    color: $color-nature-third-party-text;
  }

  &.is-estimate {
    background: $color-nature-estimate-bg;
    border-color: $color-nature-estimate-border;
    color: $color-nature-estimate-text;
  }

  // 샘플은 점선 테두리로 '실제 데이터 아님'을 색 외에도 구분한다
  &.is-sample {
    background: $color-nature-sample-bg;
    border-style: dashed;
    border-color: $color-nature-sample-border;
    color: $color-nature-sample-text;
  }
}
</style>
