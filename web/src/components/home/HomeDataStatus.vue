<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import type { Observation, SourceEntry } from '@/types/api'
import { countDataStatus, countSources } from './homeSummary'

const props = defineProps<{ observations: Observation[]; sources: SourceEntry[] }>()
const data = computed(() => countDataStatus(props.observations))
const src = computed(() => countSources(props.sources))
</script>

<template>
  <dl class="status">
    <div><dt>[확인 필요] 메모가 붙은 값</dt><dd>{{ data.needsCheck }}건</dd></div>
    <div><dt>미공개(값 없음)</dt><dd>{{ data.undisclosed }}건</dd></div>
    <div><dt>샘플 값</dt><dd>{{ data.sample }}건</dd></div>
    <div><dt>검증된 소스 / 전체</dt><dd>{{ src.verified }} / {{ src.total }}</dd></div>
    <div><dt>자동 수집 가능 소스</dt><dd>{{ src.autoCollect }}개</dd></div>
  </dl>
  <p class="hint">입력된 값 {{ data.total }}건 기준의 단순 개수입니다. <RouterLink to="/sources">자세히</RouterLink></p>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.status {
  margin: 0;
  div {
    display: flex;
    justify-content: space-between;
    gap: $space-3;
    padding: $space-2 0;
    border-bottom: 1px solid $color-border-default;
  }
  dt { color: $color-text-muted; }
  dd { margin: 0; font-weight: $font-weight-semibold; @include tabular-nums; }
}
.hint {
  margin: $space-2 0 0;
  font-size: $font-size-caption;
  color: $color-text-muted;
}
</style>
