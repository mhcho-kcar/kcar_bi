# DESIGN_SYSTEM — 케이카 경쟁사 분석 BI

> Figma에서 그대로 만들 수 있는 명세이자 코드(`web/src/styles/_tokens.scss`)의 설명서다. 토큰 값의 단일 기준은 `_tokens.scss`이며, 이 문서의 표는 그 값을 옮긴 것이다. 충돌하면 코드를 기준으로 문서를 고친다.
> 작성: design 에이전트 · 2026-12-08 · 상태: v0.1 (Figma 파일은 아직 없음. Figma 커넥터는 읽기 전용이며 이 문서 작성 시점에 미연결이라 Figma를 읽지 않았다).
> 표기: **[확정]** 채택 / **[옵션]** 나중에 바꿀 수 있음 / **[확인 필요]** 사용자 확인 선행.

---

## 1. 디자인 원칙

1. **정보 밀도가 높은 BI 화면**: 장식(그라데이션·일러스트)을 쓰지 않는다. 차분한 중립 배경 위에 데이터가 주인공이다. *근거: 사용자는 서비스 기획자이며 표·차트를 오래 읽는다.*
2. **근거가 항상 보인다**: 모든 수치는 `값 + 출처 + 기준일 + 데이터 성격`을 같은 위치·같은 순서로 보여준다(`DataCell`). 출처 없는 숫자는 만들지 않는다(CLAUDE.md Golden Rule 1).
3. **상태는 색 + 텍스트 + 아이콘(또는 테두리 형태)**: 색만으로 의미를 전달하지 않는다. 예) 샘플 = 주황 + "샘플" 텍스트 + 점선 테두리.
4. **미공개는 명시한다**: `null`은 빈칸·0이 아니라 "미공개" 텍스트(muted, 이탤릭 아님)로 표시한다. 계산 불가는 사유를 같이 쓴다.
5. **케이카가 기준**: 비교 화면에서 케이카 행·열을 강조(`bg/selected`)하고 기업 색은 차트·태그에서 같은 값을 쓴다.
6. **정보 위계**: 숫자는 크게(tabular-nums), 라벨·메타는 작고 muted. 출처·기준일은 값 바로 아래 한 줄.
7. **접근성 기본값**: 본문 텍스트 대비 4.5:1 이상, 비텍스트(테두리·아이콘) 3:1 이상, 포커스 링 항상 표시, 터치 타깃 40px 이상.
8. **다크 모드는 이번 범위 아님**: 컴포넌트는 Primitive가 아니라 Semantic 변수만 참조해 나중에 모드만 추가하면 되게 한다.

---

## 2. Figma 파일 구조

### 2.1 페이지 [확정]

| 페이지 | 내용 |
|---|---|
| `Cover` | 제목, 버전, 담당, 변경 이력, 이 문서 링크 |
| `Foundations` | 색·타이포·간격·반경·그림자·브레이크포인트·z-index 스와치/샘플 (변수 시각화) |
| `Components` | 컴포넌트 세트(변형·상태 전부). 컴포넌트 1개 = 섹션 1개 = 컴포넌트 세트 1개 |
| `Patterns` | 미공개·확인 필요·계산 불가·기준 다른 값 비교 경고 등 조합 패턴 |
| `Screens` | 13개 메뉴 화면(Desktop 1280 / Tablet 768). 현재 구현 3화면(compare/dashboard/timeline)부터 |

### 2.2 네이밍 규칙 [확정]

- 변수: `그룹/하위그룹/이름` 소문자 kebab-case. 예) `color/primary/500`, `color/text/muted`, `space/4`.
- 컴포넌트: `PascalCase` (Vue 컴포넌트명과 동일). 예) `Button`, `DataCell`. 하위 파츠는 `Button/Icon`처럼 슬래시.
- 변형 속성(Variant property) 이름은 **소문자 camelCase, 값은 소문자 kebab-case**이며 Vue props와 같다.
  `variant`, `size`, `state`, `tone`, `nature`, `status`, `company`, `selected`, `hasIcon`.
- `state` 값은 항상 이 순서·이름: `default`, `hover`, `focus`, `active`, `disabled`, `loading`, `error`, `empty`(해당되는 것만).
- 레이어 이름은 의미(`label`, `icon`, `meta`)로. `Frame 123` 금지.
- 모든 컴포넌트는 **Auto layout**, 패딩·간격은 `space/*` 변수, 채움·선은 Semantic 색 변수, 모서리는 `radius/*` 변수만 연결한다(하드코딩 값 금지).
- 텍스트는 Text style을 쓴다: `text/display`, `text/h1`, `text/h2`, `text/h3`, `text/body`, `text/small`, `text/caption`, `text/number-lg`, `text/number-md`.
- 크기 조절: 가로는 `Fill`/`Hug`를 명시(표 셀·카드는 Fill), 세로는 `Hug`.

### 2.3 변수 컬렉션 [확정]

| 컬렉션 | 모드 | 내용 | 참조 규칙 |
|---|---|---|---|
| `Primitives` | 단일(`value`) | `color/neutral/*`, `color/primary/*`, `color/success|warn|danger|info|accent/*`, 숫자 토큰(space, radius, font-size…) | 값(hex·px)을 직접 가진다 |
| `Semantic` | `light` (나중에 `dark` 추가) | `color/bg/*`, `color/text/*`, `color/border/*`, `color/action/*`, `color/success|warn|danger|info/{bg,border,text,solid}`, `color/nature/*` | **Primitives만** 참조(alias) |
| `Company` | 단일 | `color/company/{kcar,encar,kbchachacha,heydealer,daangn-car,market}` | 값 직접(차트용이라 모드와 무관). `daangn-car`는 코드 키 `daangn_car`와 매핑 |

컴포넌트는 Semantic/Company 변수만 연결한다. Primitives 직접 연결 금지(다크 모드·재브랜딩 대비).

---

## 3. 토큰

> 코드: `web/src/styles/_tokens.scss`. SCSS 변수 `$이름`과 CSS 커스텀 프로퍼티 `--이름`이 모두 제공된다(`--` 변수는 `main.scss`가 한 번만 로드). 이름 규칙은 §10.

### 3.1 색 — Primitives

