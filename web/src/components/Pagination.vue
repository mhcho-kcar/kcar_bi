<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{ page: number; pageCount: number }>()
const emit = defineEmits<{ 'update:page': [page: number] }>()

function go(p: number): void {
  const next = Math.min(Math.max(1, p), props.pageCount)
  if (next !== props.page) emit('update:page', next)
}

// 처음·끝·현재 주변만 번호로 보이고 나머지는 생략(null)한다
const pages = computed<(number | null)[]>(() => {
  const { page, pageCount } = props
  const keep = new Set([1, pageCount, page - 1, page, page + 1])
  const out: (number | null)[] = []
  let prev = 0
  for (let p = 1; p <= pageCount; p++) {
    if (!keep.has(p)) continue
    if (p - prev > 1) out.push(null)
    out.push(p)
    prev = p
  }
  return out
})

function onKey(e: KeyboardEvent): void {
  if (e.key === 'ArrowLeft') go(props.page - 1)
  else if (e.key === 'ArrowRight') go(props.page + 1)
}
</script>

<template>
  <nav class="pagination" aria-label="페이지 이동" @keydown="onKey">
    <button type="button" class="pg" :disabled="page <= 1" @click="go(page - 1)">이전</button>
    <template v-for="(p, i) in pages" :key="p ?? `gap-${i}`">
      <span v-if="p === null" class="gap" aria-hidden="true">…</span>
      <button
        v-else
        type="button"
        class="pg"
        :class="{ 'is-current': p === page }"
        :aria-current="p === page ? 'page' : undefined"
        :aria-label="`${p}페이지`"
        @click="go(p)"
      >
        {{ p }}
      </button>
    </template>
    <button type="button" class="pg" :disabled="page >= pageCount" @click="go(page + 1)">다음</button>
  </nav>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.pagination {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: $space-1;
  margin-top: $space-4;
}

.pg {
  min-width: $control-height-md;
  height: $control-height-md;
  padding: 0 $space-3;
  border: 1px solid $color-border-default;
  border-radius: $radius-md;
  background: $color-bg-surface;
  color: $color-text-default;
  font-size: $font-size-body;
  cursor: pointer;

  &:hover:not(:disabled) { background: $color-action-primary-subtle; }

  &.is-current {
    background: $color-bg-selected;
    border-color: $color-action-primary;
    font-weight: $font-weight-semibold;
  }

  &:disabled {
    cursor: not-allowed;
    background: $color-bg-subtle;
    color: $color-text-disabled;
  }
}

.gap { padding: 0 $space-1; color: $color-text-muted; }
</style>
