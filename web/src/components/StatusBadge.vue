<script setup lang="ts">
import { computed } from 'vue'
import AppIcon, { type IconName } from '@/components/AppIcon.vue'

export type StatusKey =
  | 'verified' | 'allowed' | 'completed'
  | 'unverified' | 'unknown' | 'pending'
  | 'restricted' | 'paused' | 'completed_with_warnings' | 'needs_check'
  | 'forbidden' | 'failed' | 'rejected' | 'conflict'

type Tone = 'success' | 'neutral' | 'warn' | 'danger'

const META: Record<StatusKey, { label: string; tone: Tone; icon: IconName }> = {
  verified: { label: '확인됨', tone: 'success', icon: 'check' },
  allowed: { label: '허용', tone: 'success', icon: 'check' },
  completed: { label: '완료', tone: 'success', icon: 'check' },
  unverified: { label: '미확인', tone: 'neutral', icon: 'question' },
  unknown: { label: '알 수 없음', tone: 'neutral', icon: 'question' },
  pending: { label: '대기', tone: 'neutral', icon: 'clock' },
  restricted: { label: '제한', tone: 'warn', icon: 'alert' },
  paused: { label: '일시중지', tone: 'warn', icon: 'pause' },
  completed_with_warnings: { label: '경고와 함께 완료', tone: 'warn', icon: 'alert' },
  needs_check: { label: '확인 필요', tone: 'warn', icon: 'alert' },
  forbidden: { label: '금지', tone: 'danger', icon: 'ban' },
  failed: { label: '실패', tone: 'danger', icon: 'x' },
  rejected: { label: '거부됨', tone: 'danger', icon: 'ban' },
  conflict: { label: '충돌', tone: 'danger', icon: 'alert' },
}

const props = defineProps<{ status: StatusKey; label?: string }>()
const meta = computed(() => META[props.status])
</script>

<template>
  <span class="status-badge" :class="`is-${meta.tone}`" :data-status="status">
    <AppIcon :name="meta.icon" :size="12" />{{ label ?? meta.label }}
  </span>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.status-badge {
  display: inline-flex;
  align-items: center;
  gap: $space-1;
  padding: 1px $space-2;
  border: 1px solid $color-nature-observed-border;
  border-radius: $radius-pill;
  background: $color-nature-observed-bg;
  color: $color-nature-observed-text;
  font-size: $font-size-caption;
  line-height: $line-height-caption;
  white-space: nowrap;

  &.is-success {
    background: $color-success-bg;
    border-color: $color-success-border;
    color: $color-success-text;
  }

  &.is-warn {
    background: $color-warn-bg;
    border-color: $color-warn-border;
    color: $color-warn-text;
  }

  &.is-danger {
    background: $color-danger-bg;
    border-color: $color-danger-border;
    color: $color-danger-text;
  }
}
</style>
