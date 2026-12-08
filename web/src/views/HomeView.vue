<script setup lang="ts">
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
</script>

<template>
  <PageHeader title="종합 대시보드" description="오늘 봐야 할 변화를 한 화면에서 봅니다." />
  <div class="card">
    <EmptyState title="종합 대시보드는 아직 구현 전입니다." description="실적·시장·동향 화면의 지표와 뉴스를 요약 카드로 연결하는 화면입니다(§6, Phase 1). 요약할 지표·타임라인 API 응답을 그대로 쓰며, 데이터가 없는 카드는 '미공개'로 표시합니다." />
  </div>
</template>
