<script setup lang="ts">
import { onMounted, reactive } from 'vue'
import Banner from '@/components/Banner.vue'
import Button from '@/components/Button.vue'
import Card from '@/components/Card.vue'
import DataCell from '@/components/DataCell.vue'
import EmptyState from '@/components/EmptyState.vue'
import ErrorState from '@/components/ErrorState.vue'
import FilterBar from '@/components/FilterBar.vue'
import LoadingState from '@/components/LoadingState.vue'
import NatureBadge from '@/components/NatureBadge.vue'
import PageHeader from '@/components/PageHeader.vue'
import SourceLink from '@/components/SourceLink.vue'
import StatCard from '@/components/StatCard.vue'
import StatusBadge, { type StatusKey } from '@/components/StatusBadge.vue'
import type { IconName } from '@/components/AppIcon.vue'
import type { DataNature, Source } from '@/types/api'

// 값은 복제하지 않고 CSS 변수에서 읽어 코드와 항상 일치시킨다(DESIGN_SYSTEM.md §6). 여기에는 이름만 둔다.
const COLOR_GROUPS: { title: string; names: string[] }[] = [
  { title: 'Primary', names: [50, 100, 200, 300, 400, 500, 600, 700, 800].map((n) => `color-primary-${n}`) },
  { title: 'Neutral', names: [0, 50, 100, 200, 300, 400, 500, 600, 700, 800, 900].map((n) => `color-neutral-${n}`) },
  {
    title: 'Semantic (bg / text / border)',
    names: [
      'color-bg-page', 'color-bg-surface', 'color-bg-subtle', 'color-bg-selected',
      'color-text-default', 'color-text-muted', 'color-text-link', 'color-text-danger',
      'color-border-default', 'color-border-strong', 'color-border-focus',
      'color-action-primary', 'color-action-primary-hover', 'color-action-primary-active',
    ],
  },
  {
    title: 'Status',
    names: ['success', 'warn', 'danger', 'info'].flatMap((t) => ['bg', 'border', 'text', 'solid'].map((k) => `color-${t}-${k}`)),
  },
  {
    title: 'Data nature',
    names: ['official', 'third-party', 'estimate', 'observed', 'sample'].flatMap((n) => ['bg', 'border', 'text'].map((k) => `color-nature-${n}-${k}`)),
  },
  { title: 'Company', names: ['kcar', 'encar', 'kbchachacha', 'heydealer', 'daangn-car', 'market'].map((c) => `color-company-${c}`) },
]

const TYPE_STYLES = ['display', 'h1', 'h2', 'h3', 'body', 'small', 'caption', 'number-lg', 'number-md']
const SPACES = [0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 16]
const RADII = ['sm', 'md', 'lg', 'pill']
const SHADOWS = ['sm', 'md', 'lg']

const values = reactive<Record<string, string>>({})

onMounted(() => {
  const style = getComputedStyle(document.documentElement)
  const names = [
    ...COLOR_GROUPS.flatMap((g) => g.names),
    ...SPACES.map((s) => `space-${s}`),
    ...RADII.map((r) => `radius-${r}`),
    ...SHADOWS.map((s) => `shadow-${s}`),
    ...TYPE_STYLES.flatMap((t) => [`font-size-${t}`, `line-height-${t}`, `font-weight-${t}`]),
  ]
  for (const n of names) values[n] = style.getPropertyValue(`--${n}`).trim()
})

const NATURES: (DataNature | 'observed')[] = ['official', 'third_party', 'estimate', 'observed', 'sample']
const STATUSES: StatusKey[] = [
  'verified', 'allowed', 'completed', 'unverified', 'unknown', 'pending', 'restricted',
  'paused', 'completed_with_warnings', 'needs_check', 'forbidden', 'failed', 'rejected', 'conflict',
]
const SRC: Source = { name: '예시 출처', url: 'https://example.com' }
const SRC_NO_URL: Source = { name: '예시 출처(링크 없음)', url: null }
const ICONS: IconName[] = ['check', 'alert', 'info', 'search']
</script>

