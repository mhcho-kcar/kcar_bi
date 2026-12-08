<script setup lang="ts">
withDefaults(defineProps<{ title?: string; description?: string }>(), { title: '표시할 데이터가 없습니다.', description: undefined })
</script>

<template>
  <div class="state state-msg" role="status">
    <p class="state-title">{{ title }}</p>
    <p v-if="description" class="state-desc">{{ description }}</p>
    <div v-if="$slots.default" class="state-actions"><slot /></div>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.state {
  padding: $space-6;
  text-align: center;
  color: $color-text-muted;
}
.state-title {
  margin: 0;
  font-weight: $font-weight-semibold;
  color: $color-text-default;
}
.state-desc {
  margin: $space-1 auto 0;
  max-width: 560px;
  font-size: $font-size-small;
  line-height: $line-height-small;
}
.state-actions { margin-top: $space-3; }
</style>
