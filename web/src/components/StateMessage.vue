<script setup lang="ts">
defineProps<{ loading: boolean; error: string | null; empty?: boolean }>()
</script>

<template>
  <div v-if="loading" class="state-msg">불러오는 중…</div>
  <div v-else-if="error" class="state-msg is-error">
    데이터를 불러오지 못했습니다. 백엔드 서버가 실행 중인지 확인하세요. ({{ error }})
  </div>
  <div v-else-if="empty" class="state-msg">표시할 데이터가 없습니다.</div>
</template>
