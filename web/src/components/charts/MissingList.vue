<script setup lang="ts">
defineProps<{ names: string[]; label?: string }>()
</script>

<template>
  <p v-if="names.length" class="missing">
    {{ label ?? '값이 없어 그리지 않은 기업' }}: {{ names.join(', ') }} (미공개 값이며 0이 아닙니다)
  </p>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.missing {
  margin: $space-2 0 0;
  font-size: $font-size-caption;
  color: $color-warn-text;
}
</style>
