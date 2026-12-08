<script setup lang="ts">
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
</script>

<template>
  <PageHeader title="경쟁사 매물 분석" description="매물 수·가격 변화를 봅니다." />
  <div class="card">
    <EmptyState title="매물 분석은 준비 중입니다." description="경쟁사 사이트 약관·robots.txt 확인 후 구현합니다(§6, Phase 2). 확인 전에는 매물 데이터를 수집하지 않으며, 등록 매물 수·노출 종료는 판매량으로 해석하지 않습니다." />
  </div>
</template>
