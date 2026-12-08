# AUTO_BI_MASTER_PLAN — 중고차 산업 BI 플랫폼 통합 설계서

- 문서 버전: v0.2.0 (2026-12-08) · 상태: 초안
- 이 문서는 Claude Code가 구현을 진행할 때 참조하는 **단일 기준 문서**다. 코드는 포함하지 않으며 구조·책임·인터페이스·완료 기준만 정의한다.
- 표기: **[확정]** 채택 / **[현재]** 이미 구현됨 / **[가정]** 미검증 / **[확인 필요]** 사실 확인 선행 / **[옵션]** 재선택 가능
- 설계서와 구현이 다르면 설계서를 먼저 고치고 `§15 변경 이력`에 남긴다. 작업 규칙은 `CLAUDE.md`가 담당하며, 충돌 시 이 문서를 따른다.

---

## 0. 한눈에 보기

| 항목 | 내용 |
|---|---|
| 목적 | 케이카 서비스 기획자가 시장·경쟁사 변화를 **근거가 연결된 데이터**로 파악하고 개선·신규 사업을 기획하도록 지원하는 웹 BI 플랫폼 |
| 성격 | **개인 토이 프로젝트** [확정]. 회사 업무가 아니며 케이카 내부 데이터·시스템과 연동하지 않는다. 사내 법무·보안·승인 절차는 해당 없음. **단, 외부 사이트의 이용약관·robots.txt 준수는 유지**한다 |
| 기술 스택 | 프론트 **Vue 3 + TypeScript + SCSS + ESLint**, 테스트 **Jest + Testing Library**, 백엔드 **Node + Express + TypeScript**, 데이터 **JSON 파일(Phase 1)** [확정] |
| 제약 | API 키 발급·유료 데이터 계약·DB 구축은 하지 않는다 [확정]. 자동 수집은 약관 허용이 확인된 소스만 |
| 현재 상태 | Phase 1 **진행 중**: 화면 3개(기업 비교·차트 대시보드·뉴스 타임라인), API 5개, 개발용 에이전트 6개 [현재] |
| 핵심 원칙 | ① 확인 안 된 수치를 만들지 않는다(미공개는 미공개) ② 계산은 코드 ③ 사실/분석/가설/제안 분리 ④ 코드가 먼저, LLM은 판단만 ⑤ 약관·robots 준수 |

### 0.1 이 문서가 답해야 하는 질문과 현재 가능 범위

| 질문 | 필요한 데이터 | 현재 상태 |
|---|---|---|
| 시장은 성장하는가 | 중고차 거래량(연/월) | 연 거래량 2개 지표 일부 입력(정의 상이, 분리 표시) |
| 경쟁사 실적은 | 매출·영업이익 | 케이카 2022·2024·2025, 엔카 2024회계연도, 헤이딜러 2025(별도). 나머지 **미공개** |
| 점유율은 | 분자·분모 정의 | **미산출** (정의 확인 전 산출 금지, V-012) |
| 매물 수·가격 추이 | 매물 관측 | **미구현** (Phase 2, 약관 확인 선행) |
| 새 서비스·변경 | 뉴스·서비스 페이지 | 뉴스 9건 [현재]. 서비스 페이지 관측은 Phase 2 |
| 고객 불편 | 리뷰·커뮤니티 | **미구현** (Phase 2) |
| 케이카 적용 방향 | 위 전체 | Phase 3 |

---

## 1. 작업 컨텍스트

### 1.1 배경과 목적
중고차 시장은 직영 판매·매물 중개·경매·개인 간 거래·인증중고차로 사업 모델이 갈리고, 공개 지표의 정의(판매/거래/등록 매물)와 회계 기준(연결/별도/회계연도)이 제각각이다. 단순 뉴스 모니터링으로는 비교가 어렵다. 이 플랫폼은 **출처·기준일·정의가 붙은 데이터**를 쌓고, 정의가 같은 것끼리만 비교하며, 해석과 기획 제안을 사실과 분리해 제공한다.

### 1.2 주요 사용자와 시나리오
| 사용자 | 시나리오 | 주로 쓰는 메뉴 |
|---|---|---|
| 서비스 기획자(주 사용자) | 아침에 변화 확인 → 경쟁사 신규 기능 파악 → 개선 과제 근거 수집 | 종합 대시보드, 경쟁사 서비스, VOC, 기획 제안 |
| 전략·사업개발 | 실적·시장 추이 비교, 사업 기회 탐색 | 기업 실적, 시장 분석, 산업 동향 |
| 운영자(본인) | 데이터 입력·검증, 수집 현황 점검 | 데이터 소스 관리, 자동화 관리 |

### 1.3 범위
- **포함**: 국내 5사(케이카·엔카·KB차차차·헤이딜러·당근 중고차) 우선, 이후 첫차·보배드림·리본카·현대/기아 인증중고차로 확장 [`config`/`companies.json`이 기준].
- **제외(비목표)**: 케이카 내부 데이터 분석, 초 단위 실시간 시세, 접근 제한 우회 수집, 해외·타 산업 자동 수집(Phase 4).
- 해외(Carvana 등)·타 산업(토스 등)은 **벤치마킹 자료(정성)** 로 Phase 4에서 다룬다.

### 1.4 입출력 정의
| 구분 | 내용 |
|---|---|
| 입력 | 공시·IR·보도자료, 공공통계(파일/공개 페이지), 뉴스(제목·URL·게시일), 서비스 페이지 관측, 앱 리뷰(공개), 시장조사 자료 |
| 출력 | 기업별 실적, 시장 통계, 비교 표·차트, 뉴스 타임라인, 서비스 변경 이력, VOC 분석, 기획 제안, 일간·주간·월간 보고서 |

### 1.5 제약조건
데이터 정확성 · 출처 명시 · 수집 자동화 · 중복 방지 · 개인정보 보호 · 저작권(뉴스는 제목·URL·게시일·자체 요약만) · 이용약관 준수 · 비용 최소화 · 확장성. API 키 없는 환경이 기본이다 [확정].

### 1.6 핵심 용어 (코드·데이터에서 이 의미로만 쓴다)
| 용어 | 정의 |
|---|---|
| `units_sold` | 소유 차량 판매대수(직영만) |
| `units_purchased` | 매입대수 |
| `units_traded` | 플랫폼 성사 거래대수(기업 정의 원문 기록) |
| `active_listings` | 등록 매물 수. **판매량이 아니다** |
| `delisted` | 노출 종료(판매·삭제·만료 구분 불가). 판매로 간주하지 않는다 |
| `sold_marked` | 사이트가 명시한 판매완료 표시 |
| `transfer_registrations` | 이전등록 대수(사업자 간 이전 포함 여부 명시) |
| `market_share` | 분자·분모 정의가 동반될 때만 유효 |
| `period` | 집계 대상 기간(연도 `YYYY`, 회계연도는 `2024회계연도(2023.07~2024.06)` 형식) |
| `asOf` | 데이터 기준일 |
| `nature` | `official` 공식 / `third_party` 외부 자료 / `observed` 직접 관측 / `estimate` 추정 / `sample` 화면 확인용 임시 값 |

