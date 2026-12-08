# CLAUDE.md — AUTO_BI 작업 지침

> 이 파일은 Claude Code(환경 A)의 작업 지침이다. 상세 설계의 단일 기준은 [AUTO_BI_MASTER_PLAN.md](./AUTO_BI_MASTER_PLAN.md)이며, 이 파일과 충돌하면 설계서를 따른다.
> 설계서와 다른 결정을 내릴 때는 설계서 해당 절에 `변경 이력`을 먼저 남기고(§0.1), 이 파일도 함께 갱신한다.
> 설계서 표기 규칙: **[확정]** 채택 / **[가정]** 미검증 / **[확인 필요]** 사실 확인 선행 / **[옵션]** 재선택 가능.

---

## 1. Project Overview

- **목적**: 국내외 중고차 산업의 정량·정성 데이터를 자동으로 수집 → 정규화 → 검증 → 저장 → 비교 → 해석하여, 케이카 서비스 기획자가 **근거가 연결된** 개선·신규 사업 기획안을 도출하도록 지원하는 BI 플랫폼 + 런타임 LLM 역할 시스템.
- **설계서**: `AUTO_BI_MASTER_PLAN.md` (v0.1 초안, 2026-12-08)
- **성격**: **개인 토이 프로젝트**다. 회사 업무가 아니며 케이카 내부 데이터·시스템과 연동하지 않는다. 사내 법무·보안·승인 절차는 해당 없음이다(설계서 §5, v0.1.3). **단, 외부 사이트의 이용약관·robots.txt 준수 규칙은 그대로 유지한다.**
- **현재 Phase**: **Phase 0 (준비 및 실사) + Phase 1 첫 단계(기반)** — 폴더 구조, `config/*.yaml`, uv 프로젝트, DB 스키마(Alembic 0001), `.env.example`까지 완료. 수집기·LLM 역할·화면은 아직 없다. 모든 소스는 `status: unverified`.
  - Phase 0 완료 기준: Phase 1 소스 전부 `status: verified`, ADR 3건 이상(스택·프론트·LLM 정책) (§4.1)
  - 이후: Phase 1 MVP(공시·통계·뉴스·서비스 변경·일간/주간 보고서) → 2 분석 고도화 → 3 기획 자동화 → 4 플랫폼 확장
- **비목표**: 케이카 내부 데이터 분석(Phase 4 이후 검토), 초 단위 실시간 시세, 접근 제한 우회 수집.
- **대상 기업(Phase 1)**: 케이카·엔카·KB차차차·헤이딜러·당근 중고차. 기업 목록은 `config/companies.yaml`이 기준이다.

---

## 2. Golden Rules (위반 금지)

