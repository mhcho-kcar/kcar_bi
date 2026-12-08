<script setup lang="ts">
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
</script>

<template>
  <PageHeader title="보고서·자료실" description="일간·주간·월간 보고서를 열람합니다." />
  <div class="card">
    <EmptyState title="보고서 열람은 준비 중입니다." description="보고서 생성·저장 파이프라인과 reports API가 선행되어야 합니다(§6, Phase 1). 보고서 안의 수치는 표의 값과 출처 링크를 그대로 따릅니다." />
  </div>
</template>
