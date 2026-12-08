<script setup lang="ts">
import type { DataNature } from '@/types/api'
import { NATURE_LABEL } from '@/utils/format'

defineProps<{ nature: DataNature }>()
</script>

<template>
  <span class="badge" :class="`is-${nature}`">{{ NATURE_LABEL[nature] }}</span>
</template>

<style scoped lang="scss">
.badge {
  display: inline-block;
  padding: 1px 8px;
  border-radius: 10px;
  font-size: 12px;
  background: #e9ecef;
  color: #495057;

  &.is-official {
    background: #d3f9d8;
    color: #2b8a3e;
  }

  &.is-sample {
    background: #fff4e5;
    color: #8a4b00;
  }
}
</style>
