# CLAUDE.md — 케이카 경쟁사 분석 사이트 작업 지침

> 이 파일은 Claude Code가 이 저장소에서 작업할 때 따르는 지침이다. 규칙이 바뀌면 이 파일을 먼저 고친다.

## 1. 프로젝트

- **목적**: 케이카를 기준으로 경쟁사(엔카·KB차차차·헤이딜러·당근 중고차)를 비교해서 보여주는 웹사이트.
- **성격**: 개인 토이 프로젝트. 회사 업무가 아니며 케이카 내부 데이터·시스템과 연동하지 않는다.
- **사용자**: 프론트엔드 개발자. 백엔드 경험이 적으므로 백엔드는 **단순하게** 유지하고, 새 개념을 넣을 때는 이유를 짧게 설명한다.
- **현재 단계**: 화면 3개(기업 비교 / 차트 대시보드 / 뉴스·변경 타임라인)와 JSON 파일 기반 API. DB·수집기·로그인 없음.

## 2. 기술 스택

| 영역 | 사용 | 비고 |
|---|---|---|
| 프론트 (`web/`) | **Vue 3 + TypeScript** (`<script setup lang="ts">`), Vite, vue-router, Chart.js(vue-chartjs) | Pinia 등은 필요해질 때만 추가 |
| 스타일 | **SCSS** (`web/src/styles/_variables.scss` 변수 사용, 컴포넌트는 `<style scoped lang="scss">`) | 색·간격은 변수로, 값을 직접 쓰지 않는다 |
| 린트 | **ESLint 9** (flat config, typescript-eslint, eslint-plugin-vue) | 오류 0 유지. 포매터(Prettier)는 아직 미도입 |
| 백엔드 (`server/`) | Node 20+ , Express 5, **TypeScript** (`tsx`로 실행) | DB 없음. `server/data/*.json`을 읽어 제공 |
| 테스트 | **Jest + Testing Library** (Vue는 `@testing-library/vue`) | 설정: `web/jest.config.cjs`(jsdom, `@vue/vue3-jest`, ts-jest), `server/jest.config.cjs`(`@swc/jest`). 테스트는 대상 옆 `*.test.ts` (§4, §7) |
| 패키지 | npm workspaces (루트 `package.json`) | 의존성 추가는 해당 워크스페이스에: `npm i <pkg> -w web` |

새 라이브러리를 추가하기 전에는 정말 필요한지 먼저 확인한다. 파이썬·DB·Docker는 쓰지 않는다.

## 3. 폴더 구조

```
web/src/
  components/   모든 컴포넌트는 여기 작성 (NatureBadge, SourceLink, StateMessage, SampleBanner)
  views/        라우트가 연결되는 페이지 (CompareView, DashboardView, TimelineView). 화면 조각은 components/ 로 분리해서 쓴다
  composables/  useAsync 등 재사용 로직
  api/          fetch 래퍼 (client.ts) — 화면에서 fetch를 직접 호출하지 않는다
  types/api.ts  서버 응답 타입
  utils/        표시용 포맷 함수
  styles/       _variables.scss, main.scss
server/
  src/          index.ts(라우트), data.ts(JSON 로더), types.ts
  data/         companies / metrics / observations / timeline .json  ← 실제 데이터
```

- `web/src/types/api.ts`와 `server/src/types.ts`는 **같은 모양**이어야 한다. 한쪽을 바꾸면 다른 쪽도 바꾼다.

## 4. 명령어

```bash
npm install          # 최초 1회
npm run dev          # 프론트(5173) + 백엔드(3000) 동시 실행
npm run lint         # ESLint (web + server)
npm run typecheck    # vue-tsc + tsc
npm run build        # 프론트 빌드 + 서버 타입 검사
npm test             # Jest (web → server 순서). 워크스페이스별: npm test -w web / -w server
```

작업을 끝내고 보고하기 전에 `npm run lint`, `npm run typecheck`, `npm run build`(테스트가 있으면 `npm test`도)를 실행하고 결과를 그대로 알린다. 화면을 바꿨다면 `npm run dev`로 띄워서 눈으로 확인한다.

## 5. 데이터 규칙 (가장 중요)

