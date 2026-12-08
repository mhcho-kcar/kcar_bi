<script setup lang="ts">
import { onMounted } from 'vue'
import { api } from '@/api/client'
import Banner from '@/components/Banner.vue'
import Card from '@/components/Card.vue'
import ErrorState from '@/components/ErrorState.vue'
import LoadingState from '@/components/LoadingState.vue'
import PageHeader from '@/components/PageHeader.vue'
import AutomationReference from '@/components/automation/AutomationReference.vue'
import RunHistory from '@/components/automation/RunHistory.vue'
import { useAsync } from '@/composables/useAsync'
import type { RunEntry } from '@/types/api'

const runs = useAsync<RunEntry[]>(() => api.runs())
onMounted(runs.run)
</script>

<template>
  <PageHeader title="자동화 관리" description="수집 실행 이력과 오류를 봅니다. 읽기 전용이며 실행·재실행 기능은 없습니다." />
  <Banner tone="info" title="현재 운영 방식">
    현재 데이터 수집은 자동 스케줄러가 아니라 Claude Code 의 data 에이전트가 세션에서 수동으로 수행하며, 결과는 server/data/*.json 에 반영됩니다. 자동 스케줄링(cron)은 Phase 2 이후 [옵션]입니다.
  </Banner>
  <div class="stack">
    <Card>
      <template #header>실행 이력</template>
      <LoadingState v-if="runs.loading.value" />
      <ErrorState v-else-if="runs.error.value" :detail="runs.error.value" retryable @retry="runs.run" />
      <RunHistory v-else-if="runs.data.value" :runs="runs.data.value" />
    </Card>
    <AutomationReference />
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.stack { display: flex; flex-direction: column; gap: $space-4; margin-top: $space-4; }
</style>