1. **확인되지 않은 수치를 만들지 않는다.** 수치는 출처·기간·정의·데이터 성격(`official`/`third_party`/`observed`/`estimated`)이 있어야 한다. 없으면 저장 단계에서 거부(rejected). 수집 불가 데이터는 값을 채우지 않고 `availability_status`(`not_disclosed` 등)로 기록한다.
2. **수치 계산은 항상 코드로.** 단위 변환, 기간 정규화, 성장률·점유율 계산은 코드. LLM은 수치를 새로 쓰거나 계산하지 않는다.
3. **약관·접근 제한을 우회하지 않는다.** `tos_status == allowed`이고 `robots_checked_at`이 유효한 소스만 자동 수집한다. 로그인·CAPTCHA·차단(403/429 연속) 감지 시 해당 소스를 `paused`로 전환하고 우회를 시도하지 않는다. `status: unverified`인 소스는 자동 수집하지 않는다.
4. **외부 LLM에 비밀값·개인정보를 보내지 않는다.** 외부 LLM 입력은 공개 데이터로 한정하고, 모든 호출 전에 `egress_filter`를 통과시킨다. API 키·토큰 패턴과 개인정보 패턴은 차단한다. (개인 프로젝트라 사내 보안 정책·내부 키워드 사전은 해당 없음)
5. **매물 삭제 ≠ 판매.** `delisted`(노출 종료), `active_listings`(등록 매물 수)를 `units_sold`로 매핑하지 않는다(V-013). 일부 리뷰를 전체 고객 의견으로 일반화하지 않는다.
6. **사실 / 분석 / 가설 / 제안을 분리한다.** 인사이트는 `facts` / `analysis` / `hypotheses`로, 제안은 `planning_proposal`로 필드를 나눈다. KPI 목표치는 "가설" 표기, 매출 확정 서술 금지.
7. **코드가 먼저, LLM은 판단만.** 수집·계산·중복 제거·저장·스케줄링은 코드. LLM은 비정형 해석과 기획 판단에만 쓴다.
8. **변경이 없으면 분석하지 않는다.** 콘텐츠 해시가 같으면 LLM을 호출하지 않는다.
9. **observation은 append-only.** UPDATE 금지, 새 version 추가 + 이전 레코드 `superseded`.
10. **비밀값을 코드·YAML·로그·프롬프트에 넣지 않는다.**
11. **개인정보**: 리뷰 작성자명·ID는 수집하지 않고, 본문 내 연락처·차량번호는 마스킹 후 저장한다(V-014).
12. **저작권**: 뉴스는 제목·URL·발행일·자체 요약만 저장. 원문 전문은 TTL 임시 캐시만 허용. (개인 프로젝트라 사내 법무 기준은 없지만 이 보수적 기본값은 유지한다.)

---

## 3. Architecture Map

### 3.1 실행 환경 구분 (§2.2) **[확정]**

| 환경 | 정체 | 이 프로젝트에서 |
|---|---|---|
| **A. Claude Code** | 개발 에이전트 (`CLAUDE.md`, `.claude/agents`, `.claude/skills`) | 구현, 소스 실사, 파서·테스트 작성, 임시 분석. **운영 파이프라인의 구성요소가 아니다** |
| **B. 런타임 파이프라인** | 서버에서 스케줄/요청으로 도는 Python 앱. LLM은 API 호출 | 수집·정규화·검증·저장·변화감지·LLM 역할 호출·보고서 |
| **C. 외부 스케줄러** | cron 또는 워크플로 엔진 | B를 트리거만 한다. 비즈니스 로직 없음 |

운영(B)은 Claude Code에 의존하지 않는다. 운영 중 LLM 판단은 "프롬프트 + 입력 스키마 + 출력 스키마"로 정의된 **LLM 역할(role)** 을 API로 호출해 수행한다.

### 3.2 계층 ↔ 폴더 대응 (§3.1)

```
config/            기업·소스·지표·주기·LLM·페이지 설정, taxonomy/(voc, features, events)
src/autobi/
  core/            설정 로더, 로깅, 공통 모델, 에러 타입
  orchestration/   run_controller(DAG·상태 전이·락·재시도), flows(daily/weekly/monthly/quarterly/adhoc)
  collectors/      api / documents / web / capture / reviews (플러그인)
  processing/      parsers, normalizer, deduplicator, validator, metrics, change_detector, privacy
  llm/             client(래퍼·비용·캐시), roles/*, guard(output_guard, egress_filter), schemas
  storage/         db(ORM·마이그레이션), objects(S3 호환)
  reporting/       보고서 템플릿·렌더러
  notify/          메일·메신저
  api/             Backend API (FastAPI)
web/               BI 프론트엔드        prompts/   버전 관리되는 프롬프트 원문
tests/             unit, integration, fixtures, llm_eval
scripts/           backfill, reprocess, source_healthcheck
docs/              sources/(소스 실사 기록), decisions/(ADR), runbooks/
```

### 3.3 데이터 흐름

수집(collectors) → 파싱·정규화·중복 제거·검증(processing) → 저장(storage) → 지표 계산·변화 감지 → `change_event` → LLM 역할(analyst류) → `output_guard` → 인사이트 → (주·월 또는 high severity) `planning-strategist` → `report-writer` → 보고서.
**DB가 단일 전달 매체**다. 역할 간 직접 호출은 없고, `run_controller`가 DB에서 입력을 조립해 호출하고 결과를 DB에 저장한다. payload는 ID 참조 + 최소 본문(`{task_id, role, input_refs, context}`)이며 DB 덤프를 LLM에 넘기지 않는다.