### 1.7 데이터 수집 가능성과 한계 (솔직한 현황)
- API 키를 발급하지 않으므로 OpenDART·KOSIS·공공데이터포털 **API는 사용하지 않는다**. 대신 웹 검색, 공개 페이지, 사용자가 내려받은 파일(CSV/엑셀)을 `data` 에이전트가 정리한다.
- 비상장 경쟁사(엔카·KB차차차·헤이딜러·당근)는 **사업 단위 실적이 공시되지 않을 수 있다**. 이 경우 미공개로 둔다 [확정].
- 앱 리뷰·매물·서비스 페이지 수집은 **약관 허용이 확인되기 전까지 금지** [확정]. 기본값은 `forbidden`.
- 유료 데이터(모바일인덱스·와이즈앱·Similarweb)는 계약하지 않는다 [확정]. 해당 화면은 "데이터 없음"으로 둔다.

### 1.8 데이터 소스 목록과 우선순위
조사 결과 확인된 것만 **[확인됨]**, 나머지는 **[확인 필요]**. 실제 소스 레지스트리는 `server/data/sources.json`(예정)이 기준이다.

| 티어 | 소스 | 제공(가정/확인) | 접근 | 비용 | 자동 수집 | 갱신 |
|---|---|---|---|---|---|---|
| 1 | OpenDART / DART | 공시·재무제표 [확인됨: 인증키 필요, 과거 실사 문서 git 이력] | 키 필요 → **미사용**. 공개 열람 페이지/보도 참조 | 무료 | 약관 확인 전 금지 | 분기·연 |
| 1 | 기업 IR/보도자료 | 실적 발표 PDF [확인 필요] | 웹 | 무료 | 약관·robots 확인 후 | 분기 |
| 1 | 국토부 통계누리·KOSIS·공공데이터포털 | 등록·이전등록 통계 [확인 필요] | **사용자 다운로드 파일** 우선 | 무료 | 파일 입력은 허용 | 월 |
| 2 | 한국자동차모빌리티산업협회·한국수입자동차협회·카이즈유 | 시장 통계·보도 [확인 필요] | 보도·공개 페이지 | 무료 | 확인 후 | 월 |
| 2 | 뉴스(전문 매체·일반 매체) | 제목·URL·게시일 | 웹 검색 | 무료 | 검색 결과 범위만 | 일 |
| 3 | Google Trends·네이버 데이터랩 | 검색 트렌드 [확인 필요] | 공개 페이지 | 무료 | 확인 후 | 주 |
| 3 | 앱스토어/플레이스토어 리뷰 | 공개 리뷰 [확인 필요] | 약관 확인 | 무료 | **확인 전 금지** | 일 |
| 4 | 모바일인덱스·와이즈앱·Similarweb | MAU·방문자 | 유료 | 유료 | **미사용** | - |
| 4 | Reuters·Bloomberg | 해외 동향 | 유료/약관 | - | **미사용** | - |

우선순위: **공식 구조화 데이터 > 공식 문서(PDF) > 신뢰 매체 보도 > 관측 > 추정**. 하위 신뢰 소스 값에는 `[확인 필요]` 메모를 단다.

---

## 2. 아키텍처와 워크플로우

### 2.1 실행 환경 구분 [확정]
| 환경 | 정체 | 이 프로젝트에서 |
|---|---|---|
| **A. Claude Code** | 개발·수집 에이전트(`.claude/agents`) | 구현, **데이터 수집·분석(`data` 에이전트)**, 테스트, 리뷰. 사람이 시작하는 세션 |
| **B. 런타임 앱** | 사용자 PC/서버에서 도는 Node 서버 + Vue 웹 | 데이터 제공·계산·화면. **Claude Code에 의존하지 않는다** |
| **C. 외부 스케줄러** | cron 등 [옵션, Phase 2+] | B의 수집 스크립트를 트리거만 한다 |

현 단계에서 "수집"은 A의 `data` 에이전트가 세션에서 수행하고 결과를 `server/data/*.json`에 반영한다. 런타임 LLM(API 호출)은 **Phase 3 이후 [옵션]** 이며 키가 필요하므로 지금은 설계만 한다(§5).

### 2.2 전체 구조

```mermaid
flowchart LR
  subgraph A[환경 A: Claude Code]
    L[lead] --> D[data]
    L --> F[frontend]
    L --> BE[backend]
    L --> T[tester]
    L --> R[reviewer]
  end
  D -->|검증된 JSON| DATA[(server/data/*.json)]
  subgraph B[환경 B: 런타임]
    DATA --> API[Express API<br/>조회 + derive.ts 계산]
    API --> WEB[Vue 웹 BI]
  end
  C[환경 C: cron 옵션] -.트리거.-> D
  USER((기획자)) --> WEB
```

DB(현재는 JSON 파일)가 **단일 전달 매체**다. 에이전트끼리 직접 호출하지 않고 `lead`를 거친다.

### 2.3 단계별 워크플로우 (15단계)

```mermaid
flowchart TD
  S1[1 실행 확인] --> S2[2 계획] --> S3[3 수집 실행] --> S4[4 원본 확보]
  S4 --> S5[5 정규화] --> S6[6 중복 제거] --> S7[7 출처·수치 검증]
  S7 -->|passed/warning| S8[8 저장]
  S7 -->|conflict| ESC[검증 대기·사람 확정]
  S7 -->|rejected| REJ[거부 기록]
  S8 --> S9[9 이전 데이터 비교] --> S10[10 변화·이상 감지]
  S10 -->|변화 없음| SKIP[분석 생략]
  S10 -->|변화 있음| S11[11 인사이트] --> S12[12 기획 제안]
  S12 --> S13[13 검수] --> S14[14 대시보드 반영] --> S15[15 보고서·알림]
```

