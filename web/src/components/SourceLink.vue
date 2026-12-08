<script setup lang="ts">
import { computed } from 'vue'
import type { Source } from '@/types/api'

const props = defineProps<{ source: Source }>()

// http/https 링크만 허용한다
const safeUrl = computed(() => (props.source.url && /^https?:\/\//.test(props.source.url) ? props.source.url : null))
</script>

<template>
  <a v-if="safeUrl" :href="safeUrl" target="_blank" rel="noopener noreferrer">{{ source.name }}</a>
  <span v-else>{{ source.name }}</span>
</template>
