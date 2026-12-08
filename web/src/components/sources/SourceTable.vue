<script setup lang="ts">
import AppIcon from '@/components/AppIcon.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import type { SourceEntry } from '@/types/api'
import { KIND_LABEL, isBlockedNotice, safeHttpUrl } from './sourceStats'

defineProps<{ rows: SourceEntry[] }>()

const NOTE_FOLD = 40
</script>

<template>
  <div class="table-wrap">
    <table class="source-table">
      <caption class="sr-only">데이터 소스 목록</caption>
      <thead>
        <tr>
          <th scope="col">이름</th>
          <th scope="col">티어</th>
          <th scope="col">종류</th>
          <th scope="col">URL</th>
          <th scope="col">상태</th>
          <th scope="col">이용약관</th>
          <th scope="col">robots 확인일</th>
          <th scope="col">자동 수집</th>
          <th scope="col">메모</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="r in rows" :key="r.id">
          <th scope="row" class="name">{{ r.name }}</th>
          <td>{{ r.tier }}</td>
          <td>{{ KIND_LABEL[r.kind] }}</td>
          <td class="url">
            <a v-if="safeHttpUrl(r.url)" :href="safeHttpUrl(r.url) ?? undefined" target="_blank" rel="noopener noreferrer">{{ r.url }}</a>
            <span v-else-if="r.url" class="muted">{{ r.url }} (링크 불가)</span>
            <span v-else class="muted">없음</span>
          </td>
          <td><StatusBadge :status="r.status" /></td>
          <td><StatusBadge :status="r.tosStatus" /></td>
          <td>
            <time v-if="r.robotsCheckedAt" :datetime="r.robotsCheckedAt">{{ r.robotsCheckedAt }}</time>
            <span v-else class="muted">미확인</span>
          </td>
          <td>
            <span class="auto" :class="r.autoCollect ? 'is-on' : 'is-off'" :data-auto="r.autoCollect">
              <AppIcon :name="r.autoCollect ? 'check' : 'ban'" :size="12" />{{ r.autoCollect ? '허용' : '안 함' }}
            </span>
            <span v-if="!r.autoCollect && isBlockedNotice(r)" class="blocked">자동 수집 안 함</span>
          </td>
          <td class="note">
            <template v-if="r.note">
              <details v-if="r.note.length > NOTE_FOLD">
                <summary>{{ r.note.slice(0, NOTE_FOLD) }}…</summary>
                {{ r.note }}
              </details>
              <span v-else>{{ r.note }}</span>
            </template>
            <span v-else class="muted">-</span>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.table-wrap { overflow-x: auto; }

.source-table {
  width: 100%;
  border-collapse: collapse;
  font-size: $font-size-small;

  th, td {
    padding: $space-2 $space-3;
    text-align: left;
    vertical-align: top;
    border-bottom: 1px solid $color-border-default;
  }
  thead th { color: $color-text-muted; font-weight: $font-weight-semibold; white-space: nowrap; }
  th.name { font-weight: $font-weight-semibold; }
}

.url a, .url span { word-break: break-all; }
.muted { color: $color-text-muted; }
.note { max-width: 320px; }
summary { cursor: pointer; }

.auto {
  display: inline-flex;
  align-items: center;
  gap: $space-1;
  padding: 1px $space-2;
  border: 1px solid;
  border-radius: $radius-pill;
  font-size: $font-size-caption;
  white-space: nowrap;
  &.is-on { background: $color-success-bg; border-color: $color-success-border; color: $color-success-text; }
  &.is-off { background: $color-bg-subtle; border-color: $color-border-default; color: $color-text-muted; }
}

.blocked {
  display: block;
  margin-top: $space-1;
  font-size: $font-size-caption;
  color: $color-warn-text;
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
}
</style>
