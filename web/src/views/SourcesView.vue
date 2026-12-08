<script setup lang="ts">
import PageHeader from '@/components/PageHeader.vue'
import SourcesPanel from '@/components/sources/SourcesPanel.vue'
</script>

<template>
  <PageHeader title="데이터 소스 관리" description="소스 상태와 약관 확인 현황을 봅니다(읽기 전용)." />
  <SourcesPanel />
</template>
