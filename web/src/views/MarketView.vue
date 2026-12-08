<script setup lang="ts">
import { onMounted } from 'vue'
import { api } from '@/api/client'
import { useAsync } from '@/composables/useAsync'
import MarketSection from '@/components/charts/MarketSection.vue'
import PageHeader from '@/components/PageHeader.vue'
import StateMessage from '@/components/StateMessage.vue'

const state = useAsync(async () => {
  const [metrics, observations] = await Promise.all([api.metrics(), api.observations()])
  return { metrics, observations }
})

onMounted(() => void state.run())
</script>

<template>
  <PageHeader title="중고차 시장 분석" description="시장 규모·거래량 추이를 지표별로 따로 봅니다. 정의가 다른 지표는 한 차트에 합치지 않습니다." />
  <StateMessage :loading="state.loading.value" :error="state.error.value" />
  <MarketSection v-if="state.data.value" :metrics="state.data.value.metrics" :observations="state.data.value.observations" />
</template>