1. **확인되지 않은 수치를 만들지 않는다.** 모든 수치는 `source`(출처 이름+URL), `asOf`(기준일), `period`(집계 기간), `nature`(성격)가 있어야 한다.
2. 공개되지 않았거나 확인하지 못한 값은 **`value: null`**. 0·추정·비슷한 값으로 채우지 않는다. 화면에는 "미공개"로 표시된다. **미공개는 미공개로 둔다** — 다른 지표·다른 기업·과거 값으로 짐작해서 메우거나, 출처가 불분명한 자료로 대신 채우지 않는다. 나중에 공식 출처가 확인되면 그때 값을 넣는다.
3. `nature`: `official`(공시·공식 발표) / `third_party`(외부 조사) / `estimate`(추정) / `sample`(화면 확인용 임시 값). **`sample`은 실제 수치가 아니며**, 실제 값으로 바꾸면 `nature`도 함께 바꾼다.
4. 정의가 다른 지표를 같은 지표로 합치지 않는다. 지표 설명(`metrics.json`의 `description`)에 정의를 적는다.
5. **등록 매물 수는 판매량이 아니다.** 매물이 사라진 것(삭제)도 판매로 해석하지 않는다.
6. 사실과 해석(추정·가설)을 화면에서 구분해서 표시한다. 매출 전망 같은 것을 확정 문장으로 쓰지 않는다.
7. 계산(증감률·영업이익률·점유율 등)은 **`server/src/derive.ts` 한 곳에서만** 한다(`GET /api/derived`). 화면은 결과를 그대로 표시하고 계산하지 않는다. 근거 값이 하나라도 `null`이면 계산하지 않고 `reason`을 남긴다. 계산 결과에도 근거 값의 출처·기준일을 함께 보여준다.
8. 수치 출처는 사용자가 클릭해 확인할 수 있어야 한다(`source.url`). URL은 http/https만 링크로 렌더링한다.

## 6. 외부 사이트·개인정보·비밀값

- **크롤링(외부 사이트 수집)은 `data` 에이전트만 수행한다.** 다른 에이전트는 외부 사이트를 수집하지 않는다.
- 외부 사이트에서 자동으로 가져오는 기능을 만들 때는 **이용약관과 robots.txt를 먼저 확인**하고 허용된 범위만 쓴다. 로그인·CAPTCHA·차단(403/429)을 우회하지 않고, 나오면 즉시 중단한다. 약관 확인 전에는 수집 스크립트를 만들지 않는다.
- 뉴스는 **제목·URL·게시일·짧은 자체 요약만** 저장한다. 원문 전문을 저장하거나 장문 인용하지 않는다.
- 리뷰 작성자 이름·ID 등 개인정보를 저장하지 않는다.
- API 키 등 비밀값은 코드·JSON·로그에 넣지 않는다. 필요해지면 `.env`를 쓰고 `.env.example`에는 키 이름만 적는다. (현재는 키가 필요 없다.)
- **`.env` 파일은 절대 커밋하지 않는다.** (`.env`, `.env.*`는 `.gitignore`에 등록돼 있고 `.env.example`만 예외.) 커밋 전에 `git status`로 `.env*`가 스테이징되지 않았는지 확인하고, `git add -A`·`git add .`를 쓸 때 특히 주의한다. 실수로 커밋되면 즉시 사용자에게 알린다.

## 7. 코딩 규칙

- **TypeScript를 사용한다.** 프론트·백엔드 모두 `.ts`/`.vue`(`lang="ts"`)만 작성하고 JavaScript 파일(`.js`)로 로직을 만들지 않는다(설정 파일 제외). `strict`, `any` 금지(불가피하면 이유 주석). 공개 함수·props·emits에 타입을 단다.
- **컴포넌트는 `web/src/components/` 아래에 작성한다.** 라우트에 연결되는 페이지만 `web/src/views/`에 둔다.
- Vue: Composition API + `<script setup lang="ts">`만 사용. 컴포넌트는 PascalCase, 한 파일 한 컴포넌트.
- **테스트**: Jest + Testing Library. 파일은 대상 옆에 `*.test.ts`로 둔다. 컴포넌트는 `@testing-library/vue`로 **사용자에게 보이는 결과**(텍스트·역할)를 검증하고, 구현 세부사항은 검증하지 않는다. 데이터 표시 규칙(미공개 표시, 출처·기준일 표시)은 테스트로 고정한다. 실제 외부 사이트를 호출하는 테스트는 쓰지 않는다.
- 서버 응답은 `web/src/api/client.ts`를 거치고, 화면은 로딩·에러·빈 상태를 반드시 처리한다(`useAsync`, `StateMessage`).
- 불러온 값을 그대로 보여준다. `null`을 `0`이나 빈칸으로 바꾸지 않는다.
- 스타일은 SCSS 변수·`scoped`를 우선 사용한다. 색·간격 값을 하드코딩하지 않는다(차트 색상은 예외이며 `$company-colors`와 동기화).
- 주석·커밋 메시지는 한국어. 커밋은 작은 단위로, 변경 이유를 적는다.
- 접근성: 표는 `th`/`scope`를 쓰고, 색만으로 의미를 전달하지 않는다.