| # | 단계 | 입력 | 출력 | 성공 기준 | 실패 처리 | 담당 |
|---|---|---|---|---|---|---|
| 1 | 실행 확인 | 일정/사용자 요청 | run 요청 | 유효한 run_type | 무효 요청 거부 | 코드/사람 |
| 2 | 계획 | run_type, 소스 레지스트리 | task 목록 | **허용 소스만 포함**(`unverified`/`forbidden` 제외) | 소스 없음 → 스킵+기록 | lead(판단)+코드 |
| 3 | 수집 실행 | task | 원본 | 응답 정상 | 아래 §2.5 | data/스크립트 |
| 4 | 원본 확보 | 응답 | 원본 참조(URL·위치) | 출처 URL·접근일 기록 | 저장 실패 → 재시도 | 코드 |
| 5 | 정규화 | 원본 | 표준 레코드 | 단위·기간 변환 성공 | 파싱 실패 → 값 추측 금지, `PARSE` 오류 | 코드 |
| 6 | 중복 제거 | 레코드 | 신규/중복 | 자연키 판정 | - | 코드 |
| 7 | 검증 | 레코드 | 상태 | 필수 메타 충족(V-001~015) | 상태별 §2.6 | 코드 |
| 8 | 저장 | 통과 레코드 | 데이터 반영 | 필수 필드 NOT NULL | 쓰기 실패 → 중단 | 코드 |
| 9 | 비교 | 신·구 값 | diff | - | - | 코드 |
| 10 | 변화 감지 | diff | change 이벤트 | 임계치 초과 판정 | - | 코드 |
| 11 | 인사이트 | change | `facts/analysis/hypotheses` | 근거 ID 연결 | 근거 없음 → 폐기 | **LLM/에이전트** |
| 12 | 기획 제안 | 인사이트 | proposal(draft) | 근거·KPI 가설 표기 | - | **LLM/에이전트** |
| 13 | 검수 | 산출물 | 승인/반려 | 금지 표현·수치 일치 | 반려 → 재작성 | 코드 가드+reviewer |
| 14 | 반영 | 승인 데이터 | 화면 | 화면에 값·출처·기준일 표시 | - | 코드 |
| 15 | 보고서 | 승인 데이터 | md/html | 표에 없는 수치 서술 없음 | 부분 실패 허용 | 코드+LLM |

### 2.4 run 상태 전이

```mermaid
stateDiagram-v2
  [*] --> created
  created --> planning --> collecting --> processing --> analyzing --> reviewing
  reviewing --> needs_human: 충돌·고위험
  needs_human --> publishing: 승인
  reviewing --> publishing
  publishing --> completed
  publishing --> completed_with_warnings
  collecting --> failed: 치명 오류
  processing --> failed
```
상태 전이는 코드가 강제한다. `planning_proposal` 상태(`draft→review→accepted/on_hold/rejected→in_validation→closed`)의 변경은 **사람만** 한다.

### 2.5 실패 처리 정책
| 오류 코드 | 예 | 처리 |
|---|---|---|
| `NET_*` | 타임아웃·5xx | 재시도(60s→300s→900s 백오프), 초과 시 해당 task 스킵+경고 |
| `RATE_*` | 429 | 다음 주기로 연기(재시도 금지) |
| `ACCESS_*` | 로그인·CAPTCHA·403 | **소스 `paused` 전환, 우회 금지, 사람에게 보고** |
| `PARSE_*` | 구조 변경 | 값 추측 금지, 기록 후 스킵, 수정 후 reprocess |
| `VALID_*` | 검증 위반 | 상태별 §2.6 |
| `LLM_*`/`BUDGET_*` | 스키마 실패·예산 초과 | 1회 재시도 후 코드 산출물만 발행 |
| `INFRA_*` | 저장소·디스크 | run 중단 |

### 2.6 검증 규칙 (데이터로 정의, 위반 시 상태)
| ID | 규칙 | 위반 시 |
|---|---|---|
| V-001 | 필수 메타데이터 누락 | rejected |
| V-002 | 출처·기준일 없음 | rejected |
| V-003 | 단위/기간 불명 | rejected |
| V-004 | 누적 vs 기간 실적 혼용 | rejected |
| V-005 | 허용 단위 외 | rejected |
| V-006 | 허용 범위 이탈 | rejected |
| V-007 | 급변(임계치 초과) | warning |
| V-008 | 재무 항목 간 모순 | warning |
| V-009 | 같은 정의에 값 2개 이상 | conflict(사람 확정) |
| V-010 | 정의·기준이 다른 지표 비교 | 비교 차트에서 분리 |
| V-011 | 추정치인데 산식·근거 없음 | rejected |
| V-012 | 점유율인데 분자/분모 정의 없음 | rejected |
| V-013 | 삭제/노출종료를 판매로 매핑 | rejected |
| V-014 | 개인정보 포함 | 마스킹 후 저장 |
| V-015 | 데이터가 오래됨 | warning |

임계치·허용 범위 수치는 근거 확인 전까지 **[가정]** 으로 표기하고 설정 파일로 관리한다. (과거 Python 구현의 규칙 데이터는 git 이력에 있으며 TS 포팅 시 참고한다.)

### 2.7 데이터 저장·갱신 프로세스
- **append-only 원칙** [확정]: 값이 바뀌면 이전 레코드를 덮어쓰지 않고 새 `version`을 추가, 이전 것은 `superseded`. (Phase 1 JSON에서는 `git` 이력이 보존 수단이며, 구조화 이력은 Phase 2에서 도입 — §8.1 격차 참조.)
- **자연키**: `companyId + metricId + definitionId + period + sourceId`.
- **변경 감지**: 원문 본문(정규화) 해시가 같으면 5단계 이후를 생략(`unchanged`)하고 LLM을 호출하지 않는다.
- 파서·규칙이 바뀌면 `scripts/reprocess`로 새 version을 만든다.

### 2.8 스케줄링 [옵션, Phase 2+]
| 주기 | 작업 | 보고서 |
|---|---|---|
| 일간 | 뉴스·정책 동향, 서비스 변경 확인 | 일간 인사이트 |
| 주간 | 서비스·기능 비교, 매물/가격 변화, VOC 변화 | 주간 동향 |
| 월간 | 시장 통계, 실적 비교, 트래픽 | 월간 BI 종합 |
| 분기·연 | 공시·IR 분석, 점유율, 전략 변화 | 분기/연 전략 제안 |

실제 데이터 발표 일정에 맞춰 조정한다. 현 단계는 **수동 실행**(사용자가 lead에게 요청)이다.

---

## 3. LLM과 코드의 역할 구분 [확정]

| 코드/스크립트 | LLM/에이전트 판단 |
|---|---|
| API·허용된 웹 수집, 스케줄링, 파일 생성 | 비정형 문서 해석, 뉴스·보도자료 요약 |
| 정규화, **수치·성장률·영업이익률 계산**(`derive.ts`) | 경쟁사 전략 분석, 서비스 차별화 요소 발굴 |
| 중복 제거, 검증(V-규칙), 저장 | 리뷰 의미 분류(VOC) |
| 화면 캡처, DOM/이미지 diff | UI/UX 변경 해석(diff 판정은 코드) |
| 차트 데이터 생성, 로그, 재시도, 알림 | 원인 가설, 개선·신규 사업 제안, 우선순위 근거 |