| Figma 변수 | 값 | | Figma 변수 | 값 |
|---|---|---|---|---|
| `color/neutral/0` | #ffffff | | `color/primary/50` | #eef4ff |
| `color/neutral/50` | #f6f7f9 | | `color/primary/100` | #dbe8ff |
| `color/neutral/100` | #f1f3f5 | | `color/primary/200` | #b8d1fb |
| `color/neutral/200` | #e3e6ea | | `color/primary/300` | #8bb3f5 |
| `color/neutral/300` | #cdd2d8 | | `color/primary/400` | #5a8fe8 |
| `color/neutral/400` | #8a94a1 | | `color/primary/500` | #1b64da |
| `color/neutral/500` | #6b7684 | | `color/primary/600` | #1553b8 |
| `color/neutral/600` | #5b6573 | | `color/primary/700` | #114396 |
| `color/neutral/700` | #4e5968 | | `color/primary/800` | #0d3374 |
| `color/neutral/800` | #1f2933 | | | |
| `color/neutral/900` | #111827 | | | |

의미 계열(각 4단계: 50 배경 / 200 테두리 / 500 아이콘·솔리드 / 700 텍스트):

| 계열 | 50 | 200 | 500 | 700 |
|---|---|---|---|---|
| `color/success/*` | #e8f7ec | #a9dcb6 | #1e7a34 | #14582a |
| `color/warn/*` | #fff4e5 | #f2c98a | #b45309 | #8a4b00 |
| `color/danger/*` | #fdecec | #f3b7b7 | #c92a2a | #9b1c1c |
| `color/info/*` | #eef4ff | #b8d1fb | #1b64da | #114396 |
| `color/accent/*` (추정 배지용 보라) | #f3edfc | #cdb8ee | #7c3fc4 | #5b2b9a |

*근거: 브랜드 파랑은 기존 #1b64da를 유지했다(흰 배경 5.41:1로 AA 충족, 조정 불필요). 중립 muted 계열은 기존 #6b7684가 페이지 배경(#f6f7f9)에서 4.31:1로 AA 미달이라, 텍스트용 `neutral/600 #5b6573`을 새로 두었다.*

### 3.2 색 — Semantic (Light 모드)

| Figma 변수 | 참조 | 값 | 용도 |
|---|---|---|---|
| `color/bg/page` | neutral/50 | #f6f7f9 | 앱 배경 |
| `color/bg/surface` | neutral/0 | #ffffff | 카드·표·입력 |
| `color/bg/subtle` | neutral/100 | #f1f3f5 | 표 헤더·비활성 입력·스켈레톤 |
| `color/bg/selected` | primary/50 | #eef4ff | 케이카 행·선택 항목·활성 탭 배경 |
| `color/bg/overlay` | #111827 @65% | #111827a6 | 모달 딤 |
| `color/text/default` | neutral/800 | #1f2933 | 본문·값 |
| `color/text/muted` | neutral/600 | #5b6573 | 라벨·메타·출처·기준일 |
| `color/text/subtle` | neutral/500 | #6b7684 | 보조(큰 글자·장식 전용, 본문 사용 시 흰 배경에서만) |
| `color/text/disabled` | neutral/400 | #8a94a1 | 비활성(대비 예외 대상) |
| `color/text/link` | primary/500 | #1b64da | 링크 |
| `color/text/link-hover` | primary/700 | #114396 | 링크 hover |
| `color/text/on-primary` | neutral/0 | #ffffff | Primary 버튼 글자 |
| `color/text/on-company` | neutral/0 | #ffffff | 기업 태그 글자 |
| `color/text/danger` | danger/500 | #c92a2a | 오류 메시지 |
| `color/border/default` | neutral/200 | #e3e6ea | 카드·표 구분선 |
| `color/border/strong` | neutral/400 | #8a94a1 | 입력 컨트롤 테두리(비텍스트 3:1) |
| `color/border/subtle` | neutral/100 | #f1f3f5 | 표 내부 약한 구분 |
| `color/border/focus` | primary/500 | #1b64da | 포커스 링 |
| `color/action/primary` | primary/500 | #1b64da | Primary 버튼·활성 탭 밑줄 |
| `color/action/primary-hover` | primary/600 | #1553b8 | hover |
| `color/action/primary-active` | primary/700 | #114396 | pressed |
| `color/action/primary-subtle` | primary/50 | #eef4ff | Secondary/Ghost hover 배경 |
| `color/{success,warn,danger,info}/bg` | 계열/50 | 3.1 표 | Banner·배지 배경 |
| `color/{…}/border` | 계열/200 | 3.1 표 | Banner·배지 테두리 |
| `color/{…}/text` | 계열/700 | 3.1 표 | Banner·배지 텍스트 |
| `color/{…}/solid` | 계열/500 | 3.1 표 | 아이콘·강조 점·진행 바 |

#### 데이터 성격 (NatureBadge) 색

| Figma 변수 접두 | 성격 | 계열 | 추가 형태 단서(색 외) |
|---|---|---|---|
| `color/nature/official-{bg,border,text}` | 공식 | success | 체크 아이콘 |
| `color/nature/third-party-{…}` | 외부 자료 | info | 문서 아이콘 |
| `color/nature/estimate-{…}` | 추정 | accent | "~" 아이콘 |
| `color/nature/observed-{…}` | 관측 | neutral | 눈 아이콘 |
| `color/nature/sample-{…}` | 샘플 | warn | **점선 테두리** + 경고 아이콘 |

### 3.3 색 — Company

| Figma 변수 | 값 | 코드 키(`colors.ts`) | 비고 |
|---|---|---|---|
| `color/company/kcar` | #1b64da | `kcar` | 기준(강조). 브랜드 primary와 동일 |
| `color/company/encar` | #9a6700 | `encar` | 기존 #f59f00은 흰 글자 대비 2.1:1이라 어둡게 조정 |
| `color/company/kbchachacha` | #2b7a3d | `kbchachacha` | 기존 #2f9e44(대비 3.3:1) 조정 |
| `color/company/heydealer` | #9c36b5 | `heydealer` | 유지 |
| `color/company/daangn-car` | #c2410c | `daangn_car` | 기존 #e8590c(4.3:1) 조정. 엔카(황토)와 색상 구분 유지 |
| `color/company/market` | #495057 | `market` | 시장 전체(기업 아님) |

*근거: 기업 색은 (a) 태그 배경 + 흰 글자(4.5:1), (b) 차트 선·막대(3:1)에 모두 쓰이므로 흰색 대비 4.5:1 이상으로 맞췄다. 기업 구분은 색 외에 항상 기업명 텍스트/범례를 같이 둔다.*

### 3.4 색 대비 (WCAG 2.x, 스크립트로 계산)

상대 휘도 공식(sRGB → 선형화 → 0.2126R+0.7152G+0.0722B), 대비 = (L1+0.05)/(L2+0.05). 기준: 텍스트 4.5:1, 비텍스트(테두리·아이콘) 3:1. 38개 조합 모두 통과.