<template>
  <PageHeader title="스타일가이드" description="디자인 토큰과 공통 컴포넌트의 변형·상태 목록입니다(개발용).">
    <template #actions><Button variant="secondary" size="sm">액션 슬롯 예시</Button></template>
  </PageHeader>
  <Banner tone="warn" title="스타일 예시">
    이 화면의 수치·출처·기준일은 모두 컴포넌트 표시 방식을 보여 주기 위한 스타일 예시이며 실제 데이터가 아닙니다.
  </Banner>

  <section class="sec" aria-labelledby="d-colors">
    <h2 id="d-colors">Colors</h2>
    <p class="hint">스와치는 CSS 변수에서 값을 읽습니다.</p>
    <div v-for="g in COLOR_GROUPS" :key="g.title" class="group">
      <h3>{{ g.title }}</h3>
      <ul class="swatches">
        <li v-for="n in g.names" :key="n">
          <span class="swatch" :style="{ background: `var(--${n})` }" />
          <code>--{{ n }}</code>
          <span class="hex">{{ values[n] }}</span>
        </li>
      </ul>
    </div>
  </section>

  <section class="sec" aria-labelledby="d-type">
    <h2 id="d-type">Typography</h2>
    <table>
      <thead><tr><th scope="col">스타일</th><th scope="col">크기 / 행간 / 굵기</th><th scope="col">예시</th></tr></thead>
      <tbody>
        <tr v-for="t in TYPE_STYLES" :key="t">
          <th scope="row"><code>text/{{ t }}</code></th>
          <td>{{ values[`font-size-${t}`] }} / {{ values[`line-height-${t}`] }} / {{ values[`font-weight-${t}`] }}</td>
          <td :style="{ fontSize: `var(--font-size-${t})`, lineHeight: `var(--line-height-${t})`, fontWeight: `var(--font-weight-${t})`, fontVariantNumeric: 'tabular-nums' }">중고차 시장 1,234,567</td>
        </tr>
      </tbody>
    </table>
  </section>

  <section class="sec" aria-labelledby="d-shape">
    <h2 id="d-shape">Spacing · Radius · Shadow</h2>
    <h3>Spacing</h3>
    <ul class="row">
      <li v-for="s in SPACES" :key="s" class="space-item">
        <span class="space-bar" :style="{ width: `var(--space-${s})` }" />
        <code>space/{{ s }}</code> <span class="hex">{{ values[`space-${s}`] }}</span>
      </li>
    </ul>
    <h3>Radius</h3>
    <ul class="row">
      <li v-for="r in RADII" :key="r" class="box-item">
        <span class="box" :style="{ borderRadius: `var(--radius-${r})` }" />
        <code>radius/{{ r }}</code> <span class="hex">{{ values[`radius-${r}`] }}</span>
      </li>
    </ul>
    <h3>Shadow</h3>
    <ul class="row">
      <li v-for="s in SHADOWS" :key="s" class="box-item">
        <span class="box" :style="{ boxShadow: `var(--shadow-${s})` }" />
        <code>shadow/{{ s }}</code>
      </li>
    </ul>
  </section>

  <section class="sec" aria-labelledby="d-btn">
    <h2 id="d-btn">Button</h2>
    <div v-for="v in (['primary', 'secondary', 'ghost', 'danger'] as const)" :key="v" class="row">
      <Button :variant="v" size="sm">{{ v }} sm</Button>
      <Button :variant="v">{{ v }} md</Button>
      <Button :variant="v" size="lg">{{ v }} lg</Button>
      <Button :variant="v" icon-left="check">아이콘</Button>
      <Button :variant="v" loading>loading</Button>
      <Button :variant="v" disabled>disabled</Button>
    </div>
    <p class="hint">hover / focus(Tab) / active 는 직접 조작해 확인합니다. 아이콘: <span v-for="i in ICONS" :key="i">{{ i }} </span></p>
  </section>

  <section class="sec" aria-labelledby="d-badge">
    <h2 id="d-badge">NatureBadge · StatusBadge</h2>
    <div class="row"><NatureBadge v-for="n in NATURES" :key="n" :nature="n" /></div>
    <div class="row"><StatusBadge v-for="s in STATUSES" :key="s" :status="s" /></div>
    <div class="row"><StatusBadge status="unverified" label="준비 중" /> <span class="hint">label 로 문구 교체</span></div>
  </section>

  <section class="sec" aria-labelledby="d-datacell">
    <h2 id="d-datacell">DataCell</h2>
    <p class="hint">full / compact / inline × 상태. 값은 스타일 예시입니다.</p>
    <div class="grid">
      <Card dense><template #header>full · value</template><DataCell :value="1234567" unit="억원" :source="SRC" as-of="2026-01-01" nature="sample" note="연결 기준(예시 메모)" /></Card>
      <Card dense><template #header>full · null(미공개)</template><DataCell :value="null" unit="억원" :source="SRC" as-of="2026-01-01" nature="official" note="공시에서 확인되지 않음(예시 메모)" /></Card>
      <Card dense><template #header>needs-check</template><DataCell :value="42" unit="%" :source="SRC" as-of="2026-01-01" nature="third_party" state="needs-check" note="원문 대조 전(예시)" /></Card>
      <Card dense><template #header>not-computable</template><DataCell :value="null" :source="SRC" as-of="2026-01-01" nature="estimate" state="not-computable" note="전년 값 미공개(예시)" /></Card>
      <Card dense><template #header>링크 없는 출처</template><DataCell :value="10" unit="건" :source="SRC_NO_URL" as-of="2026-01-01" nature="observed" /></Card>
      <Card dense><template #header>loading</template><DataCell :value="1" :source="SRC" as-of="2026-01-01" nature="sample" state="loading" /></Card>
      <Card dense><template #header>error</template><DataCell :value="1" :source="SRC" as-of="2026-01-01" nature="sample" state="error" /></Card>
      <Card dense><template #header>compact</template><DataCell :value="3456" unit="대" :source="SRC" as-of="2026-01-01" nature="sample" variant="compact" /> <DataCell :value="null" :source="SRC" as-of="2026-01-01" nature="sample" variant="compact" /></Card>
      <Card dense><template #header>inline</template>매출은 <DataCell :value="789" unit="억원" :source="SRC" as-of="2026-01-01" nature="sample" variant="inline" /> 입니다.</Card>
    </div>
    <p class="hint">SourceLink 단독: <SourceLink :source="SRC" /> / <SourceLink :source="SRC_NO_URL" /></p>
  </section>

  <section class="sec" aria-labelledby="d-stat">
    <h2 id="d-stat">StatCard</h2>
    <div class="grid">
      <StatCard label="예시 지표" :value="1234" unit="억원" :delta="3.2" delta-label="전년 대비" tone="success" :source="SRC" as-of="2026-01-01" nature="sample" company="kcar" />
      <StatCard label="증감 음수" :value="987" unit="억원" :delta="-1.5" delta-label="전년 대비" tone="danger" :source="SRC" as-of="2026-01-01" nature="sample" company="encar" />
      <StatCard label="미공개 값" :value="null" unit="억원" :delta="null" delta-note="전년 값 미공개" :source="SRC" as-of="2026-01-01" nature="official" />
      <StatCard label="로딩" :value="0" :source="SRC" as-of="2026-01-01" nature="sample" loading />
    </div>
  </section>

  <section class="sec" aria-labelledby="d-card">
    <h2 id="d-card">Card</h2>
    <div class="grid">
      <Card><template #header>default</template>본문<template #footer>푸터</template></Card>
      <Card interactive tabindex="0"><template #header>interactive</template>hover 시 그림자</Card>
      <Card selected dense><template #header>selected · dense</template>케이카 행 등</Card>
    </div>
  </section>

  <section class="sec" aria-labelledby="d-banner">
    <h2 id="d-banner">Banner</h2>
    <div class="stack">
      <Banner v-for="t in (['info', 'warn', 'danger', 'success'] as const)" :key="t" :tone="t" :title="`${t} inline`">본문 예시(role={{ t === 'danger' ? 'alert' : 'note' }})</Banner>
      <Banner tone="warn" placement="page">page placement (전폭, 하단 테두리)</Banner>
      <Banner tone="info" dismissible>닫을 수 있는 배너</Banner>
    </div>
  </section>

  <section class="sec" aria-labelledby="d-state">
    <h2 id="d-state">Empty · Error · Loading · FilterBar</h2>
    <div class="grid">
      <Card><EmptyState title="표시할 데이터가 없습니다." description="필터 결과 없음 또는 수집 전(예시)"><Button variant="secondary" size="sm">필터 초기화</Button></EmptyState></Card>
      <Card><ErrorState detail="HTTP 500" retryable /></Card>
      <Card><LoadingState :rows="4" /></Card>
    </div>
    <h3>FilterBar</h3>
    <FilterBar :result-count="12">
      <label>기업 <select><option>전체</option></select></label>
      <label>검색 <input type="search" placeholder="검색어" /></label>
      <template #actions><Button variant="ghost" size="sm">초기화</Button></template>
    </FilterBar>
  </section>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.sec { margin-top: $space-8; }