### 3.4 런타임 LLM 역할 (6개) vs 코드

| 역할 | 책임 | 모델 등급 | Phase |
|---|---|---|---|
| `orchestrator-supervisor` | 충돌 판단(J5), 온디맨드 계획(J8). DB 직접 쓰기 금지 | 상위 | 1 |
| `intel-analyst` | 수치 추출 보조(J1), 사건 분류(J2), 서비스 변경 해석(J3), 인사이트(J6) | 경량/중간 | 1 |
| `report-writer` | 일·주·월간 보고서 서술(J9). 표에 없는 수치 서술 금지 | 중간 | 1 |
| `voc-analyst` | 리뷰 분류(J4). 빈도 계산은 코드(`aggregate_voc`) | 경량 | 2 |
| `ux-analyst` | UI 변경 해석(J3). diff 판정은 코드 | 중간(이미지) | 2 |
| `planning-strategist` | 기획 제안(J7). KPI·매출 확정 금지 | 상위 | 3 |

그 외(collectors, parsers, normalizer, deduplicator, validator, metrics, change_detector, privacy, output_guard, egress_filter, render_report, notify)는 **전부 코드**다. 요구사항의 11개 후보 에이전트를 이 구조로 재편했다(§2.3 **[확정]**).

### 3.5 개발용 서브에이전트·스킬 (환경 A, 예정)

- `.claude/agents/`: `source-auditor`(소스 실사), `collector-builder`(수집기·파서 구현), `pipeline-reviewer`(Golden Rules·데이터 계약 리뷰), `llm-role-tuner`(프롬프트 개선)
- `.claude/skills/`: `add-source`, `add-company`, `add-metric`, `fix-parser`, `llm-role-eval`, `data-incident`

---

## 4. Data Contract

### 4.1 observation 필수 메타데이터 (§2.9.1, 없으면 V-001 rejected)

`observation_id`(UUID) · `company_id`(시장 지표는 `market`) · `business_model` · `domain` · `metric_id` · `definition_id` · `value`+`unit`(미공개 시 `value=null` + `availability_status`) · `period_type`/`period_start`/`period_end` · `as_of_date` · `published_at`(관측 데이터는 수집일과 동일) · `collected_at` · `source_id` · `source_url` · `source_locator`(페이지·표·셀·CSS selector) · `collection_method` · `data_nature` · `validation_status` · `version`/`supersedes_id`/`change_reason` · `availability_status`
추정치(`estimated`)는 `estimation_method`, `estimation_inputs` 필수(V-011). `market_share`는 `numerator_def`, `denominator_def` 필수(V-012).

### 4.2 갱신 원칙

- **Append-only**: 값이 바뀌면 새 version 추가, 이전 레코드는 `superseded`.
- **자연키**: `(company_id, metric_id, definition_id, period_type, period_start, period_end, source_id)`
- **변경 감지**: `raw_document`는 정규화(공백·타임스탬프·광고 영역 제거) 본문 해시로 비교. 해시 동일 시 5단계 이후 생략(`unchanged` 로그).
- 같은 (company, metric, period, definition_id)에 값이 2개 이상이면 `conflict` → supervisor(J5). confidence < 0.8 또는 공식 수치 간 충돌은 무조건 escalate(사람 확정).

### 4.3 상태값 목록