| 전경 | 배경 | 대비 | 기준 | 결과 |
|---|---|---|---|---|
| `color-text-default` #1f2933 | `color-bg-surface` #ffffff | 14.76 | 4.5:1 | PASS |
| `color-text-default` #1f2933 | `color-bg-page` #f6f7f9 | 13.76 | 4.5:1 | PASS |
| `color-text-default` #1f2933 | `color-bg-subtle` #f1f3f5 | 13.26 | 4.5:1 | PASS |
| `color-text-muted` #5b6573 | `color-bg-surface` #ffffff | 5.91 | 4.5:1 | PASS |
| `color-text-muted` #5b6573 | `color-bg-page` #f6f7f9 | 5.51 | 4.5:1 | PASS |
| `color-text-muted` #5b6573 | `color-bg-subtle` #f1f3f5 | 5.31 | 4.5:1 | PASS |
| `color-text-muted` #5b6573 | `color-bg-selected` #eef4ff | 5.35 | 4.5:1 | PASS |
| `color-text-link` #1b64da | `color-bg-surface` #ffffff | 5.41 | 4.5:1 | PASS |
| `color-text-link` #1b64da | `color-bg-page` #f6f7f9 | 5.05 | 4.5:1 | PASS |
| `color-text-link-hover` #114396 | `color-bg-surface` #ffffff | 9.26 | 4.5:1 | PASS |
| `color-text-on-primary` #ffffff | `color-action-primary` #1b64da | 5.41 | 4.5:1 | PASS |
| `color-text-on-primary` #ffffff | `color-action-primary-hover` #1553b8 | 7.09 | 4.5:1 | PASS |
| `color-text-danger` #c92a2a | `color-bg-surface` #ffffff | 5.46 | 4.5:1 | PASS |
| `color-success-text` #14582a | `color-success-bg` #e8f7ec | 7.7 | 4.5:1 | PASS |
| `color-warn-text` #8a4b00 | `color-warn-bg` #fff4e5 | 6.26 | 4.5:1 | PASS |
| `color-danger-text` #9b1c1c | `color-danger-bg` #fdecec | 7.14 | 4.5:1 | PASS |
| `color-info-text` #114396 | `color-info-bg` #eef4ff | 8.39 | 4.5:1 | PASS |
| `color-nature-official-text` #14582a | `color-nature-official-bg` #e8f7ec | 7.7 | 4.5:1 | PASS |
| `color-nature-third-party-text` #114396 | `color-nature-third-party-bg` #eef4ff | 8.39 | 4.5:1 | PASS |
| `color-nature-estimate-text` #5b2b9a | `color-nature-estimate-bg` #f3edfc | 8.12 | 4.5:1 | PASS |
| `color-nature-observed-text` #4e5968 | `color-nature-observed-bg` #f1f3f5 | 6.39 | 4.5:1 | PASS |
| `color-nature-sample-text` #8a4b00 | `color-nature-sample-bg` #fff4e5 | 6.26 | 4.5:1 | PASS |
| `color-text-on-company` #ffffff | `color-company-kcar` #1b64da | 5.41 | 4.5:1 | PASS |
| `color-text-on-company` #ffffff | `color-company-encar` #9a6700 | 4.87 | 4.5:1 | PASS |
| `color-text-on-company` #ffffff | `color-company-kbchachacha` #2b7a3d | 5.31 | 4.5:1 | PASS |
| `color-text-on-company` #ffffff | `color-company-heydealer` #9c36b5 | 5.82 | 4.5:1 | PASS |
| `color-text-on-company` #ffffff | `color-company-daangn-car` #c2410c | 5.18 | 4.5:1 | PASS |
| `color-text-on-company` #ffffff | `color-company-market` #495057 | 8.18 | 4.5:1 | PASS |
| `color-company-kcar` #1b64da | `color-bg-surface` #ffffff | 5.41 | 4.5:1 | PASS |
| `color-company-encar` #9a6700 | `color-bg-surface` #ffffff | 4.87 | 4.5:1 | PASS |
| `color-company-kbchachacha` #2b7a3d | `color-bg-surface` #ffffff | 5.31 | 4.5:1 | PASS |
| `color-company-heydealer` #9c36b5 | `color-bg-surface` #ffffff | 5.82 | 4.5:1 | PASS |
| `color-company-daangn-car` #c2410c | `color-bg-surface` #ffffff | 5.18 | 4.5:1 | PASS |
| `color-company-market` #495057 | `color-bg-surface` #ffffff | 8.18 | 4.5:1 | PASS |
| `color-border-focus` #1b64da | `color-bg-surface` #ffffff | 5.41 | 3:1 | PASS |
| `color-border-strong` #8a94a1 | `color-bg-surface` #ffffff | 3.07 | 3:1 | PASS |
| `color-warn-solid` #b45309 | `color-bg-surface` #ffffff | 5.02 | 3:1 | PASS |
| `color-danger-solid` #c92a2a | `color-bg-surface` #ffffff | 5.46 | 3:1 | PASS |
| `color-success-solid` #1e7a34 | `color-bg-surface` #ffffff | 5.4 | 3:1 | PASS |


변경 전 대비(참고): 기존 `#6b7684` on `#f6f7f9` 4.31:1(미달) → `text/muted #5b6573` 5.51:1. 기존 `#f59f00` 흰 글자 약 2.1:1(미달) → 엔카 `#9a6700` 4.87:1. `text/disabled`는 WCAG 비활성 예외이므로 목록에서 제외했다.

### 3.5 타이포그래피

- 폰트: `Pretendard Variable`, `Pretendard` → `-apple-system`, `BlinkMacSystemFont`, `Noto Sans KR`, `Malgun Gothic`, `sans-serif`. Figma에서는 **Pretendard**(없으면 Noto Sans KR)로 만든다. 웹폰트는 아직 로드하지 않는다(사용자 PC에 없으면 fallback) **[확인 필요: 폰트 배포 방식. 새 의존성 추가 금지라 보류]**.
- 숫자: 표·KPI·차트 수치에는 `font-variant-numeric: tabular-nums`(`text/number-*`는 항상 켠다). `main.scss`가 `table, time, .num, .value`에 적용한다.