h2 { margin: 0 0 $space-3; font-size: $font-size-h2; line-height: $line-height-h2; padding-bottom: $space-2; border-bottom: 1px solid $color-border-default; }
h3 { margin: $space-4 0 $space-2; font-size: $font-size-h3; }
.hint { color: $color-text-muted; font-size: $font-size-small; }
code { font-family: $font-family-mono; font-size: $font-size-caption; }
.hex { color: $color-text-muted; font-size: $font-size-caption; }

.swatches {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(176px, 1fr));
  gap: $space-3;
  margin: 0;
  padding: 0;
  list-style: none;

  li { display: flex; flex-direction: column; gap: $space-1; }
}
.swatch { height: $space-8; border: 1px solid $color-border-default; border-radius: $radius-sm; }

table { width: 100%; border-collapse: collapse; background: $color-bg-surface; }
th, td { padding: $space-2 $space-3; text-align: left; border-bottom: 1px solid $color-border-default; }
thead th { background: $color-bg-subtle; }

.row { display: flex; flex-wrap: wrap; align-items: center; gap: $space-3; margin: 0 0 $space-3; padding: 0; list-style: none; }
.space-item { display: flex; align-items: center; gap: $space-2; }
.space-bar { height: $space-3; background: $color-action-primary; }
.box-item { display: flex; flex-direction: column; gap: $space-1; }
.box { width: $space-16; height: $space-12; background: $color-bg-surface; border: 1px solid $color-border-default; }

.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: $space-4; }
.stack { display: flex; flex-direction: column; gap: $space-2; }
</style>
