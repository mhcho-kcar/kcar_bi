<script setup lang="ts">
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
</script>

<template>
  <PageHeader title="AI 기획 제안" description="근거가 연결된 기획 제안 초안을 봅니다." />
  <div class="card">
    <EmptyState title="AI 기획 제안은 준비 중입니다." description="인사이트·VOC·경쟁사 근거 연결이 선행되어야 합니다(§6, Phase 3). KPI는 가설로 표기하며 제안의 상태 변경은 사람만 합니다." />
  </div>
</template>
