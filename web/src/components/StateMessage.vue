<script setup lang="ts">
import EmptyState from '@/components/EmptyState.vue'
import ErrorState from '@/components/ErrorState.vue'
import LoadingState from '@/components/LoadingState.vue'

defineProps<{ loading: boolean; error: string | null; empty?: boolean }>()
</script>

<template>
  <LoadingState v-if="loading" />
  <ErrorState v-else-if="error" :detail="error" />
  <EmptyState v-else-if="empty" />
</template>
