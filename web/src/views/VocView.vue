<script setup lang="ts">
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
</script>

<template>
  <PageHeader title="고객 VOC" description="공개 리뷰의 불편·만족 분류를 봅니다." />
  <div class="card">
    <EmptyState title="고객 VOC 분석은 준비 중입니다." description="앱 리뷰 수집 경로·약관 확인과 분류 체계(taxonomy) 정의가 선행되어야 합니다(§6, Phase 2). 일부 리뷰를 전체 고객 의견으로 일반화하지 않습니다." />
  </div>
</template>