보조 원칙: LLM은 수치를 새로 쓰거나 계산하지 않는다. 최종 우선순위 점수는 코드 산식이 계산한다. LLM 출력은 가드(스키마·금지 표현·수치 일치)를 통과해야 저장·발행한다.

**LLM 판단 ID (Phase별)**: J1 수치 추출 보조 · J2 뉴스 사건 분류·요약 · J3 서비스/UI 변경 해석 · J4 리뷰 분류 · J5 데이터 충돌 판단 · J6 인사이트 · J7 기획 제안 · J8 온디맨드 질의 계획(템플릿 쿼리만) · J9 보고서 서술.

---

## 4. 에이전트 구조

### 4.1 11개 후보의 정리 결과 [확정]
요구된 11개 후보를 비용·복잡도 기준으로 **개발용 에이전트 6개 + 런타임 역할(예정)** 로 재편했다. 수집·계산·검증·저장·알림은 에이전트가 아니라 코드다.

| 후보 | 결정 | 이유 |
|---|---|---|
| auto-bi-orchestrator | → `lead` | 작업 분해·위임·취합 |
| corporate-performance / market-research / traffic / industry-trend | → `data` (수집·분석 통합) | 모두 "출처 있는 수치·소식을 모아 정리"라 하나로 충분 |
| vehicle-listing / competitor-analysis / ux-benchmark | → `data` + 수집 스크립트(Phase 2) | 약관 확인 선행. 규칙 기반 부분은 코드 |
| voc-analysis | → 런타임 역할 `voc-analyst` (Phase 2, [옵션]) | 의미 분류는 LLM |
| service-planning | → 런타임 역할 `planning-strategist` (Phase 3, [옵션]) | 판단 영역 |
| data-validation | → **코드(validator)** + `reviewer` | 규칙 기반이므로 LLM 불필요 |
| report-generation | → 코드 템플릿 + (선택) LLM 서술 | 표 렌더링은 코드 |

### 4.2 개발용 에이전트 [현재] (`.claude/agents/*.md`)
| 이름 | 책임 | 도구 | 권한·금지 |
|---|---|---|---|
| `lead` | 요청 분석, 작업 패키지 분해·위임, 결과 취합·보고 | Agent(하위 5), 읽기, Bash | 직접 대량 구현 금지, 크롤링 금지. `claude --agent lead`로 메인 실행 |
| `data` | **웹 검색·크롤링(전담)**, 분석, `server/data/*.json` 입력, 출처·기준일 점검 | 읽기·수정·Bash·WebSearch | 약관·robots 확인 후만 접속, 차단 우회 금지, 값 추측 금지(미공개 유지) |
| `frontend` | `web/` 화면·컴포넌트·SCSS·라우터·차트 | 읽기·수정·Bash | 서버·데이터 수정 금지, 새 라이브러리는 승인 후 |
| `backend` | `server/src/` API·타입·`derive.ts` | 읽기·수정·Bash | 외부 사이트 호출 코드 금지, DB·인증 임의 추가 금지 |
| `tester` | Jest 테스트, lint/typecheck/build 검증 | 읽기·수정·Bash | 테스트 삭제·스킵으로 통과시키기 금지 |
| `reviewer` | CLAUDE.md·데이터 규칙 점검 | 읽기·Bash(읽기용) | **파일 수정 금지** |

하위 에이전트는 서로 직접 호출하지 않고 항상 `lead`를 거친다. 위임 프롬프트에는 목표·파일 경로·규칙·완료 기준을 적는다(하위는 대화를 볼 수 없다).

### 4.3 런타임 LLM 역할 (Phase 2~3, [옵션] — API 키·예산 확정 후)
| 역할 | 책임 | 모델 등급 | 출력 |
|---|---|---|---|
| `intel-analyst` | J1·J2·J3·J6 | 경량/중간 | 스키마 JSON(`facts/analysis/hypotheses`) |
| `voc-analyst` | J4 분류. 빈도 집계는 코드 | 경량 | 분류 라벨(분류 체계 밖은 `other`) |
| `planning-strategist` | J7 기획 제안(`draft`만 생성) | 상위 | `planning_proposal` |
| `report-writer` | J9 서술(표에 없는 수치 금지) | 중간 | md |

공통: 호출 전 개인정보·비밀값 필터(egress), 호출 후 가드(스키마·금지 표현·수치-근거 일치), 모든 호출 기록(역할·모델·프롬프트 버전·입력 해시·토큰·비용). 동일 입력 해시는 캐시. 모델은 하드코딩하지 않고 설정으로 지정한다.

### 4.4 에이전트 간 데이터 전달
- 매체는 **파일(JSON)**. 에이전트는 서로의 대화 대신 `server/data/*.json`·API 계약(`types.ts`)으로 소통한다.
- 위임 payload = `{목표, 입력 경로, 규칙, 완료 기준}`. 결과 = `{변경 파일, 검증 결과, 남은 문제}`.
- 서버·웹 응답 타입(`server/src/types.ts` ↔ `web/src/types/api.ts`)은 **같은 모양**을 유지한다.

---

## 5. 구현 스펙 (구조 개요)

### 5.1 폴더 구조 [현재 + 예정]
```
AUTO_BI_MASTER_PLAN.md   CLAUDE.md   README.md
.claude/agents/          lead · data · frontend · backend · tester · reviewer
web/                     Vue 3 + TS + Vite + SCSS
  src/views/             라우트 페이지        src/components/  모든 컴포넌트(도메인별 하위 폴더)
  src/components/charts/ 차트 섹션           src/composables/ useAsync 등
  src/api/client.ts      API 래퍼(유일한 fetch 진입점)   src/types/api.ts
  src/styles/            _variables.scss, main.scss      src/utils/  format·colors·sources
server/
  src/index.ts           라우트     src/derive.ts  파생 지표(계산은 여기만)
  src/data.ts            JSON 로더  src/types.ts
  data/                  companies · metrics · observations · timeline  (.json)
  data/sources.json      [현재] 소스 레지스트리 27건(전부 unverified, 약관 미확인)
  data/runs.json         [현재] 수집 실행 이력(현재 빈 배열)
  data/definitions.json  [예정] 지표 정의
scripts/collect/         [예정] 허용된 소스의 수집 스크립트(data 에이전트 전담)
scripts/reprocess/       [예정]
docs/sources/            [예정] 소스별 실사 문서
docs/decisions/          [예정] ADR
reports/                 [예정] 생성된 보고서
```