| Text style | 크기 / 행간 | 굵기 | 용도 |
|---|---|---|---|
| `text/display` | 28 / 36 | 700 | 랜딩·큰 제목(현재 미사용, 대시보드 헤더 예약) |
| `text/h1` | 22 / 30 | 700 | PageHeader 제목 |
| `text/h2` | 17 / 26 | 600 | ChartSection 제목, 섹션 제목 |
| `text/h3` | 15 / 22 | 600 | 카드 제목, 뉴스 제목, 패널 제목 |
| `text/body` | 14 / 22 | 400 | 본문, 표 셀 |
| `text/small` | 13 / 20 | 400 | 설명, 배너 |
| `text/caption` | 12 / 18 | 400 | 출처·기준일·메타·배지·각주 |
| `text/number-lg` | 28 / 34 | 700, tabular | StatCard 값 |
| `text/number-md` | 18 / 26 | 600, tabular | 표 강조 값(필요 시) |

굵기 변수: `font-weight/regular 400`, `medium 500`, `semibold 600`, `bold 700`.

### 3.6 간격 (4px 배수) · 반경 · 그림자

| `space/*` | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 8 | 10 | 12 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| px | 0 | 4 | 8 | 12 | 16 | 20 | 24 | 32 | 40 | 48 | 64 |

| `radius/*` | sm | md | lg | pill |
|---|---|---|---|---|
| px | 4 | 8 | 12 | 999 |
| 용도 | 입력 내부 요소·칩 | 카드·버튼·입력·표 | 모달·큰 패널 | 배지·태그 |

| `shadow/*` | 값 | 용도 |
|---|---|---|
| `shadow/sm` | 0 1 2 rgba(17,24,39,.06) | 카드 hover, 스티키 헤더 |
| `shadow/md` | 0 4 12 rgba(17,24,39,.10) | 드롭다운, Tooltip |
| `shadow/lg` | 0 12 32 rgba(17,24,39,.16) | 모달 |

기본 카드는 그림자 없이 `border/default` 1px만 쓴다(밀도·차분함).

### 3.7 레이아웃·브레이크포인트·z-index·모션

| 토큰 | 값 | 비고 |
|---|---|---|
| `breakpoint/sm` `md` `lg` `xl` | 640 / 768 / 1024 / 1280 | min-width. Desktop 우선, Tablet(768~1023)까지 지원, <768은 이번 범위 밖(깨지지 않게만) |
| `content-width` | 1200 | 본문 최대 폭 |
| `sidebar-width` / `-collapsed` | 240 / 64 | lg 이상 펼침, md는 접힘(아이콘만) |
| `header-height` | 56 | 상단 바 |
| `control-height/sm,md,lg` | 32 / 40 / 48 | 기본 md(터치 40px 규칙). sm은 표 안 밀집 컨트롤 전용(포인터 환경, 히트 영역은 패딩으로 40 확보) |
| `focus-ring/width,offset` | 2 / 2 | 색 `color/border/focus` |
| `z/base,sticky,sidebar,dropdown,overlay,modal,toast,tooltip` | 0, 100, 200, 300, 400, 500, 600, 700 | |
| `duration/fast,base` · `easing/standard` | 120ms, 200ms · cubic-bezier(.2,0,0,1) | `prefers-reduced-motion`이면 사실상 0 |

그리드: Desktop 12열, 거터 `space/4`(16), 좌우 마진 `space/4`~`space/6`. 사이드바 + 본문(`content-width`).

---

## 4. 컴포넌트 명세

공통: 모든 컴포넌트는 `state` 속성에 가능한 상태를 가지며, **focus는 `focus-ring`(2px `border/focus`, offset 2px)** 이다. hover는 배경을 한 단계 진하게(또는 `action/primary-subtle`), disabled는 `text/disabled` + `bg/subtle`이고 포인터 이벤트 없음. 아래 "Vue"는 대응(또는 예정) 컴포넌트와 props다. **구현됨** = 현재 `web/src/components`에 존재, **예정** = frontend 에이전트가 만들 것.

### 4.1 Button · IconButton — Vue `BaseButton`(예정), `IconButton`(예정)

- 목적: 사용자 동작 실행. (이 제품은 읽기 중심이라 버튼은 필터 적용·내보내기·다시 시도 정도)
- 변형 `variant`: `primary`(bg `action/primary`, 글자 `on-primary`) / `secondary`(bg surface, 테두리 `border/strong`, 글자 default) / `ghost`(투명, 글자 link) / `danger`(bg `danger/solid`, 흰 글자).
- 크기 `size`: `sm` 32 / `md` 40 / `lg` 48 높이. 가로 패딩 `space/4`, 아이콘-텍스트 간격 `space/2`, 반경 `radius/md`, 텍스트 `text/body` semibold.
- 상태: default / hover(primary-hover) / focus / active(primary-active) / disabled / loading(스피너 + 라벨 유지, 클릭 불가).
- IconButton: 정사각 40(sm 32), 아이콘 20, `aria-label` 필수, Tooltip 권장.
- 접근성: `<button>` 사용, 로딩은 `aria-busy`, 아이콘만 있는 버튼은 라벨 필수.
- props: `variant`, `size`, `loading`, `disabled`, `iconLeft`.

### 4.2 Select · TextInput · SearchInput — Vue `BaseSelect`, `BaseInput`, `SearchInput`(예정; 현재는 네이티브 `<select>`에 `main.scss` 기본 스타일)

- 높이 40(`control-height/md`), 반경 `radius/md`, 테두리 1px `border/strong`, 패딩 가로 `space/3`, 배경 surface, 텍스트 body.
- 라벨은 컨트롤 위 또는 왼쪽(FilterBar에서는 왼쪽 인라인) `text/small` muted. 도움말·오류는 아래 `text/caption`.
- 상태: default / hover(테두리 `text/muted`) / focus(포커스 링) / disabled(bg subtle, 글자 disabled) / error(테두리 `danger/solid` + 오류 문구 + 아이콘) / loading(Select 옵션 로딩 스피너).
- SearchInput: 좌측 돋보기 아이콘, 우측 지우기 IconButton, `type="search"`, Enter 또는 입력 디바운스로 검색.
- 접근성: `<label for>` 연결, 오류는 `aria-describedby`+`aria-invalid`.
- props: `modelValue`, `label`, `options`(Select), `placeholder`, `error`, `disabled`.

### 4.3 Tabs — Vue `BaseTabs`(예정)

- 목적: 같은 화면 내 보기 전환(예: 지표 탭).
- 변형 `variant`: `underline`(기본) / `pill`. 항목 높이 40, 텍스트 body, 활성은 semibold + 하단 2px `action/primary`(pill은 bg `bg/selected`).
- 상태: default / hover(글자 default) / focus / active(selected) / disabled.
- 접근성: `role="tablist/tab/tabpanel"`, 화살표 키 이동, `aria-selected`.
- props: `items[{id,label,count?}]`, `modelValue`, `variant`.
- (페이지 간 이동은 Tabs가 아니라 Sidebar/TopNav.)

