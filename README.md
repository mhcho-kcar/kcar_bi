# 케이카 경쟁사 분석

케이카 기준으로 경쟁사(엔카·KB차차차·헤이딜러·당근 중고차)를 비교하는 사이트.

- **web/** — 프론트엔드: Vue 3 + TypeScript + Vite + SCSS + ESLint (+ vue-router, Chart.js)
- **server/** — 백엔드: Node + Express + TypeScript. `server/data/*.json` 을 읽어 API 로 제공 (DB 없음)

## 실행 (Node.js 20 이상 필요)

```bash
npm install
npm run dev
```

브라우저에서 http://localhost:5173 을 연다. (프론트 5173, API 3000. 개발 중 `/api` 는 프론트가 백엔드로 넘겨 준다.)

## 화면

| 경로 | 내용 |
|---|---|
| `/compare` | 기업 × 지표 비교 표 (값, 기준일, 출처, 데이터 성격) |
| `/dashboard` | 기업 비교 막대 · 연도별 추이 · 증감률(YoY) · 영업이익률 · 시장 통계 차트 |
| `/timeline` | 뉴스·서비스 변경·공시 타임라인 |

## API

| 엔드포인트 | 설명 |
|---|---|
| `GET /api/companies` | 기업 목록 |
| `GET /api/metrics` | 지표 목록 |
| `GET /api/observations?metric=&company=&period=` | 수치 (모두 선택 조건) |
| `GET /api/derived?kind=&company=` | 서버가 계산한 파생 지표 (`yoy_revenue`, `yoy_operating_income`, `operating_margin`). 근거 값이 없으면 `value: null` + 사유 |
| `GET /api/timeline?company=&category=` | 타임라인 (최신순) |

## 데이터 넣는 법

`server/data/` 의 JSON 파일을 고치면 서버 재시작 없이 반영된다.

- `observations.json` 의 각 값에는 **출처(`source`), 기준일(`asOf`), 집계 기간(`period`), 데이터 성격(`nature`)** 이 필요하다.
- 공개되지 않았거나 확인하지 못한 값은 **`value: null`** 로 둔다. 0 이나 추측값을 넣지 않는다.
- `nature: "sample"` 은 화면 확인용 임시 값(실제 수치 아님)이다. 실제 값으로 바꿀 때 출처와 기준일을 함께 적고 `nature` 도 바꾼다. 원문 대조 전 값은 `note` 에 `[확인 필요]` 를 적는다.
- 등록 매물 수(`active_listings`)는 판매량이 아니다.

## 명령

```bash
npm run lint        # ESLint
npm run typecheck   # 타입 검사 (web + server)
npm run build       # 프론트 빌드 + 서버 타입 검사
```