### 5.2 기술 스택과 선정 이유 [확정]
| 영역 | 선택 | 이유 |
|---|---|---|
| 프론트 | Vue 3 + TypeScript + Vite + SCSS | 사용자의 주력 스택, 타입 안정성 |
| 차트 | Chart.js(vue-chartjs) | 가볍고 충분. 복잡해지면 ECharts [옵션] |
| 린트·테스트 | ESLint 9, **Jest + Testing Library** | 사용자 지정. Vite 기본은 Vitest이나 요구에 따라 Jest(설정 필요) |
| 백엔드 | Node 20+ , Express 5, TypeScript | 프론트와 같은 언어로 학습 비용 최소화 |
| 저장 | JSON 파일 → (필요 시) SQLite [옵션] | 인프라 비용 0, git으로 이력 보존. 이력·동시성 요구가 생기면 SQLite 전환 |
| 수집 | Node 스크립트 + `data` 에이전트 | 키 없이 동작, 약관 준수 통제 용이 |
| 스케줄 | 수동 → cron [옵션] | 초기 비용 0 |
| 패키지 | npm workspaces | 단일 저장소 관리 |

### 5.3 CLAUDE.md 핵심 섹션 [현재]
1 프로젝트 · 2 기술 스택 · 3 폴더 구조 · 4 명령어 · 5 **데이터 규칙** · 6 외부 사이트·개인정보·비밀값 · 7 코딩 규칙 · 8 기업/지표/값 추가 · 9 하지 말 것 · 10 개발용 에이전트.

### 5.4 스킬·스크립트 목록 [예정]
| 이름 | 역할 | 호출 조건 |
|---|---|---|
| skill `add-source` | 소스 실사 문서 작성 → 레지스트리 등록(`unverified`→`verified`) | 새 수집처 추가 시. **실사 전 수집기 금지** |
| skill `add-company` | `companies.json` 추가 + 색상 변수 + 뉴스 별칭 | 신규 분석 기업 |
| skill `add-metric` | 지표 정의·단위·기간 유형·비교 가능 그룹 | 신규 지표 |
| skill `fix-collector` | 구조 변경으로 깨진 수집 스크립트 수정, 실패 픽스처 추가 | `PARSE_*` 오류 |
| skill `data-incident` | 잘못된 수치 발견 시 정정·원인·재발 방지 | 오류 신고 |
| `scripts/collect/<source>.ts` | 소스별 수집(`fetch/parse/healthcheck`) | data 에이전트가 실행 |
| `scripts/reprocess` | 규칙·파서 변경 후 재처리 | 규칙 변경 |

### 5.5 데이터 구조 개요
**엔티티(Phase 1은 JSON, 키 필드만)**

| 엔티티 | 핵심 필드 | 관계 |
|---|---|---|
| `Company` | id, name, type(사업 모델), description | 1:N Observation, TimelineItem |
| `Metric` | id, label, unit, description(정의), scope(company/market) | 1:N Observation |
| `Observation` | companyId, metricId, period, value\|null, asOf, source{name,url}, nature, note | N:1 Company, Metric |
| `TimelineItem` | id, companyId, date, category, title, summary, source, nature | N:1 Company |
| `Derived`(계산 결과) | companyId, kind, period, value\|null, reason, inputs[] | Observation에서 계산 |
| `Source`(예정) | id, tier, tos_status, robots_checked_at, status | 1:N Observation |

### 5.6 §9 메타데이터 요건 대비 현재 격차 (솔직한 현황)
요구 메타데이터 중 **현재 JSON에 있는 것**: 기업, 지표, 수치·단위(metric), 기간, 기준일, 출처명·URL, 성격(nature), 메모(note).
**없는 것(Phase 1 후반~2에서 추가)**: 고유 ID, 사업 모델(Company에 있음, 관측에 비정규화 필요 없음), 지표 정의 ID, 발표일, 수집 일시, 원본 참조 위치(`source_locator`), 수집 방식, 검증 상태, 추정 산식·근거, 수정 이력(version/supersedes).
→ 작업 패키지 **WP-D2(데이터 계약 확장)** 로 처리하고, 마이그레이션은 기존 JSON을 깨지 않도록 선택 필드로 먼저 추가한다.

### 5.7 API 구조 [현재 5개 + 예정]
| 엔드포인트 | 설명 | 상태 |
|---|---|---|
| `GET /api/health` | 상태 | 현재 |
| `GET /api/companies` · `/api/metrics` | 마스터 | 현재 |
| `GET /api/observations?metric&company&period` | 수치 | 현재 |
| `GET /api/derived?kind&company` | 서버 계산(YoY·영업이익률), 근거 입력 포함 | 현재 |
| `GET /api/timeline?company&category` | 뉴스·변경(최신순) | 현재 |
| `GET /api/sources?status&tier` | 소스 레지스트리. `autoCollect`는 서버가 `status=verified ∧ tosStatus=allowed ∧ robotsCheckedAt 존재`일 때만 true로 계산(JSON 값은 무시) | 현재 |
| `GET /api/runs` | 수집 이력(최신순). 현재는 수집 실행 이력이 없어 빈 배열 | 현재 |
| `GET /api/matrix` | 기업×기능 비교 매트릭스 | 예정(Phase 2) |
| `GET /api/proposals` | 기획 제안(읽기 전용; 상태 변경은 사람) | 예정(Phase 3) |

규칙: 모든 GET은 선택 조건 쿼리, `null`은 그대로 전달, 계산은 `derive.ts`에서만, 새 엔드포인트는 `types.ts`에 응답 타입을 먼저 정의한다.

### 5.8 산출물 형식
| 산출물 | 형식 | 위치 |
|---|---|---|
| 수치·뉴스 | JSON | `server/data/` |
| 비교·내보내기 | CSV [예정] | `reports/` |
| 보고서 | Markdown(+HTML) [예정] | `reports/daily|weekly|monthly/` |
| 소스 실사 | Markdown | `docs/sources/` |
| 결정 기록(ADR) | Markdown | `docs/decisions/` |

### 5.9 환경변수·인증정보
- 현재 **키가 필요 없다** [확정]. `.env`는 쓰지 않으며, 필요해지면 `.env`(git 제외)+`.env.example`(키 이름만).
- **`.env` 커밋 절대 금지**. 비밀값은 코드·JSON·로그·프롬프트에 넣지 않는다. 외부 LLM에는 공개 데이터만 보낸다.

### 5.10 로그·오류·테스트·비용
- **로그**: JSON Lines, 공통 필드 `run_id, task_id, source_id, company_id, stage, level, duration_ms, error_code`. 키·토큰 패턴 마스킹.
- **오류 코드**: `NET_ RATE_ ACCESS_ PARSE_ VALID_ LLM_ BUDGET_ INFRA_`. 예외를 삼키지 않고 부분 실패는 `completed_with_warnings`.
- **테스트(Jest + Testing Library)**:

