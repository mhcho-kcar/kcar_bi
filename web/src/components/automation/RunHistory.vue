<script setup lang="ts">
import { computed, ref } from 'vue'
import EmptyState from '@/components/EmptyState.vue'
import StatusBadge, { type StatusKey } from '@/components/StatusBadge.vue'
import type { RunEntry, RunStatus } from '@/types/api'
import { errorCodeLabel, RUN_TYPE_LABEL } from './automationInfo'
import { runDurationLabel } from './runFormat'

const props = defineProps<{ runs: RunEntry[] }>()

const STATUS: Record<RunStatus, { key: StatusKey; label?: string }> = {
  created: { key: 'pending', label: '생성' },
  collecting: { key: 'pending', label: '수집 중' },
  processing: { key: 'pending', label: '처리 중' },
  completed: { key: 'completed' },
  completed_with_warnings: { key: 'completed_with_warnings' },
  failed: { key: 'failed' },
}

const sorted = computed(() => [...props.runs].sort((a, b) => Date.parse(b.startedAt) - Date.parse(a.startedAt)))
const open = ref<Set<string>>(new Set())

function toggle(id: string) {
  const next = new Set(open.value)
  if (next.has(id)) next.delete(id)
  else next.add(id)
  open.value = next
}

function fmt(iso: string | null): string {
  if (iso === null) return '—'
  const d = new Date(iso)
  return Number.isNaN(d.getTime()) ? iso : d.toLocaleString('ko-KR')
}
</script>

<template>
  <EmptyState
    v-if="runs.length === 0"
    title="아직 수집 실행 이력이 없습니다"
    description="수집이 자동 스케줄러가 아니라 수동으로 수행되어 run 기록이 남지 않기 때문입니다."
  />
  <div v-else class="table-wrap">
    <table class="run-table">
      <thead>
        <tr>
          <th>유형</th><th>상태</th><th>시작</th><th>종료</th><th>소요시간</th><th>요약</th><th>오류</th><th><span class="sr-only">펼치기</span></th>
        </tr>
      </thead>
      <tbody>
        <template v-for="r in sorted" :key="r.id">
          <tr>
            <td>{{ RUN_TYPE_LABEL[r.type] ?? r.type }}</td>
            <td><StatusBadge :status="STATUS[r.status].key" :label="STATUS[r.status].label" /></td>
            <td>{{ fmt(r.startedAt) }}</td>
            <td>{{ r.finishedAt === null ? '진행 중/미종료' : fmt(r.finishedAt) }}</td>
            <td>{{ runDurationLabel(r.startedAt, r.finishedAt) }}</td>
            <td>{{ r.summary }}</td>
            <td>{{ r.errors.length }}</td>
            <td>
              <button
                v-if="r.errors.length"
                type="button"
                class="toggle"
                :aria-expanded="open.has(r.id)"
                :aria-label="`${r.id} 오류 목록 ${open.has(r.id) ? '접기' : '펼치기'}`"
                @click="toggle(r.id)"
              >
                {{ open.has(r.id) ? '접기' : '오류 보기' }}
              </button>
            </td>
          </tr>
          <tr v-if="open.has(r.id)" class="error-row">
            <td colspan="8">
              <ul class="error-list">
                <li v-for="(e, i) in r.errors" :key="i">
                  <code>{{ e.code }}</code>
                  <span class="err-label">{{ errorCodeLabel(e.code) }}</span>
                  <span>{{ e.message }}</span>
                </li>
              </ul>
            </td>
          </tr>
        </template>
      </tbody>
    </table>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.table-wrap { overflow-x: auto; }
.run-table { width: 100%; }
.sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }
.toggle {
  border: 0;
  background: transparent;
  color: $color-text-muted;
  cursor: pointer;
  text-decoration: underline;
}
.error-row { background: $color-bg-subtle; }
.error-list {
  margin: 0;
  padding-left: $space-4;
  li { display: flex; flex-wrap: wrap; gap: $space-2; }
}
.err-label { color: $color-text-muted; }
</style>