### 4.4 Tag / Chip — Vue `CompanyTag`, `CategoryTag`(예정; 현재 `NewsItem`의 `.tag`)

- `CompanyTag`: bg `color/company/{company}`, 글자 `on-company`, `radius/pill`, 패딩 1px×`space/2`, `text/caption`. 속성 `company`: kcar/encar/kbchachacha/heydealer/daangn-car/market. **텍스트에 기업명을 반드시 쓴다**(색 단독 금지).
- `CategoryTag`: bg `bg/page`, 테두리 `border/default`, 글자 muted. `category`: news/service_change/disclosure(+event 분류는 `config/taxonomy`).
- Chip(필터용): 높이 32, 선택 시 bg `bg/selected` + 테두리 `action/primary` + 체크 아이콘, 해제 가능 `×`.
- 상태: default / hover / focus / selected / disabled.
- props: `company` 또는 `label`, `selected`, `removable`.

### 4.5 NatureBadge — Vue `NatureBadge`(구현됨, props `nature: 'official'|'third_party'|'estimate'|'sample'`; `observed` 예정)

- 목적: 데이터 성격 표기. 색 + 텍스트(공식/외부 자료/추정/관측/샘플) + 아이콘/테두리 형태.
- 속성 `nature`: official, third-party, estimate, observed, sample. 크기 `md`(caption, 패딩 1px×8) / `sm`(표 셀 내 인라인 동일).
- 스타일: bg/border/text는 `color/nature/*`, `radius/pill`, 테두리 1px. **sample은 점선 테두리**(색 구분 불가 사용자 대비).
- 상태: default만(정적). 호버 시 Tooltip으로 정의("공식: 기업 공시·공식 발표 원문") 권장.
- 코드 주의: 코드 타입은 `third_party`(밑줄), Figma 속성값은 `third-party`(kebab). 매핑은 §10.

### 4.6 StatusBadge — Vue `StatusBadge`(예정, WP-F0·F6)

- 목적: 소스·실행 상태. 속성 `status` → 톤:
  - `verified`, `allowed`, `completed`: success
  - `unverified`, `unknown`, `pending`: neutral(`nature/observed` 톤)
  - `restricted`, `paused`, `completed_with_warnings`, `needs_check`: warn
  - `forbidden`, `failed`, `rejected`, `conflict`: danger
- 형태: pill, 좌측 아이콘(체크/물음표/일시정지/금지/경고) + 텍스트. `unverified`·`forbidden`·`paused`에는 보조 문구 "자동 수집 안 함"(부모가 표시).
- props: `status`, `label?`(기본 한국어 라벨 매핑).

### 4.7 Card — Vue `BaseCard`(예정; 현재 전역 `.card` 클래스)

- bg surface, 테두리 1px `border/default`, 반경 `radius/md`, 패딩 `space/4`(`dense`는 `space/3`), 그림자 없음(`interactive`일 때 hover `shadow/sm`).
- 변형: `default` / `interactive`(링크 카드) / `selected`(bg `bg/selected`). 상태: default / hover(interactive) / focus / loading(스켈레톤) / error / empty.
- 슬롯: `header`(h3 + 우측 액션), `body`, `footer`. props: `as`, `interactive`, `dense`.

### 4.8 StatCard (KPI) — Vue `StatCard`(예정, 대시보드)

- 구성(위→아래): 라벨(`text/small` muted) → 값(`text/number-lg`) + 단위(`text/body` muted) → 증감(`+3.2%` success/danger 톤 + ▲▼ 아이콘 + "전년 대비") → **출처·기준일·NatureBadge 한 줄**(`text/caption`) → 상세 링크.
- 크기: 최소 폭 200, 패딩 `space/4`. 속성 `tone`: neutral/success/warn/danger(증감 의미), `company`(좌측 4px 기업색 막대).
- 상태: default / hover(링크 카드) / focus / loading(값·메타 스켈레톤) / error / empty(값 "미공개" + 사유; 증감 "계산 불가 · 사유").
- 규칙: 값이 `null`이면 0이 아니라 "미공개". 증감은 서버 값 그대로.
- props: `label`, `value: number|null`, `unit`, `delta?: number|null`, `deltaLabel?`, `source`, `asOf`, `nature`, `to?`.

### 4.9 DataCell — 핵심 패턴 · Vue `DataCell`(예정, WP-F0)

- 목적: 모든 수치의 표준 표현. **값 + 출처 + 기준일 + 성격 + (정의/메모)**.
- 구조(세로 스택, 간격 `space/1`):
  1. `value` 행: `text/body` semibold tabular(또는 `number-md`) + 단위(muted)
  2. `meta` 행: `NatureBadge` + "기준일 YYYY-MM-DD" (`text/caption` muted)
  3. `source` 행: "출처: `SourceLink`" (`text/caption` muted)
  4. `note` 행(옵션): 정의·기준 메모(`text/caption`, `warn/text`)
- 변형 `variant`: `full`(위 전체, 표 셀) / `compact`(값 + 성격 점 + title로 출처, 밀집 표) / `inline`(문장 내).
- 상태 `state`: `value`(정상) / `undisclosed`(값 자리에 "미공개"(muted), 사유 note) / `needs-check`(값 + "[확인 필요]" warn 태그) / `not-computable`(값 자리에 "계산 불가" + 사유) / `loading`(스켈레톤) / `error`.
- 접근성: 값과 메타를 한 셀 안에서 읽도록 순서 유지, "미공개"는 시각·스크린리더 모두 텍스트, 아이콘은 `aria-hidden`.
- 현재 코드: `CompareView.vue`가 이 구조를 인라인으로 구현(`.value`, `.meta`, `.note`) — frontend가 `DataCell`로 추출 예정.
- props: `value: number|null`, `unit`, `source: Source`, `asOf`, `nature`, `note?`, `state?`, `variant?`.

### 4.10 DataTable — Vue `DataTable`(예정; 현재 CompareView의 `<table>`)

- 헤더: bg `bg/subtle`, `text/body` semibold, 하단 1px 테두리, 가로 패딩 `space/4`·세로 `space/3`. `th scope="col"`, 행 머리글 `th scope="row"`.
- 행: bg surface, 하단 1px `border/default`, 마지막 행 테두리 없음. `selected` 행(케이카)은 bg `bg/selected`. hover는 `bg/page`(클릭 가능 행만).
- 정렬: 정렬 가능한 헤더는 버튼 + 화살표 아이콘(▲▼), `aria-sort`. 숫자 열은 오른쪽 정렬 가능하나 DataCell 풀 변형은 왼쪽 정렬 유지(메타 가독성).
- 빈 셀: **빈칸 금지**. 값 없음은 "미공개"(공시 없음) 또는 "데이터 없음"(수집 전) 중 의미에 맞게, 어느 쪽이든 텍스트.
- 상태: default / loading(행 스켈레톤 5줄) / error(ErrorState) / empty(EmptyState). 가로 스크롤은 래퍼 `overflow-x:auto`.
- props: `columns`, `rows`, `sortKey`, `sortDir`, `rowKey`, `highlightRow?`.

