<script setup lang="ts">
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
</script>

<template>
  <PageHeader title="자동화 관리" description="수집 실행 이력과 오류를 봅니다." />
  <div class="card">
    <EmptyState title="자동화 관리는 준비 중입니다." description="수집 실행(run) 이력과 GET /api/runs 응답이 선행되어야 합니다(§6, Phase 2). 재실행은 안내만 제공합니다." />
  </div>
</template>
