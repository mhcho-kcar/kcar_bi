<script setup lang="ts">
defineProps<{ names: string[]; label?: string }>()
</script>

<template>
  <p v-if="names.length" class="missing">
    {{ label ?? '값이 없어 그리지 않은 기업' }}: {{ names.join(', ') }} (미공개이거나 아직 수집하지 못한 값이며 0이 아닙니다)
  </p>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.missing {
  margin: 8px 0 0;
  font-size: 12px;
  color: $color-warn-text;
}
</style>