## 8. 기업 · 지표 추가

- **기업 추가**: `server/data/companies.json`에 항목 추가. 차트 색은 `web/src/styles/_variables.scss`의 `$company-colors`와 `DashboardView.vue`의 `COLORS`에 같이 추가.
- **지표 추가**: `server/data/metrics.json`에 `id`, `label`, `unit`, `description`(정의) 추가 후 `observations.json`에 값 입력.
- **시장 지표**: `metrics.json`에 `scope: "market"`으로 추가하고 `observations.json`의 `companyId`는 `"market"`으로 쓴다. **집계 주체·정의가 다른 지표는 같은 지표로 합치지 않고 별도 지표로 만든다.** 점유율은 분자·분모 정의가 확인된 경우에만 만든다.
- **회계연도·연결/별도**: 달력 연도가 아닌 기간은 `period`에 `2024회계연도(2023.07~2024.06)`처럼 적고 `note`에 연결/별도 기준을 적는다. 연도(YYYY) 단위가 아니면 YoY는 계산하지 않는다.
- **값 추가**: `observations.json`에 `companyId`, `metricId`, `period`, `value`(없으면 null), `asOf`, `source{name,url}`, `nature` 입력. 모르는 값은 `note`에 이유를 적는다.

## 9. 하지 말 것

- 샘플/추정 값을 실제 수치처럼 표시하지 않는다(`sample` 배너·배지를 지우지 않는다).
- 출처 없는 수치를 데이터 파일에 넣지 않는다.
- 사용자가 요청하지 않은 기능·라이브러리·백엔드 구조 확장(DB, 인증, 스케줄러 등)을 임의로 추가하지 않는다. 필요해 보이면 먼저 제안한다.
- 약관·robots 확인 없이 외부 사이트를 크롤링하지 않는다.
- `.env`, `.env.*`(`.env.example` 제외)를 커밋하지 않는다. 비밀값이 든 파일을 `git add` 하지 않는다.
- 미공개 값을 추정치로 채우지 않는다.
- PR은 사용자가 요청할 때만 만든다. 개발 브랜치는 `claude/zen-rubin-9xg5xg`.

## 10. 개발용 에이전트 (`.claude/agents/`)

최상위 에이전트 `lead`가 요청을 나눠 하위 에이전트에게 위임하고 결과를 취합한다.

| 에이전트 | 역할 | 도구 |
|---|---|---|
| `lead` | 총괄: 작업 분해·위임·취합·보고 | Agent(하위 6개), 읽기, Bash |
| `design` | 디자인 토큰·컴포넌트 명세(Figma용)·스타일 일관성 | 읽기·수정·Bash |
| `frontend` | `web/` Vue·라우터·차트 (스타일은 `_tokens.scss` 사용) | 읽기·수정·Bash |
| `backend` | `server/src/` Express API·타입 | 읽기·수정·Bash |
| `data` | **데이터 수집(웹 검색·크롤링)·분석**, `server/data/*.json` 값 입력, 출처·기준일 점검 | 읽기·수정·Bash·WebSearch |
| `tester` | Jest 테스트 작성, lint·typecheck·build 검증 | 읽기·수정·Bash |
| `reviewer` | CLAUDE.md 규칙 점검 (**읽기 전용**) | 읽기·Bash |

- 총괄로 실행: `claude --agent lead` (또는 대화에서 "lead 에이전트로 처리해줘"). 하위 에이전트는 서로 직접 호출하지 않고 항상 `lead`를 거친다.
- 하위 에이전트는 대화 내용을 보지 못하므로 위임할 때 목표·파일 경로·규칙·완료 기준을 프롬프트에 적는다.
- 에이전트 규칙을 바꿀 때는 이 파일과 `.claude/agents/*.md`를 함께 고친다.
