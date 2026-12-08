<script setup lang="ts">
import Button from '@/components/Button.vue'

withDefaults(
  defineProps<{ title?: string; detail?: string | null; retryable?: boolean }>(),
  { title: '데이터를 불러오지 못했습니다.', detail: null, retryable: false },
)
defineEmits<{ retry: [] }>()
</script>

<template>
  <div class="state state-msg is-error" role="alert">
    <p class="state-title">
      {{ title }} 백엔드 서버가 실행 중인지 확인하세요.<template v-if="detail"> ({{ detail }})</template>
    </p>
    <div v-if="retryable" class="state-actions">
      <Button variant="secondary" size="sm" @click="$emit('retry')">다시 시도</Button>
    </div>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.state {
  padding: $space-6;
  text-align: center;
}
.state-title {
  margin: 0;
  font-weight: $font-weight-semibold;
  color: $color-text-danger;
}
.state-actions { margin-top: $space-3; }
</style>