| 대상 | 값 |
|---|---|
| `validation_status` | `pending`, `passed`, `warning`, `conflict`, `rejected`, `manual_verified` (+ 흐름상 `staged`, `duplicate`, `superseded`) |
| `data_nature` | `official`, `third_party`, `observed`, `estimated` |
| `collection_method` | `api`, `file`, `scrape`, `capture`, `manual`, `llm_extract` |
| `availability_status` | `available`, `not_disclosed`, `not_collectable`, `needs_check` |
| `tos_status` (소스) | `allowed`, `restricted`, `unknown`, `forbidden` — `allowed`만 자동 수집 |
| `run` | `created` → `planning` → `collecting` → `processing` → `analyzing` → `reviewing` → (`needs_human`) → `publishing` → `completed` / `completed_with_warnings` / `failed` |
| `planning_proposal` | `draft` → `review` → `accepted`/`on_hold`/`rejected` → `in_validation` → `closed`. **상태 변경은 사람만**, LLM은 `draft`만 생성 |

### 4.4 핵심 용어 (§1.7)

`units_sold`(소유 차량 판매, 직영만) · `units_purchased` · `units_traded`(플랫폼 성사 거래, 기업 정의 원문 기록) · `active_listings`(판매량 아님) · `delisted`(판매/삭제/만료 구분 불가) · `sold_marked`(사이트의 명시적 판매완료 표시) · `transfer_registrations`(이전등록, 사업자 간 이전 포함 여부 명시) · `market_share`(분자/분모 정의 동반 시만 유효).

### 4.5 검증 규칙 V-001 ~ V-015 (코드, `processing/validator`)

규칙은 코드 하드코딩이 아니라 **데이터로 정의**한다. 위반 시: V-001~006, 011~013 → `rejected` / V-007·008·015 → `warning` / V-009 → `conflict` / V-010 → 비교 차트에서 분리 / V-014 → 마스킹 후 저장. 상세는 설계서 §2.8.2.

---

## 5. Adding a Source

신규 소스는 **실사 → 등록 → 구현** 순서이며, 실사 전에는 수집기를 만들지 않는다. (`add-source` 스킬, `source-auditor` 서브에이전트 활용)

1. **실사 체크리스트** → `docs/sources/<source_id>.md` 작성: 제공 데이터, API 문서 링크, 이용약관 요약, robots.txt 확인일, 호출 한도, 갱신 주기, 비용, **미확인 항목**, 확인일.
2. **`config/sources.yaml` 등록**: `status`(`unverified` → `verified`), `tos_status`, `robots_checked_at`, `rate_limit`, 식별 가능한 User-Agent, 신뢰 등급. 확인되지 않으면 `unverified` 유지 + 자동 수집 금지.
3. **구현 필수 4종**: 수집기(`fetch`/`parse`/`healthcheck` 공통 인터페이스) · 파서 · 원본 샘플 픽스처(`tests/fixtures/`) · 테스트.
4. 사이트 약관·robots 확인이 필요한 소스(매물 관측 `collectors/web/listings`, 앱 리뷰, 경쟁사 서비스 페이지 등)는 **약관이 수집을 허용하고 `robots_checked_at` 을 기록하기 전에는 활성화 금지**(`tos_status: allowed` 가 아니면 자동 수집 안 함). 법무 승인 절차는 없다.
5. 소스 우선순위·Tier는 설계서 §1.9를 따른다.

---

## 6. Adding a Company / Metric

### 기업 추가 (`add-company`)
- `config/companies.yaml`에 기업 마스터 추가: `company_id`, `aliases`(뉴스 오매칭 방지), `business_model`, Phase. 신규 분석 기업은 승인 후에만 추가.
- 핵심 페이지는 `config/pages.yaml`에 등록(기업당 5~10개, `ignore_selectors`로 광고·배너·추천 영역 제외).
- 코드 수정 없이 YAML만으로 확장되어야 한다. 코드 수정이 필요하면 설계 결함으로 보고 먼저 설계서를 갱신한다.

### 지표 추가 (`add-metric`)
- `config/metrics.yaml`에 작성: **정의문**, 허용 **단위**, **기간 유형**(월/분기/연/누적), 변화 **임계치**(V-007), **허용 범위**(V-006), **비교 가능 그룹**(같은 `definition_id`끼리만 비교, V-010).
- 기업이 정의한 용어는 `metric_definition`에 **원문 그대로** 기록. 서로 다른 정의를 같은 지표로 합치지 않는다.
- 해외 확장 대비 통화·회계 기준 필드를 정의에 포함한다.

