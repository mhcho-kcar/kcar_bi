<script setup lang="ts">
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
</script>

<template>
  <PageHeader title="트래픽·사용자" description="MAU·검색량 등 공개 지표를 봅니다." />
  <div class="card">
    <EmptyState title="트래픽 분석은 준비 중입니다." description="무료로 공개된 지표(검색 트렌드 등)의 제공 범위를 확인한 뒤 구현합니다(§6, Phase 2). 유료 데이터는 사용하지 않습니다." />
  </div>
</template>