### 4.11 EmptyState · ErrorState · LoadingState — Vue `StateMessage`(구현됨, props `loading`/`error`/`empty`) → `EmptyState`/`ErrorState`/`LoadingState`로 분리 예정

- 공통: 중앙 정렬, 패딩 `space/6`, 아이콘 32(옵션) + 제목(body semibold) + 설명(small muted) + 선택적 액션 버튼.
- `EmptyState`: "표시할 데이터가 없습니다." + 이유(필터 결과 없음 / 수집 전) + 필터 초기화 액션.
- `ErrorState`: 글자 `text/danger`(제목) + 원인 코드(예: `(HTTP 500)`) + "다시 시도" 버튼 + 안내("백엔드 서버가 실행 중인지 확인"). `role="alert"`.
- `LoadingState`: **스켈레톤**(bg `bg/subtle`, 반경 `radius/sm`, 1.2s 은은한 shimmer; reduced-motion이면 정지). 텍스트 "불러오는 중…"을 스크린리더용으로 유지(`aria-busy`). 스켈레톤 모양은 대상 컴포넌트(표 행, StatCard, 차트 박스)와 같은 크기.

### 4.12 Banner — Vue `Banner`(예정; 현재 `SampleBanner`)

- 변형 `tone`: `info`, `warn`(샘플·확인 필요), `danger`(오류·충돌), `success`. bg `{tone}/bg`, 테두리 `{tone}/border`, 글자 `{tone}/text`, 좌측 아이콘, `text/small`, 패딩 `space/2`×`space/4`.
- `placement`: `page`(전폭, 하단 테두리만 — 현재 SampleBanner) / `inline`(카드형, 반경 `radius/md`).
- 닫기 선택(`dismissible`): 샘플 배너는 닫기 불가(항상 보임).
- 접근성: 정보성 `role="note"`, 오류 `role="alert"`.
- props: `tone`, `title?`, `dismissible?`, 슬롯 본문.

### 4.13 PageHeader — Vue `PageHeader`(예정, WP-F0)

- 구성: 제목 `text/h1` + 설명 `text/body` muted(`page-desc`) + 우측 액션 슬롯(기준일, 내보내기). 하단 간격 `space/4`. 상단에 브레드크럼(옵션, caption).
- 모바일/태블릿: 액션이 제목 아래로 줄바꿈.
- props: `title`, `description?`, 슬롯 `actions`, `asOf?`(데이터 신선도 표시).

### 4.14 Sidebar / TopNav — Vue `AppSidebar`, `AppTopBar`(예정, frontend 구현)

- **Sidebar**: 폭 240(md에서 64 접힘), bg surface, 우측 1px `border/default`, `z/sidebar`. 상단 로고("케이카 경쟁사 분석", h3), 그룹 라벨(`text/caption` muted, 대문자 아님), 항목 높이 40, 패딩 `space/3`, 아이콘 20 + 라벨(body). 활성 항목: bg `bg/selected`, 글자 `primary/700`(대비 확보), semibold, 좌측 3px `action/primary` 막대.
- **메뉴 그룹(13개, §6 순서)**:
  - 분석: 종합 대시보드 `/`, 기업 실적 `/performance`, 시장 `/market`, 매물 `/listings`, 트래픽 `/traffic`
  - 데이터(서비스·VOC·동향): 서비스 `/services`, UI/UX `/ux`, VOC `/voc`, 동향 `/trends`
  - 기획: AI 기획 제안 `/proposals`, 보고서·자료실 `/reports`
  - 운영: 데이터 소스 `/sources`, 자동화 `/automation`
  - Phase 미도래 메뉴는 항목 우측에 "준비 중"(`StatusBadge` neutral) 표시, 비활성 아님(링크는 안내 화면).
- **TopNav**(현재 구현): 높이 56, 가로 링크, 활성은 하단 2px `action/primary`. 사이드바 도입 후에는 사이드바 접힘 토글·샘플 상태·기준일 표시 영역으로 축소.
- 상태: default / hover(bg `bg/page`) / focus / active(selected) / disabled.
- 접근성: `<nav aria-label>`, 활성에 `aria-current="page"`, 접힘 시 항목에 Tooltip + aria-label.

### 4.15 FilterBar — Vue `FilterBar`(예정, WP-F0)

- 가로 flex, 간격 `space/4`, 줄바꿈 허용, 아래 간격 `space/3`. 구성: 라벨+Select/Chip/SearchInput 반복, 우측 "초기화"(ghost). 현재 `.filters`(TimelineView), `.period-select`(CompareView)에 해당.
- 결과 요약(`총 N건`, semibold)은 FilterBar 아래 한 줄. 상태: default / loading(옵션 로딩) / error.
- props: `filters[]`, `modelValue`, `resultCount?`.

### 4.16 ChartSection — Vue `ChartSection`(구현됨 `components/charts/ChartSection.vue`)

- 구성: Card(패딩 `space/4`) → 제목 `text/h2` → 설명 `text/small` muted → (컨트롤 행) → **차트 박스**(높이 240/300/320 중 용도별) → 정의·메모(caption muted/warn) → **출처 푸터**(상단 1px `border/default`, 패딩 상 `space/3`, `text/caption` muted, 출처 목록 ul).
- 차트 규칙: y축 0 시작(막대), 정의 다른 지표는 한 차트에 합치지 않음, 기업 색은 `color/company/*`, 격자선 `border/default`, 축 라벨 `text/caption` muted. 결측 기업은 `MissingList`("미공개: …")로 차트 아래에 표시.
- 상태: default / loading(차트 박스 스켈레톤) / error / empty("표시할 값이 없습니다" + 사유).
- props: `title`, `description?`, `sources: Source[]`, 슬롯 `controls`, `default`.

### 4.17 Legend — Vue `ChartLegend`(예정; 현재 Chart.js 기본 범례)

- 항목: 색 칩 12×12(`radius/sm`) 또는 선 칩 + 기업명 `text/caption`, 간격 `space/3`. 클릭으로 시리즈 토글(선택): 비활성 시 칩 아웃라인 + 글자 muted + 취소선.
- 색만으로 구분 금지: 선 차트는 마커 모양(●■▲) 병행 권장 **[옵션]**.