---

## 7. LLM Role Conventions

- **프롬프트 위치**: `prompts/<role>/` (버전 관리되는 원문). 역할 코드는 `src/autobi/llm/roles/<role>/`, 입출력 JSON Schema는 `src/autobi/llm/schemas/`.
- **모든 출력은 JSON Schema 검증 통과** 필수. 모든 LLM 출력에 `prompt_version` 기록.
- **`output_guard` 공통 가드레일(코드 검사)**: ① 스키마 통과 ② `facts`의 수치는 `evidence_ids`의 observation 값과 일치 ③ 금지 표현(근거 없는 확정 예측, 삭제=판매, "전체 고객이" 일반화) ④ 사실/분석/가설/제안 필드 분리 ⑤ 외부 원문 장문 인용 차단.
- **판단 ID별 가드레일(J1~J9)**: 예) J1 `source_locator` 없으면 무효 / J2 요약 3문장 이내·원문 복제 금지 / J4 `voc.yaml` 분류 체계 밖 라벨 금지(`other`+제안 라벨만 허용) / J8 템플릿 외 SQL 금지 / J3 `cosmetic`은 보고서 제외.
- **LLM 호출 전**: `egress_filter` 통과 필수. **호출 후**: `output_guard` 통과 필수.
- **모든 호출은 `llm_call` 테이블에 기록**(역할, 모델, 프롬프트 버전, 입력 해시, 토큰, 비용, 지연, 스키마 통과 여부). 동일 입력 해시 + 동일 프롬프트 버전은 캐시 재사용.
- **프롬프트 변경 배포 조건**: 골든셋 평가(`tests/llm_eval/`) 통과(이전 버전 대비 비교). 기준치 예: 추출 정확도 ≥ 95%, 근거 없는 수치 0건 [가정: Phase 1 실측 후 확정].
- **모델 등급 선택 기준** (`config/llm.yaml`로 역할별 지정, 모델 하드코딩 금지): 분류·추출 = 경량 / 요약·해석 = 중간 / 기획·충돌 판단 = 상위. 모델 교체는 설정으로 가능해야 한다(추상화).
- **예산 가드**: 월 예산 80% → 경량 모델 강제·비필수 단계 축소 / 100% → LLM 단계 중단, 코드 산출물만 발행.
- 우선순위 점수: LLM은 근거만 서술하고 **최종 점수는 코드 산식**이 계산한다.

---

## 8. Coding Standards

- **언어/도구**: Python 3.12+, `uv`(패키지·잠금), Pydantic v2 + JSON Schema(레코드·LLM 출력 스키마 공통화), httpx, Playwright(캡처), PostgreSQL 16(+pgvector), FastAPI, Prefect(또는 초기 cron + `run` 테이블). 프론트는 Phase 1 BI 도구 vs 맞춤 개발 미결정 [옵션: Q11].
- **타입**: 모든 공개 함수에 타입 힌트. 레코드·payload는 Pydantic 모델로 정의하고 dict 직접 전달을 피한다.
- **에러 처리**: 에러 코드 체계 `NET_*`, `RATE_*`, `ACCESS_*`, `PARSE_*`, `VALID_*`, `LLM_*`, `BUDGET_*`, `INFRA_*`. 예외를 삼키지 않는다. 부분 실패는 허용하되 상태(`completed_with_warnings`)와 알림에 반영한다. 파서 실패는 값을 추측하지 말고 `PARSE_*`로 기록한다.
- **로깅**: JSON Lines. 공통 필드 `run_id`, `task_id`, `source_id`, `company_id`, `stage`, `level`, `duration_ms`, `error_code`. 키·토큰 패턴은 자동 마스킹.
- **비밀정보**: `.env`(git 제외, 로컬) / 배포 환경의 시크릿 저장소. `.env.example`에는 키 이름만(`DATABASE_URL`, `OBJECT_STORAGE_*`, `LLM_API_KEY`, `OPENDART_API_KEY`, `KOSIS_API_KEY`, `DATA_GO_KR_API_KEY`, `NAVER_CLIENT_ID/SECRET`, `NOTIFY_*`, `SSO_*`, `LLM_MONTHLY_BUDGET` 등). 값을 커밋하지 않는다.
- **설정 우선**: 기업·소스·지표·주기·페이지·모델 등급은 YAML. 코드에 상수로 박지 않는다.
- **재현성**: 수집 원본은 Object Storage에 보관(저작권 콘텐츠는 TTL 후 삭제), 파서·규칙 변경 시 `scripts/reprocess`로 새 version 기록.
- **결정 기록**: 주요 아키텍처 결정은 `docs/decisions/`에 ADR로 남긴다.

