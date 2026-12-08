<script setup lang="ts">
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
</script>

<template>
  <PageHeader title="경쟁사 서비스 분석" description="기업별 기능 지원 여부와 변경 이력을 비교합니다." />
  <div class="card">
    <EmptyState title="서비스 분석은 준비 중입니다." description="기업×기능 데이터 구조(feature)와 서비스 페이지 수집(약관·robots 확인 후)이 선행되어야 합니다(§6, Phase 2)." />
  </div>
</template>
