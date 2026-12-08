<script setup lang="ts">
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
</script>

<template>
  <PageHeader title="데이터 소스 관리" description="소스 상태와 약관 확인 현황을 봅니다." />
  <div class="card">
    <EmptyState title="데이터 소스 관리는 준비 중입니다." description="소스 레지스트리(sources.json)와 GET /api/sources 응답이 선행되어야 합니다(§6·§7 WP-B0/D1). 확인되지 않은 소스는 '자동 수집 안 함'으로 표시할 예정입니다." />
  </div>
</template>
