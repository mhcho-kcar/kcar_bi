<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import { api } from '@/api/client'
import EmptyState from '@/components/EmptyState.vue'
import HomeCompetitors from '@/components/home/HomeCompetitors.vue'
import HomeDataStatus from '@/components/home/HomeDataStatus.vue'
import HomeKpiGrid from '@/components/home/HomeKpiGrid.vue'
import { latestAsOf } from '@/components/home/homeSummary'
import NewsItem from '@/components/NewsItem.vue'
import PageHeader from '@/components/PageHeader.vue'
import StateMessage from '@/components/StateMessage.vue'
import { useAsync } from '@/composables/useAsync'

const state = useAsync(async () => {
  const [observations, derived, timeline, sources, companies] = await Promise.all([
    api.observations(),
    api.derived(),
    api.timeline(),
    api.sources(),
    api.companies(),
  ])
  return { observations, derived, timeline, sources, companies }
})

onMounted(() => void state.run())

const asOf = computed(() => (state.data.value ? (latestAsOf(state.data.value.observations) ?? undefined) : undefined))
const nameOf = computed(() => new Map((state.data.value?.companies ?? []).map((c) => [c.id, c.name])))
const recentNews = computed(() =>
  (state.data.value?.timeline ?? [])
    .filter((t) => t.category === 'news')
    .slice()
    .sort((a, b) => b.date.localeCompare(a.date))
    .slice(0, 5),
)
</script>

<template>
  <PageHeader title="종합 대시보드" description="핵심 지표와 최근 동향을 한 화면에서 봅니다. 데이터 기준일은 값이 있는 비샘플 관측의 최신 기준일입니다." :as-of="asOf" />
  <StateMessage :loading="state.loading.value" :error="state.error.value" :empty="false" />
  <template v-if="state.data.value">
    <section class="block" aria-labelledby="h-kpi">
      <h2 id="h-kpi">핵심 지표</h2>
      <HomeKpiGrid :observations="state.data.value.observations" :derived="state.data.value.derived" />
      <p class="hint">시장 거래량은 보도 기준과 카이즈유 집계의 정의가 달라 별도 카드로 두며 서로 비교하지 않습니다. <RouterLink to="/market">시장 분석</RouterLink></p>
    </section>

    <div class="cols">
      <section class="card" aria-labelledby="h-comp">
        <h2 id="h-comp">경쟁사 한눈에 (최신 매출액)</h2>
        <HomeCompetitors :companies="state.data.value.companies" :observations="state.data.value.observations" />
      </section>
      <section class="card" aria-labelledby="h-status">
        <h2 id="h-status">데이터 상태 요약</h2>
        <HomeDataStatus :observations="state.data.value.observations" :sources="state.data.value.sources" />
      </section>
    </div>

    <section class="block" aria-labelledby="h-news">
      <div class="row">
        <h2 id="h-news">최근 뉴스</h2>
        <RouterLink to="/trends">전체 보기</RouterLink>
      </div>
      <p class="hint">제목·링크·자체 요약만 표시합니다. 원문 전문은 저장·인용하지 않습니다.</p>
      <EmptyState v-if="recentNews.length === 0" title="표시할 뉴스가 없습니다." />
      <div v-else class="news">
        <NewsItem v-for="n in recentNews" :key="n.id" :item="n" :company-name="nameOf.get(n.companyId) ?? n.companyId" />
      </div>
    </section>

    <section class="card" aria-labelledby="h-alert">
      <h2 id="h-alert">변화 알림</h2>
      <EmptyState title="변화 감지는 준비 중입니다." description="변화 감지 기능이 구현되면 임계치를 넘은 변화만 여기에 표시합니다. 그 전에는 알림을 만들지 않습니다." />
    </section>
  </template>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.block { margin-bottom: $space-6; }
.cols {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: $space-4;
  margin-bottom: $space-6;
}
.card { margin-bottom: $space-4; }
.cols .card { margin-bottom: 0; }
.row { display: flex; align-items: baseline; justify-content: space-between; }
.news { display: flex; flex-direction: column; gap: $space-3; }
.hint {
  margin: $space-2 0;
  font-size: $font-size-caption;
  color: $color-text-muted;
}
</style>