### 4.18 NewsItem — Vue `NewsItem`(구현됨; `NewsList`가 목록)

- Card 변형 + 좌측 4px 기업색 막대(`--accent`). 헤더 행: 날짜(`time`, caption muted, tabular) + `CompanyTag` + `CategoryTag` + `NatureBadge`. 제목 `text/h3`(링크는 default 색, hover 시 link 색 + 밑줄, http/https만 링크), 자체 요약 `text/body`, 하단 "출처: … · 게시일 …"(caption muted).
- 상태: default / hover(제목 밑줄) / focus(링크 포커스 링) / loading(스켈레톤) / empty.
- 저작권 규칙: 제목·URL·게시일·자체 요약만. 장문 인용 요소 만들지 않음.

### 4.19 SourceLink — Vue `SourceLink`(구현됨)

- 출처 이름을 링크로. http/https URL이 없으면 링크 없는 텍스트. 스타일: `text/link`, 밑줄(표 셀 안 caption에서는 항상 밑줄로 링크 식별), `target=_blank rel="noopener noreferrer"`, 외부 링크 아이콘(예정).
- 상태: default / hover(link-hover) / focus / visited(별도 스타일 없음) / no-url(텍스트).

### 4.20 Tooltip — Vue `BaseTooltip`(예정)

- bg `neutral/900`, 글자 흰색(대비 15:1), `text/caption`, 반경 `radius/sm`, 패딩 `space/1`×`space/2`, `shadow/md`, `z/tooltip`, 최대 폭 280. 화살표 6px.
- 트리거: hover·**키보드 focus** 모두. `role="tooltip"` + `aria-describedby`. 중요한 정보(출처·정의)는 Tooltip에만 두지 않는다.

### 4.21 Pagination — Vue `BasePagination`(예정)

- 구성: 이전/다음 IconButton + 페이지 번호 버튼(현재 페이지 `bg/selected` + semibold + `aria-current="page"`) + "총 N건 · 페이지 크기" Select(옵션). 높이 40, 간격 `space/1`.
- 상태: default / hover / focus / active / disabled(첫·마지막 페이지의 이전/다음).
- 뉴스는 건수가 적어 Phase 1에서는 미사용 가능(예약).

---

## 5. 패턴 (Patterns 페이지)

| 패턴 | 표시 | 규칙 |
|---|---|---|
| **미공개** | 값 자리에 "미공개"(`text/muted`, regular) + 사유 한 줄(caption, `warn/text`): "미공개로 둠. 확인된 값이 없으며 추정·역산하지 않음." | 0·빈칸·'-' 금지. 차트에서는 막대를 그리지 않고 `MissingList`에 기업명 |
| **확인 필요** | 값 옆 `[확인 필요]` 태그(warn 톤, 점선 테두리) + 메모에 무엇을 확인해야 하는지 | 원문 대조 전 값에 붙임. 샘플 배지와 구분(샘플=데이터 자체가 가짜, 확인 필요=원문 대조 전) |
| **계산 불가** | 파생값(증감률 등) 자리에 "계산 불가" + 사유 caption("전년 값 미공개", "기간 정의 상이") | 서버가 null을 준 경우만. 화면에서 추정 계산 금지 |
| **기준 다른 값 비교 경고 (V-010)** | 해당 열/차트 위에 warn 톤 `Banner inline`: "연결/별도 기준이 다른 값이 섞여 있습니다" + 해당 셀에 기준 배지(연결/별도/회계연도) | 정의(definition_id)가 다른 값은 같은 차트·순위에 합치지 않음. 비교 표에서는 셀마다 기준을 보이게 하고 정렬·순위 표시 비활성 |
| **샘플 데이터** | 전역 `Banner page warn` + 셀마다 NatureBadge sample(점선) | 샘플 배너는 닫을 수 없음 |
| **상태 3요소** | 색 + 텍스트 + 아이콘/형태 | 컴포넌트 검수 체크 항목 |

---

## 6. 스타일가이드 화면 `/design` 명세 (구현은 frontend)

한 화면에서 §4의 모든 컴포넌트를 모든 `variant × size × state`로 나열한다. 섹션: Colors(스와치 + 대비 값), Typography, Spacing/Radius/Shadow, 컴포넌트별 변형 그리드, Patterns. 각 스와치는 토큰 이름(`--color-…`)과 hex를 보여준다. `<script>` 데이터는 `_tokens.scss`를 수동 복제하지 말고 `getComputedStyle(document.documentElement).getPropertyValue('--token')`로 읽어 코드와 항상 일치시킨다.

---

## 7. Figma 작업 체크리스트

순서대로 진행한다(앞 단계가 뒤 단계의 전제).

**A. 파일·변수**
- [ ] 새 Figma 파일 `Kcar BI Design System` 생성, 페이지 5개(Cover/Foundations/Components/Patterns/Screens) 추가
- [ ] 폰트 Pretendard 설치 확인(없으면 Noto Sans KR로 대체하고 Cover에 기록)
- [ ] 변수 컬렉션 `Primitives` 생성 → §3.1 색 전부 입력(neutral 11, primary 9, success/warn/danger/info/accent 각 4)
- [ ] `Primitives`에 숫자 변수 입력: `space/*`(11), `radius/*`(4), `font-size/*`, `control-height/*`, 브레이크포인트
- [ ] 컬렉션 `Semantic` 생성(모드 `light`) → §3.2 전부 **Primitives alias**로 입력
- [ ] 컬렉션 `Company` 생성 → §3.3 6색 입력
- [ ] Text styles 9개(§3.5) 생성, `number-*`는 tabular figures(OpenType `tnum`) 켜기
- [ ] Effect styles `shadow/sm|md|lg`, Focus ring(스트로크 2px `color/border/focus`, offset 2) 생성
- [ ] `Foundations` 페이지에 스와치·타입 샘플 배치, §3.4 대비표 옆에 기록

**B. 기본 컴포넌트 (각각 Auto layout + 변수 연결 + 모든 상태 변형)**
- [ ] Button (variant×size×state) / IconButton
- [ ] TextInput / SearchInput / Select (state: default·hover·focus·disabled·error)
- [ ] Tabs (underline·pill)
- [ ] Tag·Chip: CompanyTag(company×6), CategoryTag, FilterChip
- [ ] NatureBadge (nature×5, 아이콘 포함)
- [ ] StatusBadge (status 11종)
- [ ] Card (default·interactive·selected)
- [ ] Tooltip / Pagination
- [ ] SourceLink / Legend

