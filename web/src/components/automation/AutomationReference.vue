<script setup lang="ts">
import Card from '@/components/Card.vue'
import { ERROR_PREFIXES, PLANNED_SCHEDULES, RUN_END_STATES, RUN_FLOW } from './automationInfo'
</script>

<template>
  <div class="ref">
    <Card>
      <template #header>오류 코드 접두와 처리 정책</template>
      <div class="table-wrap">
        <table>
          <thead><tr><th>접두</th><th>의미</th><th>예</th><th>처리</th></tr></thead>
          <tbody>
            <tr v-for="p in ERROR_PREFIXES" :key="p.prefix">
              <td><code>{{ p.prefix }}*</code></td><td>{{ p.label }}</td><td>{{ p.example }}</td><td>{{ p.policy }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <template #footer>출처: AUTO_BI_MASTER_PLAN.md §2.5</template>
    </Card>

    <Card>
      <template #header>run 상태 전이</template>
      <ol class="flow" aria-label="run 상태 전이">
        <li v-for="s in RUN_FLOW" :key="s.state">
          <code>{{ s.state }}</code> <span class="muted">{{ s.label }}</span>
          <span v-if="s.note" class="muted">({{ s.note }})</span>
        </li>
      </ol>
      <p class="end-title">종료 상태</p>
      <ul class="flow">
        <li v-for="s in RUN_END_STATES" :key="s.state">
          <code>{{ s.state }}</code> <span class="muted">{{ s.label }}</span>
          <span v-if="s.note" class="muted">({{ s.note }})</span>
        </li>
      </ul>
      <template #footer>출처: AUTO_BI_MASTER_PLAN.md §2.4 — 상태 전이는 코드가 강제합니다.</template>
    </Card>

    <Card>
      <template #header>계획된 실행 주기</template>
      <div class="table-wrap">
        <table>
          <thead><tr><th>주기</th><th>작업</th><th>보고서</th><th>상태</th></tr></thead>
          <tbody>
            <tr v-for="s in PLANNED_SCHEDULES" :key="s.period">
              <td>{{ s.period }}</td><td>{{ s.tasks }}</td><td>{{ s.report }}</td><td>{{ s.status }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <template #footer>출처: AUTO_BI_MASTER_PLAN.md §2.8 [옵션, Phase 2+] — 현 단계는 수동 실행입니다.</template>
    </Card>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.ref { display: flex; flex-direction: column; gap: $space-4; }
.table-wrap { overflow-x: auto; }
.flow { margin: 0; padding-left: $space-4; }
.muted { color: $color-text-muted; }
.end-title { margin: $space-3 0 $space-1; font-weight: $font-weight-semibold; }
</style>
