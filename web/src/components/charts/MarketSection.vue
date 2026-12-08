<script setup lang="ts">
import { computed } from 'vue'
import { CategoryScale, Chart as ChartJS, Legend, LinearScale, LineElement, PointElement, Tooltip } from 'chart.js'
import { toSourceLines } from '@/utils/sources'
import type { ChartData, ChartOptions } from 'chart.js'
import { Line } from 'vue-chartjs'
import ChartSection from '@/components/charts/ChartSection.vue'
import type { Metric, Observation } from '@/types/api'
import { COMPANY_COLORS } from '@/utils/colors'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend)

const props = defineProps<{ metrics: Metric[]; observations: Observation[] }>()

// 정의가 다른 지표는 한 차트에 합치지 않고 지표마다 따로 그린다
const panels = computed(() =>
  props.metrics
    .filter((m) => m.scope === 'market')
    .map((m) => {
      const rows = props.observations.filter((o) => o.metricId === m.id && o.companyId === 'market')
      const periods = [...new Set(rows.map((o) => o.period))].sort()
      const data: ChartData<'line'> = {
        labels: periods,
        datasets: [
          {
            label: m.label,
            borderColor: COMPANY_COLORS.market,
            backgroundColor: COMPANY_COLORS.market,
            spanGaps: false,
            data: periods.map((p) => rows.find((o) => o.period === p)?.value ?? null),
          },
        ],
      }
      return { metric: m, rows, data }
    }),
)

const options: ChartOptions<'line'> = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: { legend: { display: false } },
  // 변화폭이 과장돼 보이지 않도록 0부터 시작한다
  scales: { y: { beginAtZero: true, title: { display: true, text: '대' } } },
}
</script>

<template>
  <ChartSection
    title="시장 통계 (중고차 거래량)"
    desc="집계 주체·정의가 다른 두 지표를 서로 비교하지 않도록 따로 표시합니다. 점유율은 분자·분모 정의가 확인되기 전에는 만들지 않습니다."
    :sources="[]"
  >
    <div v-for="p in panels" :key="p.metric.id" class="panel">
      <h3>{{ p.metric.label }}</h3>
      <p class="def">{{ p.metric.description }}</p>
      <div v-if="p.rows.length" class="box"><Line :data="p.data" :options="options" /></div>
      <p v-else class="state-msg">표시할 데이터가 없습니다.</p>
      <ul class="src">
        <li v-for="(s, i) in toSourceLines(p.rows)" :key="i">출처: {{ s.source.name }} · 기준일 {{ s.asOf }}</li>
      </ul>
    </div>
  </ChartSection>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.panel {
  margin-bottom: $space-4;

  h3 {
    margin: 0;
    font-size: $font-size-h3;
  }

  .def {
    margin: $space-1 0 $space-2;
    font-size: $font-size-caption;
    color: $color-text-muted;
  }

  .box {
    height: 240px;
  }

  .src {
    margin: $space-2 0 0;
    padding-left: $space-5;
    font-size: $font-size-caption;
    color: $color-text-muted;
  }
}
</style>