**C. 데이터 컴포넌트**
- [ ] DataCell (variant 3 × state 6)
- [ ] DataTable (header·row·selected·sort·빈 셀 '미공개')
- [ ] StatCard (tone·state)
- [ ] ChartSection (카드+제목+설명+차트 자리+출처 푸터)
- [ ] NewsItem (company 색 막대 변형)
- [ ] EmptyState / ErrorState / LoadingState(스켈레톤)
- [ ] Banner (tone 4 × placement 2)

**D. 레이아웃 컴포넌트**
- [ ] PageHeader / FilterBar
- [ ] Sidebar(펼침·접힘, 13개 항목·4그룹, 활성·준비 중) / TopBar

**E. 패턴·화면**
- [ ] Patterns: 미공개 / 확인 필요 / 계산 불가 / V-010 경고 / 샘플
- [ ] Screens: Compare, Dashboard, Timeline(Desktop 1280 + Tablet 768) — 컴포넌트 인스턴스로만 구성
- [ ] 접근성 점검: 전 조합 대비(§3.4), 포커스 상태 모든 인터랙티브 컴포넌트에 존재, 40px 타깃
- [ ] Figma 라이브러리로 게시 + 변수 이름 점검(§10 규칙) 후 design 에이전트에 파일 링크 전달

---

## 8. 현재 코드 상태 (2026-12-08)

- 토큰: `web/src/styles/_tokens.scss`(SCSS 변수 + 믹스인 `focus-ring`, `tabular-nums`, `up($bp)`), `_css-vars.scss`(`:root` CSS 변수, `main.scss`에서만 로드), `_variables.scss`(기존 이름 `$color-bg`, `$color-text` 등을 토큰으로 연결하는 호환 별칭 + `@forward './tokens'`).
- `main.scss`: 리셋, Pretendard 우선 폰트, 본문색, `tabular-nums`, 전역 `:focus-visible` 포커스 링, 네이티브 select/input 기본 스타일(높이 40), `.card`, `.state-msg`, `prefers-reduced-motion`.
- 컴포넌트·뷰·App.vue의 `<style>`은 모두 토큰을 사용한다. 새 코드는 `@use '@/styles/tokens' as *;`를 쓴다(`variables`는 기존 호환용).
- 하드코딩으로 남긴 값(토큰화 보류): 차트 박스 높이(240/300/320px), `App.vue` 내비 링크 세로 패딩 18px(헤더 56px 안에서 밑줄을 맞추기 위한 값), 배지·카드의 1px 테두리·4px 기업색 막대 두께, Chart.js 옵션(스크립트 영역이라 이번 범위 밖).

---

## 9. 결정 기록

| 결정 | 근거 |
|---|---|
| 브랜드 파랑 #1b64da 유지 | 흰 배경 5.41:1로 AA 충족, 케이카 강조색 요구와 일치 |
| `text/muted`를 #5b6573으로 | 기존 #6b7684가 페이지 배경에서 4.31:1(AA 미달). 5.51:1로 상향 |
| 기업 색 5개 중 4개 조정 | 태그 흰 글자 4.5:1 충족이 필요(엔카 #f59f00 → #9a6700 등). 엔카 황토/당근 주황 색상 거리 유지 |
| 배지 반경 10px → pill(999) | 다양한 글자 길이에서 모양 일정 |
| 컨트롤 기본 40px | 터치 타깃 40px 규칙. 32px는 밀집 표 전용 |
| 샘플 배지 점선 테두리 | 색 단독 의존 금지 |
| 다크 모드 제외, Semantic 분리 | 범위 밖이나 변수 구조로 확장 가능하게 |
| Pretendard는 fallback만 선언 | 새 의존성·웹폰트 추가 금지, 배포 방식은 [확인 필요] |
| 사이드바 13개 메뉴를 분석/데이터/기획/운영 4그룹 | §6 메뉴 목적 기준. 그룹 배치는 [옵션] |

---

## 10. 코드 ↔ Figma 동기화

### 10.1 이름 매핑 규칙

| Figma 변수 | SCSS | CSS 변수 |
|---|---|---|
| `color/primary/500` | `$color-primary-500` | `--color-primary-500` |
| `color/text/muted` | `$color-text-muted` | `--color-text-muted` |
| `color/nature/third-party-bg` | `$color-nature-third-party-bg` | `--color-nature-third-party-bg` |
| `space/4` | `$space-4` | `--space-4` |
| `radius/md` | `$radius-md` | `--radius-md` |
| `text/h2` (size·line·weight) | `$font-size-h2`, `$line-height-h2`, `$font-weight-h2` | 동일 이름 `--` |
| `z/modal` | `$z-modal` | `--z-modal` |

규칙: 슬래시(`/`) → 하이픈(`-`), 그대로 소문자. 컬렉션 이름은 이름에 포함하지 않는다. 예외 3가지: (1) 기업 `daangn-car`(Figma·SCSS) ↔ `daangn_car`(`colors.ts`·API 키), (2) 데이터 성격 `third-party`(Figma·SCSS) ↔ `third_party`(타입·클래스 `is-third_party`), (3) Text style은 Figma에서 하나(`text/h2`)지만 코드에서는 size/line/weight 3개 변수.

### 10.2 값 변경 절차 (코드가 기준)

1. `_tokens.scss` 값 수정 → 이 문서 §3 표 갱신 → Figma 변수 갱신(같은 커밋/같은 날).
2. 기업 색이면 `web/src/utils/colors.ts`도 같이(차트용). 
3. 색을 바꾸면 §3.4 대비를 다시 계산(스크립트: 상대 휘도 공식) 후 표 갱신. 기준 미달이면 값을 조정.
4. `npm run lint && npm run typecheck && npm run build`.

### 10.3 Figma 커넥터 연결 후 점검 절차 (design 에이전트)

현재 Figma 커넥터는 읽기 전용이며 **미연결**이다. 연결·파일 링크가 주어지면:
1. Figma 파일의 변수(컬렉션별 이름·값·alias)를 읽는다.
2. §10.1 규칙으로 이름을 `$…`로 변환해 `_tokens.scss`와 비교한다.
3. 차이를 표로 보고한다: 이름 누락(코드에만/Figma에만), 값 불일치, alias 경로 불일치, 이름 규칙 위반.
4. 사용자가 기준(Figma 또는 코드)을 정하면 그쪽에 맞춰 `_tokens.scss`·이 문서를 수정한다. 임의로 Figma를 정답으로 간주하지 않는다.
5. 컴포넌트 변형 속성 이름(§2.2)이 Vue props와 일치하는지도 점검한다.
Figma를 읽지 못한 상태에서는 "읽었다"고 쓰지 않는다.