| 레벨 | 대상 | 통과 기준 |
|---|---|---|
| 단위 | `derive.ts`(경계값·null 처리), 포맷 함수, 검증 규칙 | 계산 함수 커버리지 90%+ |
| 컴포넌트 | `null`→"미공개", 출처·기준일 표시, `sample` 배지, 비-http 링크 비링크 | 위반 0 |
| 데이터 계약 | JSON 파일의 필수 필드, `nature`·`period` 형식 | 위반 0 |
| 통합 | API 응답 스키마 | 타입 일치 |
| 수동 감사 | 화면 수치 ↔ 원문 샘플 대조(월 1회) | 오류율 0%, 발견 시 `data-incident` |

- **비용**: 인프라 0(로컬/무료 호스팅), 런타임 LLM은 Phase 3 이후 예산 상한(80% 시 경량 모델·비필수 단계 축소, 100% 시 LLM 단계 중단)을 설정으로 관리한다. 변경 없는 데이터는 LLM을 호출하지 않는다.

### 5.11 확장·유지보수
기업·지표·소스·주기·페이지는 **설정/데이터 파일로 확장**(코드 수정 불필요). 코드 수정이 필요하면 설계 결함으로 보고 설계서를 먼저 갱신한다. 저장소 전환(JSON→SQLite)은 ADR로 결정한다.

---

## 6. BI 메뉴(IA)와 프론트엔드 화면 구조

공통 규칙: 모든 수치에 **출처·기준일·데이터 성격** 표시, `null`은 "미공개"(0 아님), 로딩·에러·빈 상태 처리, 샘플은 배지·배너로 구분, 계산은 서버 값을 그대로 표시.

| # | 메뉴(경로) | 목적 | 주 사용자 | 핵심 지표 | 데이터 소스 | 주요 기능 | 연계 | 구현 상태 | Phase |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 종합 대시보드 `/` | 오늘 봐야 할 변화 한 화면 | 기획자 | 최근 변화·핵심 지표 요약 | observations·derived·timeline | KPI 카드, 최근 뉴스, 변화 알림 | 2~9 요약 링크 | ⬜ (현재 `/`→`/compare` 리다이렉트) | 1 |
| 2 | 기업 실적 분석 `/performance` | 기업별 실적 비교 | 전략 | 매출·영업이익·영업이익률·YoY | observations·derived | 비교 표, 막대·추이·증감률 차트 | 1, 3, 5 | ✅ `/compare`+`/dashboard` 일부 | 1 |
| 3 | 중고차 시장 분석 `/market` | 시장 규모·거래량 추이 | 전략 | 거래량, 이전등록, 신차 대비 | observations(scope=market) | 추이 차트(지표별 분리) | 2, 9 | 🔶 차트 일부 | 1 |
| 4 | 경쟁사 매물 분석 `/listings` | 매물 수·가격 변화 | 기획·전략 | active_listings, 신규, sold_marked, 가격 | 관측(약관 확인 후) | 추이, 가격 분포 | 2, 6 | ⬜ | 2 |
| 5 | 트래픽·사용자 `/traffic` | MAU·검색량 | 전략 | MAU, 방문자, 검색 트렌드 | 공개 지표(유료 미사용) | 추이·비교 | 2 | ⬜ | 2 |
| 6 | 경쟁사 서비스 분석 `/services` | 기능 지원 여부 비교 | 기획 | 기능 매트릭스, 신규 기능 | 서비스 페이지·뉴스 | 기업×기능 매트릭스, 변경 이력 | 7, 9, 10 | ⬜ | 2 |
| 7 | UI/UX 벤치마킹 `/ux` | 화면 변경·여정 비교 | 기획 | 변경 이력(실변경/cosmetic 구분) | 캡처(약관 확인 후) | 전후 비교, 여정 | 6, 8 | ⬜ | 2 |
| 8 | 고객 VOC `/voc` | 불편·만족 파악 | 기획 | 분류별 빈도·추이 | 공개 리뷰(약관 확인 후) | 분류 차트, 대표 문장(비식별) | 6, 10 | ⬜ | 2 |
| 9 | 산업·기술 동향 `/trends` | 뉴스·정책·투자 | 전략·기획 | 이벤트 분류별 건수 | 뉴스(제목·URL·게시일) | 타임라인, 필터 | 1, 6 | ✅ `/timeline` | 1 |
| 10 | AI 기획 제안 `/proposals` | 근거 연결된 제안 | 기획 | 우선순위(코드 산식) | 인사이트·VOC·경쟁사 | 제안 카드, 근거 보기(상태 변경은 사람) | 모두 | ⬜ | 3 |
| 11 | 보고서·자료실 `/reports` | 일/주/월 보고서 열람 | 모두 | - | reports/ | 목록·열람·다운로드 | 1 | ⬜ | 1 |
| 12 | 데이터 소스 관리 `/sources` | 소스 상태·약관 확인 | 운영자 | status, tos_status, robots 확인일 | sources.json | 목록·상태 표시(읽기 전용) | 13 | ⬜ | 1 |
| 13 | 자동화 관리 `/automation` | 수집 실행 이력·오류 | 운영자 | run 상태, 오류 코드 | runs | 이력·재실행 안내 | 12 | ⬜ | 2 |

메뉴 간 연계: 모든 수치·뉴스에서 **근거 보기(출처)** 로 이동, 대시보드 카드 → 상세 메뉴, 기획 제안 → 근거 observation/뉴스/VOC 링크.

---

## 7. 프론트엔드 작업 패키지 (하위 에이전트 구현 가이드) ★

`lead`가 아래 패키지를 `frontend`(및 필요 시 `backend`/`data`)에 **독립 단위로 위임**한다. 충돌을 막기 위해 **파일 소유권**을 둔다.

### 7.1 공통 원칙
1. **API 계약 먼저**: 화면 작업 전에 `backend`가 `types.ts`에 응답 타입을 정의하고 엔드포인트를 제공한다. 데이터가 없으면 `data`가 샘플(`nature: sample`)이 아니라 **미공개 `null` 구조**를 먼저 만든다.
2. **공유 파일은 WP-F0만 수정**: `styles/`, `api/client.ts`, `types/api.ts`, `router.ts`, 공통 컴포넌트. 다른 WP는 공유 파일 수정이 필요하면 `lead`에 요청한다.
3. **각 WP는 자기 폴더만 소유**: `web/src/views/<Name>View.vue` + `web/src/components/<domain>/`.
4. 모든 컴포넌트는 `web/src/components/` 아래(CLAUDE.md), TypeScript strict, SCSS 변수, 로딩·에러·빈 상태, 접근성(`th scope`, 색만으로 의미 전달 금지).
5. WP마다 **Jest 테스트 포함**(데이터 표시 규칙). 완료 전 `lint → typecheck → build → (test)` 통과 + 화면 확인.
6. 순서: **Wave 0**(F0·B0) → **Wave 1**(페이지 병렬) → **Wave 2**(tester·reviewer).