---

## 9. Testing

| 레벨 | 대상 | 방법 | 통과 기준 |
|---|---|---|---|
| 단위 (`tests/unit`) | metrics, normalizer, validator, deduplicator | 경계값·단위 변환·성장률 | 계산 함수 커버리지 목표 90%+ |
| 파서 회귀 (`tests/fixtures`) | 소스별 parser | 저장된 원본 → 기대 결과 | 전 픽스처 통과. **파서를 고칠 때 실패 사례를 픽스처에 추가** |
| 통합 (`tests/integration`) | 수집 → 저장 → 이벤트 | 모의 서버 + 테스트 DB로 run 전체 | 상태 전이·부분 실패 시나리오 통과 |
| 데이터 계약 | observation | 필수 메타데이터·상태값 검증 | 위반 0 |
| LLM 평가 (`tests/llm_eval`) | 각 역할 | 사람 라벨 골든셋: 추출 정확도·분류 일치도·근거 연결율·금지 표현 비율 | 역할별 기준치(§7) |
| 수치 정확성 감사 | 대시보드 수치 | 월 1회 무작위 샘플 원문 대조 | 오류율 0%, 발견 시 `data-incident` 절차 |

- 테스트는 실제 외부 사이트·유료 LLM API를 호출하지 않는 것이 기본이다(저장된 픽스처·모의 서버 사용). LLM 평가만 명시적으로 실행한다.
- 구현 완료 보고 전에 관련 테스트를 실행하고 결과를 그대로 보고한다. 실패·생략은 숨기지 않는다.

---

## 10. Commands

> 아래 명령 중 "구현됨"은 실제로 실행해 확인한 것이고, "(예정)"은 해당 모듈이 아직 없는 계획이다.

```bash
# 구현됨: 환경·품질
uv sync
uv run ruff check . && uv run ruff format --check .
uv run mypy
uv run pytest                                   # 단위(설정 검증). DB 통합 테스트는 TEST_DATABASE_URL 이 있을 때만 실행

# 구현됨: DB (PostgreSQL 16, DATABASE_URL 필요)
uv run alembic upgrade head
uv run alembic downgrade base
uv run alembic revision --autogenerate -m "<message>"
TEST_DATABASE_URL=$DATABASE_URL uv run pytest tests/integration   # 스키마 제약·append-only 검증

# (예정) 실행 — 수집기·run_controller 구현 후
uv run python -m autobi.orchestration run --type daily
uv run python -m autobi.orchestration rerun --run-id <run_id>
uv run python scripts/backfill.py --source <source_id> --from <YYYY-MM-DD>
uv run python scripts/reprocess.py --source <source_id>
uv run python scripts/source_healthcheck.py
uv run python -m autobi.llm_eval --role <role>  # LLM 골든셋 평가 (API 비용 발생)
```

- run_type: `daily`, `weekly`, `monthly`, `quarterly`, `adhoc` (+ `disclosure_watch`, `release_watch`). 주기는 `config/schedules.yaml`.

---

## 11. Do / Don't