### 7.2 Wave 0: 공통 기반
| WP | 담당 | 내용 | 완료 기준 |
|---|---|---|---|
| **WP-F0** 디자인 시스템·레이아웃 | frontend | `_variables.scss` 토큰 정리, 사이드/상단 내비게이션(§6 메뉴 구조), 공통 컴포넌트: `DataCell`(값+출처+기준일+성격), `NatureBadge`, `StatusBadge`, `SourceLink`, `EmptyState`, `FilterBar`, `PageHeader`, `ChartSection` | 모든 공통 컴포넌트가 null/미공개·샘플·http 링크 규칙을 테스트로 고정 |
| **WP-B0** API 계약 | backend | `GET /api/sources`·`/api/runs` 응답 타입과 빈 구조 제공, 기존 API 응답 타입 문서화 | 타입 동기화(`server/types.ts`↔`web/types/api.ts`), curl 확인 |
| **WP-D1** 소스 레지스트리 | data | `server/data/sources.json` 작성: 모든 소스 `unverified`/`tos_status: unknown` 시작, 확인된 것만 갱신 | 확인 안 된 값은 `[확인 필요]`, 허용 없는 소스는 자동 수집 금지 표기 |
| **WP-D2** 데이터 계약 확장 | data+backend | §5.6 격차 필드를 **선택 필드**로 추가(`observationId`, `definitionId`, `publishedAt`, `collectedAt`, `sourceLocator`, `collectionMethod`, `validationStatus`, `version`, `supersedesId`), 기존 값 호환 | 기존 화면 무변경, 데이터 계약 테스트 통과 |

### 7.3 Wave 1: 페이지 패키지 (병렬)
| WP | 화면 | 소유 파일 | 사용 API | 구현 내용 | 완료 기준(DoD) |
|---|---|---|---|---|---|
| **WP-F1** | 종합 대시보드 | `views/HomeView.vue`, `components/home/*` | observations·derived·timeline | 핵심 KPI 카드(케이카 vs 경쟁사 요약), 최근 뉴스 5건, 데이터 신선도(최신 asOf), "변화 알림" 영역(derived 변화) | 값 없는 카드는 "미공개", 카드마다 출처·기준일, 링크로 상세 이동 |
| **WP-F2** | 기업 실적 분석 | `views/PerformanceView.vue`, `components/performance/*` (현 `CompareView`/`charts/*` 이관) | observations·derived | 비교 표+막대+추이+YoY+영업이익률, 기준(연결/별도/회계연도) 배지·메모 표시 | 기준이 다른 값 비교 경고(V-010), 계산 불가 사유 표시 |
| **WP-F3** | 시장 분석 | `views/MarketView.vue`, `components/market/*` | observations(market) | 지표별 분리 차트, 정의 설명, 점유율 영역은 "분자·분모 정의 확인 전 미산출" 안내 | 정의 다른 지표 한 차트 합치지 않음, y축 0 시작 |
| **WP-F4** | 뉴스·동향 | `views/TrendsView.vue`, `components/news/*` (현 `/timeline` 확장) | timeline | 기업·분류·기간 필터, 이벤트 분류(투자·서비스·정책·실적), 검색 | 제목 링크 http/https만, 요약은 자체 요약 안내, 원문 장문 인용 없음 |
| **WP-F5** | 보고서·자료실 | `views/ReportsView.vue`, `components/reports/*` | reports(예정) | 일/주/월 보고서 목록·열람(md 렌더), 표의 값은 API 값 그대로 | 보고서 내 수치는 출처 링크 포함 |
| **WP-F6** | 소스 관리 | `views/SourcesView.vue`, `components/sources/*` | sources | 소스 목록, `status`/`tos_status`/robots 확인일 배지, 자동 수집 허용 여부 표시(읽기 전용) | `unverified`·`forbidden`은 "자동 수집 안 함" 명시 |
| **WP-F7** | 자동화 관리 | `views/AutomationView.vue`, `components/automation/*` | runs | 실행 이력·상태·오류 코드·경고 | 에러 코드 의미 안내, 재실행은 안내만(실행 버튼 없음) |

### 7.4 Phase 2~3 패키지 (선행 조건 충족 시)
| WP | 화면 | 선행 조건 |
|---|---|---|
| WP-F8 매물 분석 | `/listings` | 소스별 약관 허용 확인 + 수집 스크립트 + V-013 반영 |
| WP-F9 트래픽 | `/traffic` | 무료 공개 지표 확인 (유료 미사용) |
| WP-F10 서비스 매트릭스 | `/services` | 기업×기능 데이터 구조(`feature`) + 수집 |
| WP-F11 UX 벤치마킹 | `/ux` | 캡처 약관 확인, diff 코드 구현 |
| WP-F12 VOC | `/voc` | 리뷰 수집 약관 확인, 분류 체계(taxonomy) |
| WP-F13 기획 제안 | `/proposals` | 인사이트 근거 연결, KPI는 가설 표기, 상태 변경은 사람 |

### 7.5 위임 프롬프트 템플릿 (lead가 사용)
```
[WP-Fx] <화면명> 구현
- 목표/DoD: (위 표의 완료 기준)
- 소유 파일: (위 표). 이 외 파일은 수정하지 말고 필요하면 보고
- API: (엔드포인트와 types.ts의 타입 이름)
- 규칙: CLAUDE.md §5(데이터 규칙)·§7(코딩 규칙) 준수, 미공개=null, 출처·기준일 표시
- 검증: npm run lint, typecheck, build, (test) → 결과를 그대로 보고, 화면 스크린샷 1장
- 금지: 새 라이브러리, 서버/데이터 파일 수정, 커밋·푸시
```

---

## 8. 보고서와 인사이트 생성 기준

### 8.1 보고서
| 보고서 | 구성 | 생성 방식 |
|---|---|---|
| 일간 | 신규 뉴스·서비스 변경, 데이터 변화, 확인 필요 항목 | 코드 표 + (선택) 서술 |
| 주간 | 기능 비교, 매물·가격·VOC 변화, 개선 과제 후보 | 코드 표 + LLM 서술 [옵션] |
| 월간 | 시장 통계, 기업별 성과 비교, 사업 기회 | 코드 표 + LLM 서술 [옵션] |

원칙: **표에 없는 수치는 서술하지 않는다.** 변경이 없으면 "변경 없음"만 기록하고 분석하지 않는다.

### 8.2 기획 제안 스키마 (`planning_proposal`, Phase 3)
기획 과제명 · 배경 · 시장·경쟁사 근거(observation/뉴스 ID) · 관련 VOC · 문제 정의 · 타깃 · 제안 기능 · 사용자 시나리오 · 요구사항 · 기대 효과(**가설 표기**) · KPI(**가설·측정 제안**) · 검증 방법 · 구현 난이도 · 사업 영향도 · **우선순위(코드 산식)** · 위험·추가 확인 · 출처.
규칙: 사실/분석/가설/제안 필드 분리, 개선율·예상 매출을 확정하지 않음, LLM은 `draft`만 생성하고 상태 변경은 사람만 한다.

---

## 9. 로드맵

| Phase | 목표 | 구현 범위 | 선행 조건 | 우선순위 | 완료 기준 | 주요 위험 |
|---|---|---|---|---|---|---|
| **1 MVP** [진행 중] | 5개사 공개 실적·시장·뉴스를 근거와 함께 보여준다 | WP-F0~F7, WP-B0, WP-D1~D2, 뉴스·실적 입력, 기본 대시보드, 일간/주간 보고서(수동) | 소스 레지스트리, 데이터 계약 | 데이터 계약 > 검증 > 화면 > 보고서 | 모든 표시 수치에 출처·기준일, 미공개 처리, Jest·lint·build 통과, 소스 `verified` 목록 | 공개 데이터 부족, 비상장사 미공개, 키 없는 수집의 한계 |
| **2 분석 고도화** | 변화를 추적한다 | 매물 추적, 트래픽, VOC, UI/UX 변경 감지, 기업 비교 매트릭스(WP-F8~F13 일부) | 소스별 **약관 허용 확인**, 수집 스크립트·픽스처 | 약관 확인 > 수집 안정성 > 화면 | 소스별 허용 근거 기록, 수집 성공률·파서 회귀 테스트 | 약관 금지, 구조 변경, 개인정보 |
| **3 기획 자동화** | 근거 있는 제안을 만든다 | 인사이트·기획 제안, 사용자 여정, KPI·검증 계획, 산출물 생성 | 런타임 LLM 예산·키 결정(Q13), 골든셋 | 근거 연결 > 가드 > 품질 | 제안 100%에 근거 ID, 근거 없는 수치 0건 | 비용, 환각, 일반화 오류 |
| **4 확장** | 해외·타 산업·맞춤 | 해외 경쟁사, 벤치마킹, 사용자별 대시보드·알림, SaaS 가능성 검토 | 1~3 안정화 | 낮음 | 별도 ADR | 범위 팽창, 유료 데이터 |

---

## 10. 가정 및 추가 검토 항목

| # | 항목 | 유형 | Phase |
|---|---|---|---|
| Q1 | 공개 통계(통계누리·KOSIS 등)의 파일 제공 범위·갱신 시점 | 확인 필요 | 1 |
| Q2 | 경쟁사 서비스 페이지 관측·캡처 허용 여부(약관·robots) | 확인 필요 | 2 |
| Q3 | 매물 데이터 관측 허용 범위(확인 전 `forbidden`) | 확인 필요 | 2 |
| Q4 | 앱 리뷰 수집 공식 경로·약관 | 확인 필요 | 2 |
| Q5 | 비상장 경쟁사 사업 단위 실적 공시 여부 | 확인 필요 | 1 |
| Q6 | 이전등록 통계의 사업자 거래 포함 범위(점유율 분모) | 확인 필요 | 1 |
| Q7 | 유료 데이터(모바일인덱스 등) | **사용 안 함 [확정]** | - |
| Q8 | 저장소를 JSON에서 SQLite로 전환할 시점 | 의사결정 | 2 |
| Q9 | 런타임 LLM 사용 여부·월 예산 | 의사결정 | 3 |
| Q10 | 보고서 수신·발송 방식(알림 채널) | 의사결정 | 1 |
| Q11 | 우선순위 산식·기획 제안 평가 기준 | 의사결정 | 3 |
| Q12 | 배포 방식(로컬 vs 무료 호스팅) | 의사결정 | 1 |
| 해당 없음 | 사내 법무·보안 승인, 사내 SSO·메신저, 케이카 내부 데이터 연동 | 개인 프로젝트 | - |

---

## 11. 현재 구현 현황 (2026-12-08)

| 영역 | 상태 |
|---|---|
| 화면 | `/compare`(기업 비교 표) · `/dashboard`(막대·추이·YoY·영업이익률·시장 5종) · `/timeline`(뉴스 카드 9건) |
| API | health·companies·metrics·observations·derived·timeline·sources·runs |
| 데이터 | 실제 입력: 케이카 매출·영업이익(2022·2024·2025), 엔카 2024회계연도, 헤이딜러 2025(별도), 시장 거래량 2종, 뉴스 9건. **그 외는 미공개 `null`**. 이용자 수·매물 수는 샘플 |
| 에이전트 | lead·data·frontend·backend·tester·reviewer 정의 완료 |
| 미구현 | Jest 설정, 데이터 계약 확장(WP-D2), 홈·보고서·소스·자동화 화면, 수집 스크립트, 스케줄러 |

### 11.1 다음 작업 제안 순서
1. WP-F0·B0·D1(공통 기반)  2. Jest 설정 + `derive.ts`·표시 규칙 테스트  3. WP-D2(데이터 계약 확장)  4. WP-F1·F2·F3·F4·F6 병렬  5. 일간 보고서(수동) WP-F5.

---

## 12. 설계서 작성 원칙 (준수 점검)
코드는 작성하지 않음 · 구조·책임·인터페이스·완료 기준 정의 · 불필요한 멀티 에이전트 지양(11→6) · 최소 비용 · 점진 확장 · 소스·기업·지표·주기를 설정 파일로 관리 · 기술 스택은 요구에 따라 선정 · Claude Code(A)·런타임(B)·스케줄러(C) 구분 · 미확정은 가정/확인 필요 · 본문 한국어, 이름은 영문 · **단일 파일**.

---

## 15. 변경 이력

| 버전 | 날짜 | 내용 |
|---|---|---|
| v0.1.x | 2026-12-08 | (폐기) Python·PostgreSQL·FastAPI 기반 초안. git 이력에 보존 |
| v0.2.1 | 2026-12-08 | `design` 에이전트 추가(디자인 토큰·Figma 명세), `GET /api/sources`·`/api/runs`와 소스 레지스트리(WP-B0·WP-D1) 완료 반영 |
| **v0.2.0** | 2026-12-08 | **전면 재작성**: 기술 스택을 Vue·TypeScript·SCSS·ESLint·Jest + Node(Express)·JSON으로 변경, API 키·DB 없이 가능한 범위로 재정의, 11개 에이전트 후보를 개발용 6개+런타임 역할로 재편, 데이터 수집을 `data` 에이전트 전담으로 명시, 프론트 작업 패키지(WP) 추가, 현재 구현과 목표 메타데이터의 격차를 명시 |