**Do**
- 작업 전 설계서 해당 절을 읽고, 결정이 바뀌면 설계서를 먼저 갱신한다.
- 새 수치 필드를 만들면 §4.1 메타데이터와 V-규칙 적용 여부를 함께 점검한다.
- 파서는 결정적 코드를 우선하고, 실패 시에만 LLM 보조(J1)를 쓴다. 결과에 `extraction_method=llm`과 원문 위치를 남긴다.
- 모르는 사실은 `[확인 필요]`로 표시하고 `docs/sources/` 또는 §12에 기록한다.
- 변경은 작은 단위로, 변경 이유를 커밋 메시지에 적는다.

**Don't**
- 수집기(collectors)에서 LLM을 호출하지 않는다. 수집기는 코드 전용이다.
- 대시보드·API 쿼리에 계산 로직을 중복 구현하지 않는다. 계산은 `processing/metrics` 한 곳에 둔다.
- LLM이 만든 SQL을 실행하지 않는다(J8은 쿼리 템플릿만).
- LLM 출력을 `output_guard` 없이 저장·발행하지 않는다.
- 역할 간 직접 호출(에이전트 ↔ 에이전트 대화)을 만들지 않는다. DB 경유.
- observation을 UPDATE/DELETE하지 않는다.
- `unverified`/`paused`/`tos_status != allowed` 소스를 수집하지 않는다.
- 뉴스 원문 전문을 영구 저장하거나 보고서에 장문 인용하지 않는다.
- 전체 DB 덤프나 내부 문서를 LLM 프롬프트에 넣지 않는다.
- 설계서에 없는 기능·에이전트를 임의로 추가하지 않는다(에이전트 최소화 원칙).

---

## 12. Open Questions

설계서 §5의 미확정 사항이다. Q5·Q6·Q10·Q15 는 개인 프로젝트라 **해당 없음**으로 정리했다. 해당 항목에 걸린 구현은 **가정으로 진행하되 가정임을 코드·문서에 표시**하고, 결과가 나오면 설계서와 이 파일을 갱신한다.

| # | 항목 | 유형 | Phase |
|---|---|---|---|
| Q1 | OpenDART·KOSIS·공공데이터포털·통계누리·데이터랩 제공 범위·호출 한도·갱신 시점 | 확인 필요 | 1 |
| Q2 | 경쟁사 사이트 robots.txt·약관상 서비스 페이지 관측·캡처 허용 여부 | 확인 필요(약관·robots 준수 유지) | 1~2 |
| Q3 | 매물 데이터 관측 허용 범위 (사이트 약관 기준, 확인 전 `forbidden`) | 확인 필요(약관) | 2 |
| Q4 | 앱 리뷰 수집 공식 경로·약관 범위 | 확인 필요(약관) | 2 |
| Q5 | ~~뉴스 원문 임시 저장·요약 게시의 사내 저작권 기준~~ | **해당 없음** | 1 |
| Q6 | ~~외부 LLM API 사내 보안 정책·데이터 보관 조건~~ | **해당 없음** | 0 |
| Q7 | 비상장 경쟁사 감사보고서·KB차차차/당근 실적 분리 공시 여부 | 확인 필요 | 1 |
| Q8 | 이전등록 통계의 사업자 거래 포함 범위 등 점유율 분모 정의 | 확인 필요 | 1 |
| Q9 | 유료 데이터(모바일인덱스·와이즈앱·Similarweb) 계약·예산 | 의사결정 | 2 |
| Q10 | ~~사내 표준 인프라·SSO·메신저~~ | **해당 없음** | 0 |
| Q11 | MVP 프론트엔드 방식(BI 도구 vs 맞춤 개발) | 의사결정 | 0 |
| Q12 | 우선순위 산식, 기획 제안 평가 기준 | 의사결정 | 3 |
| Q13 | 월 LLM·인프라 예산 상한 | 의사결정 | 0 |
| Q14 | 보고서 수신자·발송 시각·경영진 보고서 형식 | 의사결정 | 1 |
| Q15 | ~~케이카 내부 데이터 연동 여부·방식~~ | **해당 없음** | 4 |

전체 표(담당 제안 포함)는 설계서 **§5 가정 및 추가 검토 항목**을 참조한다.
