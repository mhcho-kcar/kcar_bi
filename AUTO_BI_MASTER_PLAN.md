# AUTO_BI_MASTER_PLAN

> 중고차 산업 BI(Business Intelligence) 플랫폼 및 에이전트 시스템 통합 설계서
> 문서 버전: v0.1 (초안) · 작성일: 2026-12-08 · 대상 독자: 케이카 서비스 기획팀, 구현 담당(Claude Code)

---

## 0. 문서 사용법

### 0.1 이 문서의 역할

- Claude Code가 후속 구현을 진행할 때 **단일 기준 문서(Single Source of Truth)** 로 참조한다.
- 구현 코드는 포함하지 않는다. 구조, 책임, 인터페이스, 완료 기준만 정의한다.
- 구현 중 이 문서와 다른 결정을 내리면 해당 절에 `변경 이력`을 남기고 문서를 먼저 갱신한다.

### 0.2 표기 규칙

| 표기 | 의미 |
|---|---|
| **[확정]** | 본 설계에서 채택한 결정 |
| **[가정]** | 설계 전제로 두었으나 검증되지 않은 사항 |
| **[확인 필요]** | 구현 전 반드시 사실 확인(약관, API, 가격, 법무 등)이 필요한 사항 |
| **[옵션]** | 대안이 있으며 Phase 진행 중 재선택 가능 |
| `code_name` | 파일명, 에이전트명, 함수명, 데이터 필드명 (영문) |

### 0.3 설계 핵심 원칙 요약

1. **코드가 먼저, LLM은 판단만.** 수집, 계산, 중복 제거, 저장, 스케줄링은 코드로 처리한다. LLM은 비정형 해석과 기획 판단에만 쓴다.
2. **에이전트는 최소화.** 후보 11개 에이전트를 런타임 LLM 역할 5개와 코드 수집기로 재편한다(§2.3).
3. **수치는 반드시 출처와 함께.** 출처, 기간, 정의, 데이터 성격(공식/외부조사/관측/추정)이 없는 수치는 저장 단계에서 거부한다.
4. **관측은 사실이 아니다.** 매물 삭제를 판매로, 일부 리뷰를 전체 고객 의견으로 간주하지 않는다.
5. **변경이 없으면 분석하지 않는다.** 콘텐츠 해시로 변경을 감지하고, 변경분에만 LLM을 호출한다.
6. **설정으로 확장한다.** 기업, 소스, 지표, 주기는 YAML 설정 파일로 관리하고 코드 수정 없이 추가한다.

---

## 1. 작업 컨텍스트

### 1.1 프로젝트 배경 및 목적

**배경**

- 국내 중고차 시장은 직영 판매(케이카), 매물 중개(엔카, KB차차차), 경매·내차팔기(헤이딜러), 개인 간 직거래(당근), 완성차 인증중고차(현대·기아) 등 사업 모델이 빠르게 분화되고 있다.
- 서비스 기획자는 경쟁사 서비스 변경, 시장 통계, 고객 불만을 여러 사이트에서 수작업으로 확인하고 있어 **파악이 늦고, 근거가 흩어지며, 수치의 정의가 일관되지 않는다.**

**목적**

- 국내외 중고차 산업의 정량·정성 데이터를 자동으로 **수집 → 정규화 → 검증 → 저장 → 비교 → 해석**한다.
- 케이카 서비스 기획자가 시장 및 경쟁사 변화를 지속적으로 파악하고, **근거가 연결된** 서비스 개선 및 신규 사업 기획안을 도출하도록 지원한다.

**비목표(Non-goals)**

- 케이카 내부 운영 데이터(매출 원장, 고객 DB) 분석 플랫폼이 아니다. 내부 데이터 연동은 Phase 4 이후 별도 검토한다.
- 실시간(초 단위) 시세 서비스가 아니다. 최소 갱신 단위는 일(日)이다.
- 외부 사이트의 접근 제한을 우회하는 수집 도구가 아니다.

### 1.2 주요 사용자 및 사용 시나리오

| 사용자 | 주요 목적 | 주 사용 메뉴 | 사용 빈도 |
|---|---|---|---|
| 서비스 기획자 (Primary) | 경쟁사 기능 변화 파악, VOC 근거 확보, 기획안 작성 | 경쟁사 서비스, UI/UX, VOC, AI 기획 제안 | 매일 |
| 사업전략/경영기획 | 시장 규모, 점유율, 경쟁사 실적 비교 | 종합 대시보드, 기업 실적, 시장 분석 | 주간·월간 |
| 경영진 | 핵심 변화 요약, 위험·기회 | 종합 대시보드, 보고서 | 주간·월간 |
| 마케팅 | 브랜드 검색량, 앱 순위, 프로모션 | 트래픽, 경쟁사 서비스 | 주간 |
| 데이터 운영 담당 (Admin) | 수집 상태, 검증 큐, 소스 관리 | 데이터 소스 관리, 에이전트 관리 | 매일 |

**대표 시나리오**

- **S1. 아침 브리핑**: 기획자가 출근 후 일간 보고서 알림을 받고, "엔카 내차팔기 신규 기능 출시" 카드를 눌러 근거 기사, 화면 캡처 전후 비교, 관련 VOC를 확인한다.
- **S2. 기획 근거 수집**: 기획자가 "온라인 명의이전" 기능 비교 매트릭스를 열어 경쟁사별 지원 여부와 조건을 확인하고, 해당 매트릭스를 기획 문서에 출처 포함으로 내보낸다.
- **S3. 시장 질문**: 경영기획 담당자가 "최근 12개월 중고차 이전등록 추이와 수입차 비중"을 대시보드에서 조회하고, 지표 정의와 집계 범위를 툴팁으로 확인한다.
- **S4. 충돌 해결**: 데이터 운영 담당자가 검증 큐에서 "같은 기업, 같은 분기, 서로 다른 판매대수 2건"을 확인하고 원문을 대조해 하나를 확정하거나 둘 다 정의가 다른 지표로 분리한다.
- **S5. 기획 제안 검토**: 월간 기획 제안 목록에서 우선순위 상위 과제를 열어 근거(시장·경쟁사·VOC)를 확인하고, 채택·보류·기각 상태를 기록한다.

### 1.3 프로젝트 범위

| 구분 | 포함(In Scope) | 제외(Out of Scope) |
|---|---|---|
| 데이터 | 공시, 공식 발표, 공공 통계, 허용된 공개 웹 데이터, 계약된 유료 데이터, 공개 리뷰 | 로그인 뒤 데이터, 약관상 금지된 수집, 개인 식별 정보, 케이카 내부 기밀 데이터(외부 LLM 전송 금지) |
| 분석 | 지표 계산, 변화 감지, 비교, 텍스트 분류·요약, 가설·기획 제안 | 확정적 매출 예측, 근거 없는 개선율 산정 |
| 시스템 | 수집 파이프라인, 검증, DB, LLM 분석, 웹 대시보드, 보고서, 알림 | 외부 고객용 서비스, 모바일 앱 |
| 대상 | §1.4의 기업 및 설정 파일로 추가되는 기업 | — |

### 1.4 분석 대상 및 데이터 수집 범위

#### 1.4.1 기업 마스터 (설정 파일 `config/companies.yaml`로 관리)

| company_id | 기업/서비스 | 구분 | 주 사업 모델(business_model) | Phase | 비고 |
|---|---|---|---|---|---|
| `kcar` | 케이카 | 국내 | direct_sales, sell_my_car | 1 | 자사 (벤치마크 기준선) |
| `encar` | 엔카 | 국내 | listing_marketplace, sell_my_car | 1 | |
| `kbchachacha` | KB차차차 | 국내 | listing_marketplace | 1 | 모회사 실적 내 포함 가능성 [확인 필요] |
| `heydealer` | 헤이딜러 | 국내 | auction (dealer_bidding) | 1 | |
| `daangn_car` | 당근 중고차 | 국내 | p2p | 1 | 당근 전체 실적 내 포함 가능성 [확인 필요] |
| `chutcha` | 첫차 | 국내 | listing_marketplace | 2 | |
| `bobaedream` | 보배드림 | 국내 | listing_marketplace, community | 2 | |
| `reborncar` | 리본카 | 국내 | direct_sales | 2 | |
| `hyundai_cpo` | 현대 인증중고차 | 국내 | certified_pre_owned | 2 | |
| `kia_cpo` | 기아 인증중고차 | 국내 | certified_pre_owned | 2 | |
| `carvana` 외 | Carvana, CarMax, Auto Trader, Cars.com, CarGurus, AutoScout24, CarSensor | 해외 | 기업별 상이 | 4 | 해외 상장사는 IR·연차보고서 활용 |
| `bench_*` | 토스, 네이버, 쿠팡, 당근, 번개장터, 직방, 무신사 | 타 산업 | — | 4 | UX·서비스 벤치마킹 전용 (실적 비교 대상 아님) |

**사업 모델 분류 코드(`business_model`)**: `direct_sales`(직영 판매), `listing_marketplace`(매물 중개/광고), `auction`(경매·딜러 입찰), `p2p`(개인 간 직거래), `certified_pre_owned`(인증중고차), `sell_my_car`(내차팔기), `community`(커뮤니티), `other`.
한 기업은 여러 모델을 가질 수 있으며, **지표 비교 시 같은 모델끼리만 직접 비교한다**(§1.7, §2.8).

**신규 기업 발굴 규칙**: `industry-trend` 분석에서 언급 빈도 급증, 투자 유치, 신규 서비스 출시가 감지된 기업은 `candidate_companies` 큐에 등록되고, 사람이 승인하면 `companies.yaml`에 추가된다. LLM이 기업을 자동 추가하지 않는다.

#### 1.4.2 데이터 수집 범위 요약 (요구사항 §4 대응)

| 도메인 코드 | 데이터 범위 | 대표 지표 | 1차 Phase |
|---|---|---|---|
| `corp_perf` | 기업 실적 및 사업 성과 | revenue, operating_income, net_income, opm, units_sold, units_purchased, units_traded, auction_units, online_sales_ratio, yoy, qoq, cumulative_users | 1 |
| `market` | 중고차 시장 | transfer_registrations, market_size, maker_share, import_ratio, ev_hybrid_volume, regional_volume, price_index | 1 |
| `listing` | 경쟁사 매물 | active_listings, new_listings, delisted, sold_marked, median_price, listing_duration, maker_mix | 2 |
| `traffic` | 트래픽·사용자 | web_visits, mau, dau, downloads, store_rank, rating, review_count, brand_search_index | 2 |
| `service` | 경쟁사 서비스·기능 | feature 지원 여부, 조건, 정책, 프로모션 | 1 (변경 감지), 2 (매트릭스) |
| `ux` | UI/UX | 화면 캡처, DOM 구조, 변경 이력, 여정 단계 수 | 2 |
| `voc` | 고객 VOC | 리뷰 수, 감성 비율, 불편 유형 빈도, 추이 | 2 |
| `trend` | 산업·기술 동향 | 뉴스, 정책, 투자·M&A, 신규 플랫폼 | 1 |

### 1.5 입출력 정의

#### 입력(Input)

| 입력 유형 | 예시 | 형태 | 수집 방식 |
|---|---|---|---|
| 구조화 공식 데이터 | OpenDART 재무, KOSIS 통계 | JSON/XML API | API 클라이언트 (코드) |
| 반구조화 문서 | 사업보고서, IR PDF, 보도자료 | HTML/PDF | 다운로드 + 파서 (코드), 수치 추출 보조 (LLM) |
| 공개 웹 페이지 | 경쟁사 서비스 안내, 공지, 정책 페이지 | HTML | 허용 범위 내 크롤러 (코드) |
| 화면 | 주요 페이지 PC/모바일 | PNG + DOM 스냅샷 | 헤드리스 브라우저 (코드) |
| 텍스트 스트림 | 뉴스, 리뷰, 커뮤니티 공개글 | RSS/API/HTML | 수집기 (코드), 분류 (LLM) |
| 유료 데이터 | 모바일인덱스, Similarweb 등 | CSV/API | 계약 후 수동 업로드 또는 API [확인 필요] |
| 사용자 요청 | "엔카 금융 서비스 조건 비교해줘" | 자연어 | 웹 UI → 온디맨드 작업 |

#### 출력(Output)

| 출력 | 형태 | 소비처 |
|---|---|---|
| 정규화 지표(observation) | DB 레코드 + 메타데이터 | 대시보드, 보고서 |
| 변화 이벤트(change_event) | DB 레코드 | 알림, 일간 보고서 |
| 인사이트(insight) | 구조화 JSON (사실/분석/가설 구분) | 대시보드, 보고서 |
| 기획 제안(planning_proposal) | 구조화 JSON → Markdown | AI 기획 제안 메뉴 |
| 비교 매트릭스 | JSON → 표/CSV | 경쟁사 서비스 메뉴 |
| 보고서 | Markdown → HTML/PDF | 메일/메신저, 자료실 |
| UI 변경 이력 | 이미지 diff + 설명 JSON | UI/UX 메뉴 |

### 1.6 주요 제약조건

| 제약 | 설계 반영 |
|---|---|
| 데이터 정확성 | 수치는 코드로 계산, 저장 전 규칙 검증, 충돌은 검증 큐로 |
| 출처 명시 | `source_id`, `source_url`, `source_locator` 필수 필드. 없으면 저장 거부 |
| 수집 자동화 | 스케줄러 + 소스별 수집기. 사람 개입은 검증 큐와 승인에 한정 |
| 데이터 중복 방지 | 자연키(natural key) + 콘텐츠 해시 기반 upsert |
| 개인정보 보호 | 리뷰 작성자명·ID 미수집, 본문 내 연락처/차량번호 마스킹 후 저장 |
| 저작권 준수 | 뉴스는 제목·URL·발행일·자체 요약만 저장, 원문 전문 장기 보관 금지(분석용 임시 캐시는 TTL) [확인 필요: 사내 법무 기준] |
| 약관 준수 | 소스별 `tos_status`(allowed/restricted/unknown/forbidden). `allowed`만 자동 수집 |
| 비용 최소화 | 변경분만 LLM 호출, 경량 모델 우선, 배치 처리, 월 예산 상한 |
| 확장성 | 설정 파일 기반 기업·소스·지표·주기 관리, 수집기 플러그인 구조 |
| 기밀 보호 | 외부 LLM 전송 데이터는 공개 데이터로 한정. 내부 자료는 전송 차단 필터 |

### 1.7 핵심 용어 정의

| 용어 | 필드/코드 | 정의 |
|---|---|---|
| 판매대수 | `units_sold` | 기업이 **소유한 차량을 판매**한 대수. 직영 모델에만 해당 |
| 매입대수 | `units_purchased` | 기업이 차량을 매입한 대수 |
| 거래대수 | `units_traded` | 플랫폼을 통해 **성사된** 거래 건수 (중개·경매 포함). 기업 정의를 `metric_definition`에 원문 그대로 기록 |
| 등록 매물 수 | `active_listings` | 특정 시점에 노출 중인 매물 수. **판매량이 아니다** |
| 노출 종료 | `delisted` | 직전 관측에 있었으나 현재 관측에 없는 매물. 판매·삭제·만료를 구분할 수 없다 |
| 판매완료 표시 | `sold_marked` | 사이트가 명시적으로 "판매완료"로 표시한 매물. 표시 정책은 기업마다 다르다 |
| 이전등록 | `transfer_registrations` | 자동차 소유권 이전등록 건수(공공 통계). 사업자 간 이전(매매업자 매입) 포함 여부를 집계 정의에 명시해야 한다 [확인 필요] |
| 시장점유율 | `market_share` | 분자/분모 정의를 함께 저장해야만 유효. 예: "케이카 판매대수 / 전체 이전등록 중 매매업자 거래분" |
| 데이터 성격 | `data_nature` | `official`(공식 발표/공시), `third_party`(외부 기관 조사·추정), `observed`(직접 관측), `estimated`(자체 추정) |
| 검증 상태 | `validation_status` | `pending`, `passed`, `warning`, `conflict`, `rejected`, `manual_verified` |
| 관측(observation) | `observation` | 하나의 지표값 레코드. 수정 시 덮어쓰지 않고 새 버전을 추가 |
| 변화 이벤트 | `change_event` | 이전 관측 대비 유의미한 변화(수치 임계치 초과, 페이지 변경 등) |
| 인사이트 | `insight` | 변화 이벤트와 근거를 묶어 LLM이 생성한 해석. `fact`/`analysis`/`hypothesis` 구분 |
| 기획 제안 | `planning_proposal` | §3.17 템플릿을 따르는 서비스 개선·신규 사업 제안 |
| 실행(run) | `run` | 스케줄 또는 사용자 요청으로 시작된 하나의 파이프라인 실행 단위 |

### 1.8 데이터 수집 가능성 및 한계

> 아래 표는 **설계 시점의 가정**이다. 모든 항목은 Phase 0(§4.1)의 소스 실사(Source Due Diligence)에서 실제 제공 범위, 약관, 비용, 갱신 주기를 확인한 뒤 `config/sources.yaml`에 확정한다. 확인되지 않은 소스는 `status: unverified`로 두고 자동 수집하지 않는다.

| source_id | 수집처 | 예상 제공 데이터 | 예상 접근 방식 | 예상 비용 | 자동 수집 | 갱신 주기 | 신뢰 등급 |
|---|---|---|---|---|---|---|---|
| `opendart` | 금융감독원 OpenDART | 공시 목록, 정기보고서 재무제표, 감사보고서 원문 | 공식 OpenAPI(인증키) | 무료(일일 호출 한도 존재) [확인 필요] | 가능 [가정] | 공시 시점 | A |
| `kind` | 한국거래소 KIND | 상장사 공시, IR 일정 | 웹 열람, 공식 API 여부 [확인 필요] | 무료 | 미정 | 공시 시점 | A |
| `ir_<company>` | 기업 IR/뉴스룸 | 실적 발표 자료, 보도자료 | 웹/PDF | 무료 | robots·약관 확인 후 | 분기/수시 | A |
| `molit_stat` | 국토교통부 통계누리 | 자동차 등록·이전등록 통계 | 파일 다운로드/API [확인 필요] | 무료 | 미정 | 월간 | A |
| `kosis` | 국가통계포털 KOSIS | 각종 공식 통계 | 공식 OpenAPI | 무료 | 가능 [가정] | 통계별 상이 | A |
| `data_go_kr` | 공공데이터포털 | 자동차 관련 공공 데이터셋 | OpenAPI/파일 | 무료 | 데이터셋별 확인 | 데이터셋별 | A |
| `car365` | 자동차365 | 차량 이력, 거래 통계 | 웹 [확인 필요] | 무료 | 미정 (개인 차량 정보 성격 확인 필요) | — | A |
| `carisyou` | 카이즈유 데이터연구소 | 등록·이전 통계 리포트 | 보도자료/유료 데이터 [확인 필요] | 일부 유료 | 미정 | 월간 | B |
| `kama` | 한국자동차모빌리티산업협회 | 산업 통계, 중고차 관련 자료 | 웹/PDF | 무료 [확인 필요] | 미정 | 월간/연간 | A~B |
| `kaida` | 한국수입자동차협회 | 수입차 신규등록 통계 | 웹/보도자료 | 무료 | 미정 | 월간 | A |
| `consumerinsight` | 컨슈머인사이트 | 소비자 조사 결과 | 보도자료(공개분) | 무료 공개분 / 유료 원자료 | 보도자료만 | 비정기 | B |
| `mobileindex` | 모바일인덱스 | MAU, 설치 추정 | 유료 계약 | 유료 | 계약 조건에 따름 | 일/월 | B (추정치) |
| `wiseapp` | 와이즈앱 | 앱 사용자 추정 | 유료/보도자료 | 유료 | 계약 조건 | 월간 | B (추정치) |
| `similarweb` | Similarweb | 웹 방문 추정 | 유료 API/플랜 | 유료 | 계약 조건 | 월간 | B (추정치) |
| `google_trends` | Google Trends | 상대 검색 관심도 | 공식 API 제공 범위 [확인 필요], 비공식 라이브러리는 약관 위험 | 무료 | 공식 경로 확인 후 | 주/월 | B (상대지수) |
| `naver_datalab` | 네이버 데이터랩 | 검색어 트렌드 상대지수 | 네이버 개발자 OpenAPI [확인 필요: 일일 한도] | 무료 | 가능 [가정] | 일 | B (상대지수) |
| `google_play` | Google Play | 평점, 공개 리뷰, 순위 | 공식 API는 자사 앱 한정. 타사 리뷰 수집 방식 [확인 필요] | — | 약관 확인 필수 | 일 | B |
| `apple_appstore` | Apple App Store | 평점, 공개 리뷰, 순위 | 공개 RSS 피드 등 [확인 필요] | 무료 | 공식 피드 범위 내 | 일 | B |
| `news_*` | 한국경제, 매일경제, 연합뉴스, 전자신문, 자동차 전문지 | 기사 메타데이터 | RSS, 검색 API(예: 네이버 뉴스 검색 API) [확인 필요] | 무료/유료 | RSS·API 범위 내 | 수시 | B |
| `reuters`, `bloomberg` | 해외 뉴스 | 해외 경쟁사 뉴스 | 유료 구독/API | 유료 | 계약 조건 | 수시 | A~B |
| `site_<company>` | 경쟁사 웹사이트·앱 화면 | 서비스 안내, 정책, UI | 헤드리스 브라우저 | 무료 | **robots.txt + 약관 + 법무 검토 후** | 일/주 | C (관측) |
| `listing_<company>` | 경쟁사 매물 목록 | 매물 수, 가격 | 공개 페이지 관측 | 무료 | **법무 검토 전 금지** (데이터베이스권 침해 위험) | 일 | C (관측) |

**신뢰 등급**: A = 공식 원천, B = 외부 기관 추정/상대지수, C = 자체 관측. 대시보드는 등급을 아이콘으로 항상 표시한다.

**구조적 한계 (설계에 반영)**

1. **비상장사 실적**: 비상장 경쟁사는 연 1회 감사보고서(외부감사 대상인 경우)만 확인 가능하다. 분기 비교가 불가능하므로 연간 단위로만 비교한다.
2. **서비스 단위 실적 미분리**: KB차차차, 당근 중고차처럼 모회사 안의 서비스는 별도 실적이 없을 수 있다. `not_disclosed` 상태로 관리하고 추정하지 않는다.
3. **판매량 정의 불일치**: 기업마다 "판매", "거래" 정의가 다르다. 기업 발표 원문 정의를 `metric_definition`에 저장하고, 정의가 다르면 같은 차트에 그리지 않는다.
4. **매물 데이터 법적 위험**: 대량 매물 수집은 경쟁사 약관 및 데이터베이스 보호 규정에 저촉될 수 있다. Phase 2 착수 전 법무 승인을 선행 조건으로 둔다. 승인 범위가 좁으면 **총 매물 수 등 집계 수치의 표본 관측**으로 축소한다.
5. **트래픽 데이터는 추정치**: 모바일인덱스, Similarweb 등은 패널 기반 추정이다. 서로 다른 공급사 수치를 섞지 않는다.
6. **검색 지수는 상대값**: Google Trends, 네이버 데이터랩은 상대지수이므로 절대 검색량으로 표기하지 않는다. 쿼리 조합이 바뀌면 재정규화된다.
7. **VOC 표본 편향**: 앱 리뷰는 불만 고객 비중이 높다. "전체 고객 의견"으로 표기하지 않고 "공개 리뷰 n건 기준"으로 표기한다.

### 1.9 데이터 소스별 우선순위

| Tier | 기준 | 소스 | 처리 원칙 |
|---|---|---|---|
| Tier 1 | 공식 API, 구조화 공개 데이터, 무료, 약관 명확 | OpenDART, KOSIS, 공공데이터포털, 네이버 데이터랩 API | Phase 1에서 우선 구현. 완전 자동 |
| Tier 2 | 공식 원천이나 비구조화(PDF/HTML) | 기업 IR, 보도자료, 통계누리 파일, 협회 자료 | Phase 1. 파서 + LLM 추출 보조 + 검증 필수 |
| Tier 3 | 공개 웹 관측 (약관 허용 확인 후) | 경쟁사 서비스 안내·공지 페이지, 화면 캡처, 앱 리뷰 | Phase 1(서비스 변경 감지 소수 페이지) → Phase 2 확대 |
| Tier 4 | 유료 데이터 | 모바일인덱스, 와이즈앱, Similarweb, 해외 뉴스 | 비용 대비 효과 검토 후 계약. 계약 전에는 공개 보도자료 수치만 |
| Tier 5 | 법적 위험 있는 관측 | 매물 목록 대량 관측, 커뮤니티 | 법무 승인 후에만. 승인 전 `forbidden` |

---

## 2. 워크플로우 정의

### 2.1 전체 시스템 아키텍처

```mermaid
flowchart TB
    subgraph CFG["설정 계층 (config/*.yaml)"]
        C1[companies] --- C2[sources] --- C3[metrics] --- C4[schedules]
    end

    subgraph ORCH["오케스트레이션 계층 (코드)"]
        SCH["Scheduler<br/>(cron / workflow engine)"]
        RUN["run_controller<br/>DAG 실행·상태·재시도"]
        SUP["orchestrator-supervisor<br/>(LLM, 판단 전용)"]
    end

    subgraph COL["수집 계층 (코드)"]
        K1[api_collectors]
        K2[doc_collectors]
        K3[web_collectors]
        K4[screen_capturer]
        K5[review_collectors]
    end

    subgraph PROC["처리 계층 (코드)"]
        P1[normalizer] --> P2[deduplicator] --> P3[validator] --> P4[change_detector]
    end

    subgraph LLM["분석 계층 (LLM 역할)"]
        L1[intel-analyst]
        L2[voc-analyst]
        L3[ux-analyst]
        L4[planning-strategist]
        L5[report-writer]
    end

    subgraph STORE["저장 계층"]
        DB[(PostgreSQL<br/>+ pgvector)]
        OBJ[(Object Storage<br/>원본·스크린샷)]
    end

    subgraph SERVE["서비스 계층"]
        API[Backend API]
        WEB[BI Web Dashboard]
        NOTI[Notifier<br/>메일/메신저]
    end

    CFG --> ORCH
    SCH --> RUN
    RUN --> COL
    COL --> OBJ
    COL --> PROC
    PROC --> DB
    P4 --> RUN
    RUN --> LLM
    SUP -. 충돌·우선순위 판단 .- RUN
    LLM --> DB
    DB --> API --> WEB
    RUN --> NOTI
    WEB -- 온디맨드 요청 --> RUN
```

### 2.2 실행 환경의 역할 구분

이 프로젝트에서 "에이전트"라는 말은 세 가지 다른 실행 환경에서 쓰인다. 혼동을 막기 위해 다음과 같이 구분한다. **[확정]**

| 환경 | 무엇인가 | 언제 동작하는가 | 이 프로젝트에서의 역할 |
|---|---|---|---|
| **A. Claude Code (개발 환경)** | 개발자가 사용하는 코딩 에이전트. `.claude/agents/`, `.claude/skills/`, `CLAUDE.md` 사용 | 사람이 개발·디버깅·임시 분석할 때 | 파이프라인·수집기·대시보드 **구현**, 신규 소스 실사, 파서 작성, 테스트 작성, 임시 심층 분석 |
| **B. 런타임 파이프라인 (운영 환경)** | 서버에서 스케줄로 도는 Python 애플리케이션. LLM은 API로 호출 | 매일/매주/매월 자동, 사용자 온디맨드 요청 시 | 수집, 정규화, 검증, 저장, 변화 감지, **LLM 역할 호출**, 보고서 생성 |
| **C. 외부 스케줄러** | cron 또는 워크플로 엔진 | 정해진 시각 | B를 트리거만 한다. 비즈니스 로직 없음 |

- **운영 환경(B)은 Claude Code에 의존하지 않는다.** 운영 중 LLM 판단은 "프롬프트 + 입력 스키마 + 출력 스키마"로 정의된 **LLM 역할(role)** 을 API로 호출해 수행한다. 이것이 요구사항의 "서브에이전트"에 해당하는 런타임 구현체다.
- Claude Code의 서브에이전트(A)는 **개발 생산성 도구**이며, 운영 파이프라인의 구성요소가 아니다.
- 사용자 온디맨드 질의("엔카와 케이카의 보증 정책 비교해줘")는 B의 `adhoc_query` 플로우로 처리한다(§2.4.3).

### 2.3 에이전트 구조 재편 결정

요구사항의 후보 11개 에이전트를 그대로 LLM 에이전트로 만들면 비용이 크고, 정확성이 필요한 수치 작업까지 LLM이 맡게 된다. 다음과 같이 재편한다. **[확정]**

| 후보 에이전트 | 재편 결과 | 구현 형태 | 이유 |
|---|---|---|---|
| auto-bi-orchestrator | `run_controller`(코드) + `orchestrator-supervisor`(LLM, 판단 전용) | 코드 + LLM | 일정·재시도·상태 관리는 결정적이어야 한다. LLM은 충돌 판단, 우선순위, 온디맨드 계획 수립에만 쓴다 |
| corporate-performance-agent | `collect_dart`, `extract_financials`(코드) + `intel-analyst`의 실적 해석 기능 | 코드 중심 | 공시 수치는 API·표 파싱으로 얻는다. PDF 표 추출만 LLM 보조 |
| market-research-agent | `collect_market_stats`(코드) + `intel-analyst` | 코드 중심 | 통계는 API/파일. 해석만 LLM |
| vehicle-listing-agent | `collect_listings`, `compute_listing_metrics`(코드) | 코드 전용 | 매물 수·가격 계산은 전부 결정적 |
| traffic-analysis-agent | `collect_traffic`(코드) | 코드 전용 | 수치 수집·계산만 있음. 해석은 report-writer가 흡수 |
| competitor-analysis-agent | **`intel-analyst`** 로 통합 | LLM | 뉴스·공시·서비스 페이지 해석은 같은 능력(비정형 텍스트 → 구조화 사실)을 쓴다 |
| industry-trend-agent | **`intel-analyst`** 로 통합 | LLM | 동일 |
| ux-benchmark-agent | `capture_screens`, `diff_screens`(코드) + **`ux-analyst`**(LLM) | 코드 + LLM | 캡처·diff는 코드, "의미 있는 변경인가" 판단과 해석만 LLM |
| voc-analysis-agent | **`voc-analyst`**(LLM) + `aggregate_voc`(코드) | LLM + 코드 | 분류는 LLM(경량 모델), 빈도·추이 집계는 코드 |
| service-planning-agent | **`planning-strategist`**(LLM, 상위 모델) | LLM | 핵심 고부가가치 판단 |
| data-validation-agent | `validator`(코드 규칙) + `orchestrator-supervisor`의 충돌 판단 | 코드 중심 | 검증 규칙의 90% 이상은 결정적 규칙으로 표현 가능 [가정] |
| report-generation-agent | `render_report`(코드 템플릿) + **`report-writer`**(LLM) | 코드 + LLM | 표·차트·수치는 코드가 채우고, 서술 요약만 LLM |

**결과: 런타임 LLM 역할 6개(supervisor 포함), 그 외는 코드.**

| LLM 역할 | 권장 모델 등급 | 호출 빈도 | Phase |
|---|---|---|---|
| `orchestrator-supervisor` | 상위 | 낮음 (충돌·온디맨드 시) | 1 |
| `intel-analyst` | 경량(분류·추출) / 중간(요약·해석) | 높음 (일간) | 1 |
| `report-writer` | 중간 | 일 1회, 주 1회, 월 1회 | 1 |
| `voc-analyst` | 경량 | 높음 (일간, 배치) | 2 |
| `ux-analyst` | 중간 (이미지 입력 지원 모델) | 중간 (변경 감지 시만) | 2 |
| `planning-strategist` | 상위 | 낮음 (주간·월간) | 3 |

### 2.4 단계별 흐름도

#### 2.4.1 정기 실행 메인 플로우 (요구사항 §7의 15단계)

```mermaid
flowchart TD
    S1["1. 트리거 확인<br/>스케줄/사용자 요청"] --> S2["2. 실행 계획 수립<br/>(run_controller: 설정 기반 DAG)"]
    S2 --> S3["3. 수집 작업 실행<br/>(소스별 collector 병렬)"]
    S3 --> S4["4. 원본 저장<br/>(Object Storage + raw_document)"]
    S4 --> D1{"원본 해시가<br/>직전과 동일?"}
    D1 -- 예 --> SKIP["변경 없음 기록<br/>이후 단계 스킵"]
    D1 -- 아니오 --> S5["5. 정규화·구조화<br/>(parser, LLM 추출 보조)"]
    S5 --> S6["6. 중복 제거"]
    S6 --> S7["7. 출처·수치 검증<br/>(validator 규칙)"]
    S7 --> D2{"검증 결과"}
    D2 -- passed/warning --> S8["8. DB 저장<br/>(버전 추가)"]
    D2 -- conflict --> Q1["검증 큐 등록<br/>supervisor 1차 판단"]
    D2 -- rejected --> R1["거부 로그<br/>소스 품질 점수 감점"]
    Q1 --> D3{"supervisor<br/>판단 확신도"}
    D3 -- 높음 --> S8
    D3 -- 낮음 --> H1["사람 검토 대기<br/>(대시보드 알림)"]
    S8 --> S9["9. 이전 데이터 비교"]
    S9 --> S10["10. 변화·이상 감지<br/>(임계치 규칙)"]
    S10 --> D4{"유의미한<br/>변화 존재?"}
    D4 -- 아니오 --> S14
    D4 -- 예 --> S11["11. 인사이트 도출<br/>(intel/voc/ux-analyst)"]
    S11 --> D5{"주간/월간 실행<br/>또는 고영향 이벤트?"}
    D5 -- 예 --> S12["12. 기획 제안<br/>(planning-strategist)"]
    D5 -- 아니오 --> S13
    S12 --> S13["13. 결과 검수<br/>(근거 연결·금지 표현 검사)"]
    S13 --> S14["14. 대시보드 반영<br/>(집계 뷰 갱신)"]
    S14 --> S15["15. 보고서 생성·알림"]
```

#### 2.4.2 단계별 상세 정의

| # | 단계 | 실행 주체 | 실행 조건 | 입력 | 출력 | 성공 기준 | 실패 처리 | 다음 단계 조건 |
|---|---|---|---|---|---|---|---|---|
| 1 | 트리거 확인 | 코드 (scheduler) | cron 시각 도달 또는 API 요청 | `schedules.yaml`, 요청 payload | `run` 레코드(status=`created`) | run 생성, 중복 실행 없음(락) | 동일 run_type 실행 중이면 스킵 + 로그 | run 생성 완료 |
| 2 | 실행 계획 수립 | 코드 (`run_controller`). 온디맨드만 supervisor | run_type | 설정 파일, 소스 상태 | 작업 DAG(`task` 레코드 목록) | 모든 활성 소스가 작업으로 배정 | 설정 파싱 실패 시 run=`failed`, 관리자 알림 | DAG 생성 |
| 3 | 수집 실행 | 코드 (collectors) | task 대기 상태 | source 설정, 인증정보 | HTTP 응답/파일 | 응답 2xx, 기대 형식 일치 | 재시도(§2.10), 3회 실패 시 task=`failed`, run은 계속 | 응답 획득 |
| 4 | 원본 저장 | 코드 | 응답 획득 | 응답 바이트 | `raw_document`(hash, storage_key) | 저장 성공, 해시 계산 | 저장 실패는 재시도 후 run 중단(인프라 장애로 간주) | 해시 비교 |
| 5 | 정규화·구조화 | 코드 parser / LLM 추출 보조(`intel-analyst.extract`) | 원본 변경됨 | raw_document | `staged_observation`, `staged_item`(기사·리뷰·페이지) | 필수 필드 충족, 단위 표준화 | 파서 실패 → LLM 추출 시도 → 실패 시 `parse_failed` 큐 | 스테이징 완료 |
| 6 | 중복 제거 | 코드 | 스테이징 완료 | staged 레코드 | 신규/갱신/중복 판정 | 자연키·해시 중복 0건 저장 | — (결정적) | 신규·갱신 레코드만 진행 |
| 7 | 검증 | 코드 (`validator`) | 신규·갱신 레코드 | 레코드 + 이력 + 규칙 | validation_status, 위반 규칙 목록 | 모든 레코드 상태 부여 | 규칙 엔진 오류 시 `pending` 유지 + 알림 | 상태별 분기 |
| 8 | DB 저장 | 코드 | passed/warning/manual_verified | 검증된 레코드 | `observation`(새 version) | 트랜잭션 커밋 | 롤백 후 재시도 1회 | 저장 완료 |
| 9 | 이전 데이터 비교 | 코드 | 저장 완료 | 현재·직전 version, 동기간 전년값 | 증감, 증감률, YoY/QoQ | 계산 재현 가능(단위 테스트) | — | 비교 결과 |
| 10 | 변화·이상 감지 | 코드 (`change_detector`) | 비교 결과 | 비교 결과, `metrics.yaml` 임계치 | `change_event`(severity) | 규칙대로 이벤트 생성 | — | 이벤트 존재 여부 |
| 11 | 인사이트 도출 | LLM (`intel-analyst`, `voc-analyst`, `ux-analyst`) | change_event 존재 | 이벤트 + 근거 레코드 ID 목록 | `insight`(JSON 스키마) | 스키마 통과, 모든 주장에 evidence_id | 스키마 실패 시 1회 재요청 → 실패 시 `insight_failed` 기록, 이벤트는 원시 상태로 보고서에 포함 | insight 저장 |
| 12 | 기획 제안 | LLM (`planning-strategist`) | 주간·월간 run 또는 severity=high 이벤트 | insight 묶음, 기능 매트릭스, VOC 집계 | `planning_proposal` | 템플릿 필수 항목 충족, 근거 링크 존재 | 스키마 실패 재요청 1회 → 실패 시 스킵 + 로그 | 제안 저장 |
| 13 | 결과 검수 | 코드 (`output_guard`) + supervisor(경고 시) | insight/proposal 생성 | 생성물 | 통과/수정 요청/차단 | 금지 규칙 위반 0건 (§2.7.3) | 위반 시 차단, 사람 검토 큐 | 통과 |
| 14 | 대시보드 반영 | 코드 | 검수 통과 | DB | 머티리얼라이즈드 뷰 갱신 | 갱신 완료, 최신 기준일 표시 | 재시도 1회, 실패 시 이전 뷰 유지 + 경고 배너 | 반영 완료 |
| 15 | 보고서·알림 | 코드 (`render_report`) + LLM (`report-writer`) | run_type별 | 집계 데이터, insight, proposal | Markdown/HTML 보고서, 알림 메시지 | 파일 생성, 발송 성공 | 발송 실패 재시도 3회, 실패 시 대시보드 배지 | run=`completed` |

#### 2.4.3 온디맨드 요청 플로우

```mermaid
flowchart LR
    U["사용자 자연어 요청"] --> P["orchestrator-supervisor<br/>요청 해석 → 실행 계획(JSON)"]
    P --> C{"DB에 충분한<br/>최신 데이터 존재?"}
    C -- 예 --> A["DB 조회<br/>(사전 정의 쿼리 템플릿)"]
    C -- 아니오 --> K["허용된 소스에 한해<br/>수집 task 추가"]
    K --> A
    A --> L["해당 LLM 역할 호출<br/>(intel/voc/ux/planning)"]
    L --> G["output_guard 검수"]
    G --> R["응답 + 근거 링크<br/>(대시보드 '분석 요청' 탭)"]
```

- supervisor는 **SQL을 직접 생성하지 않는다.** 사전 정의된 쿼리 템플릿 ID와 파라미터만 선택한다(안전성, 재현성).
- 신규 소스 수집이 필요한 요청(설정에 없는 사이트)은 자동 실행하지 않고 "소스 추가 요청"으로 관리자 큐에 등록한다.

### 2.5 상태 전이

#### 2.5.1 실행(run) 상태

```mermaid
stateDiagram-v2
    [*] --> created
    created --> planning
    planning --> collecting
    planning --> failed: 설정 오류
    collecting --> processing: 1개 이상 task 성공
    collecting --> failed: 전체 task 실패
    processing --> analyzing: 변화 이벤트 존재
    processing --> publishing: 변화 없음
    analyzing --> reviewing
    reviewing --> publishing
    reviewing --> needs_human: 차단 항목 존재
    needs_human --> publishing: 승인/수정
    publishing --> completed
    publishing --> completed_with_warnings: 일부 실패
    completed --> [*]
    completed_with_warnings --> [*]
    failed --> [*]
```

#### 2.5.2 데이터 레코드(observation) 상태

```mermaid
stateDiagram-v2
    [*] --> staged
    staged --> duplicate: 해시·자연키 일치
    staged --> pending: 신규/갱신
    pending --> passed
    pending --> warning: 경미 위반 (예: 전기 대비 급변)
    pending --> conflict: 동일 키 상충 값
    pending --> rejected: 필수 메타데이터 누락 등
    conflict --> manual_verified: 사람 확정
    conflict --> passed: supervisor 고확신 판단 + 규칙 충족
    conflict --> superseded: 다른 값이 채택됨
    passed --> superseded: 정정 공시 등 신규 버전
    warning --> manual_verified
    duplicate --> [*]
    rejected --> [*]
```

#### 2.5.3 기획 제안(planning_proposal) 상태

`draft` → `review`(기획자 검토) → `accepted` / `on_hold` / `rejected` → (`accepted`일 때) `in_validation` → `closed`. 상태 변경은 사람만 수행한다. LLM은 `draft`만 생성한다.

### 2.6 주요 분기 조건

| 분기 | 조건 | 결과 |
|---|---|---|
| 변경 없음 스킵 | `raw_document.content_hash`가 직전 수집과 동일 | 5단계 이후 생략, `unchanged` 로그 |
| 동적 콘텐츠 무시 | 페이지 diff가 `ignore_selectors`(광고·배너·추천 영역)에만 존재 | 변화 이벤트 미생성 |
| LLM 추출 사용 | 결정적 파서가 필수 필드를 채우지 못함 | `intel-analyst.extract` 호출. 결과는 `data_nature` 유지, `extraction_method=llm` 표시, 원문 위치 필수 |
| 충돌 처리 | 같은 (company, metric, period, definition_id)에 값이 2개 이상 | conflict → supervisor → 확신도 기준 분기 |
| 기획 제안 트리거 | 주간·월간 run 또는 severity=`high` 이벤트 | planning-strategist 호출 |
| 예산 초과 | 월 LLM 비용이 예산의 80% 도달 | 경량 모델 강제, 비필수 LLM 단계(일간 요약) 축소. 100% 도달 시 LLM 단계 중단, 코드 산출물만 발행 |
| 소스 차단 감지 | 403/429 연속 또는 CAPTCHA 페이지 감지 | 해당 소스 즉시 `paused`, 우회 시도 금지, 관리자 알림 |

### 2.7 LLM 판단 영역과 코드 처리 영역

#### 2.7.1 처리 영역 구분표

| 작업 | 처리 | 근거 |
|---|---|---|
| API 호출, 웹 수집, 스케줄링, 캡처 | 코드 | 결정적, 재현성 |
| DOM·이미지 diff | 코드 | 결정적 (픽셀·구조 비교) |
| 단위 변환, 기간 정규화, 성장률·점유율 계산 | 코드 | 정확성 |
| 중복 제거, 저장, 버전 관리 | 코드 | 정확성 |
| 차트 데이터, 표, 파일 생성 | 코드 | 재현성 |
| 로그, 오류 감지, 재시도, 알림 | 코드 | 운영 안정성 |
| PDF·HTML 비정형 표 수치 추출 | **코드 우선, 실패 시 LLM 보조** | LLM 추출값은 원문 위치를 반드시 반환하고 검증 대상 |
| 뉴스·보도자료 요약 및 사실 추출 | LLM | 비정형 |
| 리뷰 의미 분류(불편 유형·감성) | LLM (경량) | 비정형, 대량 → 배치 |
| UI 변경의 의미 해석 | LLM (멀티모달) | 코드 diff로 후보만 좁힌 뒤 |
| 경쟁사 전략·차별화 분석 | LLM | 종합 판단 |
| 변화 원인 가설 | LLM | 가설로 표기 필수 |
| 서비스 개선·신규 사업 제안 | LLM (상위) | 종합 판단 |
| 우선순위 판단 | LLM 제안 + 코드 점수식 병행 | LLM이 점수 근거를 서술하고, 최종 점수는 코드가 산식으로 계산 |
| 데이터 충돌 1차 판단 | LLM (supervisor) | 원문 대조 판단. 확정은 규칙 충족 시만 |
| 보고서 서술 | LLM | 수치는 코드가 템플릿에 주입, LLM은 수치를 새로 쓰지 않음 |

#### 2.7.2 LLM이 직접 수행하는 판단·의사결정 단계

| ID | 판단 | 역할 | 입력 | 출력(스키마 요약) | 가드레일 |
|---|---|---|---|---|---|
| J1 | 원문에서 지표값 추출 | intel-analyst.extract | 문서 조각, 대상 지표 정의 | `{metric_id, value, unit, period, source_locator, confidence}` | 원문에 없는 값 반환 금지. `source_locator` 없으면 무효 |
| J2 | 뉴스·공지의 사건 분류 | intel-analyst.classify | 기사 메타 + 본문 | `{event_type, companies[], is_relevant, summary}` | 요약은 3문장 이내, 원문 문장 복제 금지 |
| J3 | 경쟁사 서비스 변경 해석 | intel-analyst / ux-analyst | 페이지 diff, 캡처 전후 | `{change_type: feature_add/remove/policy/price/promo/cosmetic, description, affected_journey}` | `cosmetic`은 보고서 제외 |
| J4 | 리뷰 분류 | voc-analyst | 비식별 리뷰 배치 | `{review_id, sentiment, pain_points[], feature_requests[]}` | 분류 체계(`config/taxonomy/voc.yaml`) 밖 라벨 금지(단, `other` + 제안 라벨 허용) |
| J5 | 데이터 충돌 판단 | orchestrator-supervisor | 상충 레코드, 원문 위치 | `{decision: pick/split_definition/escalate, rationale, confidence}` | confidence < 0.8 또는 공식 수치 간 충돌은 무조건 escalate |
| J6 | 인사이트 생성 | intel/voc/ux-analyst | change_event + 근거 | `{facts[], analysis[], hypotheses[], evidence_ids[]}` | facts는 근거 레코드 수치만 인용 |
| J7 | 기획 제안 | planning-strategist | insight 묶음, 매트릭스, VOC 집계 | §3.17 템플릿 | KPI 목표치는 "가설" 표기, 매출 확정 금지 |
| J8 | 온디맨드 실행 계획 | orchestrator-supervisor | 사용자 요청 | `{query_templates[], params, llm_roles[], needs_new_source}` | 템플릿 외 SQL 금지 |
| J9 | 보고서 서술 | report-writer | 코드가 만든 수치 표·이벤트 목록 | Markdown 섹션 | 표에 없는 수치 서술 금지 |

#### 2.7.3 LLM 출력 공통 가드레일 (`output_guard`가 코드로 검사)

1. 출력은 JSON 스키마 검증을 통과해야 한다.
2. `facts`의 모든 수치는 `evidence_ids`가 가리키는 observation 값과 일치해야 한다(코드 대조).
3. 금지 표현 패턴 검사: 근거 없는 확정 예측("매출이 X% 증가할 것이다"), 매물 삭제를 판매로 표현, "전체 고객이" 같은 일반화.
4. 사실/분석/가설/제안이 필드로 분리되어 있어야 한다.
5. 외부 원문 장문 인용 차단(연속 일치 길이 임계치).

### 2.8 데이터 수집 및 검증 프로세스

#### 2.8.1 수집 원칙

- 수집 전 `sources.yaml`의 `tos_status == allowed` 및 `robots_checked_at`이 유효한지 확인한다. 아니면 task를 생성하지 않는다.
- 요청 간격(`rate_limit`)과 식별 가능한 User-Agent를 소스별로 설정한다.
- 로그인, CAPTCHA, 접근 제한을 우회하지 않는다. 감지 시 소스를 `paused`로 전환한다.
- 원본은 Object Storage에 보관하되, 뉴스 원문 등 저작권 콘텐츠는 TTL(예: 30일) 후 삭제하고 메타데이터와 자체 요약만 남긴다 [확인 필요: 사내 법무 기준].

#### 2.8.2 검증 규칙 (`validator`, 코드)

| 규칙 ID | 분류 | 내용 | 위반 시 |
|---|---|---|---|
| V-001 | 메타데이터 | 필수 메타데이터(§2.9.1) 모두 존재 | rejected |
| V-002 | 출처 | `source_url` 접근 가능 형식, `source_id`가 등록된 소스 | rejected |
| V-003 | 단위 | 단위가 `metrics.yaml` 허용 단위 목록에 있음, 통화·배수(억/백만) 정규화 완료 | rejected |
| V-004 | 기간 | `period_start ≤ period_end`, 기간 유형(월/분기/연/누적)이 지표 정의와 일치 | rejected |
| V-005 | 누적 vs 기간 | 누적 지표가 기간 지표 슬롯에 들어오지 않음 | rejected |
| V-006 | 범위 | 값이 지표별 허용 범위 내 (예: 비율 0~100%) | rejected |
| V-007 | 급변 | 전기 대비 변화가 지표별 임계치 초과 | warning (변화 이벤트로도 전달) |
| V-008 | 산술 정합성 | 영업이익률 = 영업이익/매출 (허용 오차 내), 분기 합 = 연간 (허용 오차 내) | warning |
| V-009 | 충돌 | 동일 키에 다른 값 존재 | conflict |
| V-010 | 정의 일관성 | 비교 대상 지표의 `definition_id` 동일 | 비교 차트에서 분리 |
| V-011 | 성격 표기 | `data_nature=estimated`면 `estimation_method` 필수 | rejected |
| V-012 | 점유율 | `market_share`는 `numerator_def`, `denominator_def` 필수 | rejected |
| V-013 | 매물 해석 | `delisted`를 `units_sold`로 매핑하려는 시도 차단 | rejected |
| V-014 | 개인정보 | 리뷰 텍스트 내 전화번호, 이메일, 차량번호 패턴 | 마스킹 후 저장 |
| V-015 | 신선도 | 기준일이 소스 갱신 주기 대비 오래됨 | warning, 대시보드에 "갱신 지연" 표시 |

#### 2.8.3 충돌 처리 우선순위 원칙

1. 같은 기업의 정정 공시가 있으면 최신 정정본 채택(이전 값은 `superseded`).
2. `official` > `third_party` > `observed` > `estimated` 순으로 **표시 우선순위**를 두되, 하위 값도 삭제하지 않고 함께 보관한다.
3. 정의가 다른 것으로 판명되면 충돌이 아니라 **별도 지표로 분리**(`split_definition`)한다.
4. 공식 수치끼리 충돌하면 자동 확정하지 않고 사람 검토로 보낸다.

### 2.9 데이터 저장 및 갱신 프로세스

#### 2.9.1 관측 레코드 필수 메타데이터 (요구사항 §9 대응)

| 요구 항목 | 필드명 | 필수 |
|---|---|---|
| 데이터 고유 ID | `observation_id` (UUID) | ✔ |
| 기업명 | `company_id` | ✔ (시장 지표는 `market`) |
| 사업 모델 | `business_model` | ✔ |
| 데이터 분류 | `domain` | ✔ |
| 지표명 | `metric_id` | ✔ |
| 지표 정의 | `definition_id` (→ `metric_definition`) | ✔ |
| 수치 및 단위 | `value`, `unit` | ✔ (미공개 시 `value=null` + `availability_status`) |
| 집계 대상 기간 | `period_type`, `period_start`, `period_end` | ✔ |
| 데이터 기준일 | `as_of_date` | ✔ |
| 자료 발표일 | `published_at` | ✔ (관측 데이터는 수집일과 동일) |
| 수집 일시 | `collected_at` | ✔ |
| 출처명 | `source_id` | ✔ |
| 원본 URL | `source_url` | ✔ |
| 원본 자료 참조 위치 | `source_locator` (페이지, 표 번호, 셀, CSS selector 등) | ✔ |
| 수집 방식 | `collection_method` (api / file / scrape / capture / manual / llm_extract) | ✔ |
| 데이터 성격 | `data_nature` (official / third_party / observed / estimated) | ✔ |
| 검증 상태 | `validation_status` | ✔ |
| 추정 산식 및 근거 | `estimation_method`, `estimation_inputs` | 추정치일 때 ✔ |
| 수정 이력 | `version`, `supersedes_id`, `change_reason` | ✔ |
| 이용 가능 상태 | `availability_status` (available / not_disclosed / not_collectable / needs_check) | ✔ |

#### 2.9.2 갱신 원칙

- **Append-only**: observation은 UPDATE하지 않는다. 값이 바뀌면 새 version을 추가하고 이전 레코드를 `superseded`로 표시한다.
- **자연키**: `(company_id, metric_id, definition_id, period_type, period_start, period_end, source_id)`.
- **해시 기반 변경 감지**: raw_document는 정규화된 본문 해시로 비교한다(공백·타임스탬프·광고 영역 제거 후).
- **수집 불가 데이터**: 값을 만들지 않고 `availability_status`로 기록한다. 대시보드에 "미공개"로 표시한다.

### 2.10 실패 처리 정책

| 실패 유형 | 예 | 처리 | 재시도 | 에스컬레이션 |
|---|---|---|---|---|
| 일시적 네트워크 오류 | timeout, 5xx | 재시도 | 지수 백오프 3회 (예: 1분, 5분, 15분) | 3회 실패 시 task `failed`, 일간 요약에 포함 |
| 호출 한도 | 429, API 일일 한도 | 대기 후 다음 실행 주기로 이월 | 이번 run 내 재시도 없음 | 2회 연속 시 관리자 알림 |
| 접근 거부 | 403, CAPTCHA, 로그인 요구 | **즉시 소스 `paused`** | 없음 | 즉시 관리자 알림. 우회 금지 |
| 구조 변경 | 파서 필수 필드 실패 | LLM 추출 보조 1회 → 실패 시 `parse_failed` | 없음 | 연속 2회 시 "파서 수정 필요" 이슈 생성 (Claude Code 작업 대상) |
| 검증 실패 | V-001 등 | rejected 로그, 소스 품질 점수 감점 | 없음 | 소스 품질 점수 임계치 미달 시 알림 |
| LLM 스키마 오류 | JSON 불일치 | 오류 메시지 포함 재요청 | 1회 | 실패 시 해당 산출물 스킵, 원시 이벤트만 보고 |
| LLM API 장애 | 5xx, 타임아웃 | 재시도 후 스킵 | 2회 | 보고서에 "AI 분석 지연" 표기, 다음 run에서 보충 |
| 예산 초과 | 월 상한 도달 | LLM 단계 중단 | — | 관리자 알림 |
| DB/스토리지 장애 | 연결 실패 | run 중단 | 1회 | 즉시 알림 (인프라 장애) |
| 알림 발송 실패 | 메일 서버 오류 | 재시도 | 3회 | 대시보드 배지 |

**원칙**: 한 소스의 실패가 전체 run을 멈추지 않는다(부분 성공 허용). 인프라 장애만 run을 중단한다.

### 2.11 자동 실행 및 스케줄링 구조

#### 2.11.1 실행 주기 (`config/schedules.yaml`, 한국 시간 기준 예시)

| run_type | 주기 | 예시 시각 | 포함 작업 | Phase |
|---|---|---|---|---|
| `daily` | 매일 | 05:40 수집 시작 → 08:10 보고서 발송 | 뉴스·보도자료, 정책 동향, 서비스 페이지 변경 확인, (승인 시) 공개 매물 집계, 리뷰 수집, 일간 보고서 | 1 (매물·리뷰는 2) |
| `weekly` | 매주 월 | 06:20 | 기능 비교 매트릭스 갱신, UI/UX 변경 종합, 매물·가격 변화, VOC 추이, 개선 과제 발굴, 주간 보고서 | 1 (일부 2) |
| `monthly` | 매월 | 공공 통계 발표 확인 후 (이벤트 기반) | 시장 통계, 기업 성과 비교, 트래픽 변화, 트렌드·기회 분석, 월간 보고서 | 1 |
| `disclosure_watch` | 매일 2회 | 09:20, 18:20 | OpenDART 신규 공시 목록 확인 → 대상 기업 공시 발견 시 `quarterly` 서브플로우 트리거 | 1 |
| `quarterly` | 이벤트 기반 | 공시 감지 시 | 공시·IR 분석, 매출·영업이익 비교, 점유율, 전략 변화, 중장기 제안 | 1 |
| `adhoc` | 사용자 요청 | 즉시 | §2.4.3 | 1 |

- **발표 일정 연동**: 공공 통계는 고정 일정 대신 `release_watch` 작업이 발표 여부를 확인하고, 새 데이터가 있을 때만 월간 시장 분석을 실행한다.
- **불필요한 반복 분석 방지**: 모든 LLM 단계는 "직전 run 이후 변경된 입력"이 있을 때만 실행한다.
- 정확한 시각은 소스 응답 지연과 보고서 수신 희망 시각에 맞춰 운영 중 조정한다 [가정].

---

## 3. 구현 스펙 (구조 개요)

### 3.1 프로젝트 폴더 구조

```
auto-bi/
├── CLAUDE.md                         # Claude Code 작업 지침 (§3.3)
├── AUTO_BI_MASTER_PLAN.md            # 본 설계서
├── README.md
├── .env.example                      # 환경변수 목록 (값 없음)
├── .claude/
│   ├── agents/                       # Claude Code 개발용 서브에이전트 (§3.5)
│   └── skills/                       # Claude Code 개발용 스킬 (§3.6.2)
├── config/
│   ├── companies.yaml                # 기업 마스터, 사업 모델, Phase
│   ├── sources.yaml                  # 소스 카탈로그, 약관 상태, rate limit
│   ├── metrics.yaml                  # 지표 정의, 단위, 임계치, 허용 범위
│   ├── schedules.yaml                # run_type별 주기와 작업
│   ├── llm.yaml                      # 역할별 모델 등급, 토큰 상한, 예산
│   ├── pages.yaml                    # UI 캡처 대상 페이지, ignore_selectors
│   └── taxonomy/
│       ├── voc.yaml                  # VOC 불편 유형 분류 체계
│       ├── features.yaml             # 경쟁사 기능 분류 체계 (요구사항 §4.5)
│       └── events.yaml               # 뉴스·이벤트 유형
├── src/autobi/
│   ├── core/                         # 설정 로더, 로깅, 공통 모델, 에러 타입
│   ├── orchestration/
│   │   ├── run_controller/           # DAG 구성, 상태 전이, 락, 재시도
│   │   └── flows/                    # daily, weekly, monthly, quarterly, adhoc
│   ├── collectors/                   # 소스 유형별 수집기 (플러그인)
│   │   ├── api/                      # opendart, kosis, data_go_kr, naver_datalab ...
│   │   ├── documents/                # ir_pdf, press_release, stat_files
│   │   ├── web/                      # service_pages, listings(승인 후)
│   │   ├── capture/                  # 화면 캡처, DOM 스냅샷
│   │   └── reviews/                  # 앱스토어 리뷰
│   ├── processing/
│   │   ├── parsers/                  # 소스별 파서
│   │   ├── normalizer/
│   │   ├── deduplicator/
│   │   ├── validator/                # 규칙 V-001~ (규칙 = 데이터로 정의)
│   │   ├── metrics/                  # 성장률·점유율·매물 지표 계산
│   │   ├── change_detector/
│   │   └── privacy/                  # 마스킹, 비식별화
│   ├── llm/
│   │   ├── client/                   # LLM API 래퍼, 비용 계측, 캐시
│   │   ├── roles/                    # 역할별 프롬프트·입출력 스키마
│   │   │   ├── orchestrator_supervisor/
│   │   │   ├── intel_analyst/
│   │   │   ├── voc_analyst/
│   │   │   ├── ux_analyst/
│   │   │   ├── planning_strategist/
│   │   │   └── report_writer/
│   │   ├── guard/                    # output_guard, 외부 전송 차단 필터
│   │   └── schemas/                  # JSON Schema 정의
│   ├── storage/
│   │   ├── db/                       # ORM 모델, 마이그레이션
│   │   └── objects/                  # Object Storage 어댑터
│   ├── reporting/                    # 보고서 템플릿, 렌더러, 내보내기
│   ├── notify/                       # 메일·메신저 어댑터
│   └── api/                          # Backend API (§3.8)
├── web/                              # BI 프론트엔드 (§3.9)
├── prompts/                          # 버전 관리되는 프롬프트 원문 (역할별)
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── fixtures/                     # 저장된 원본 샘플 (파서 회귀 테스트)
│   └── llm_eval/                     # LLM 역할 골든셋 평가
├── scripts/                          # 운영 스크립트 (백필, 재처리, 소스 점검)
├── infra/                            # 배포, 스케줄러, DB 설정
└── docs/
    ├── sources/                      # 소스별 실사 기록 (약관, API 문서 링크, 확인일)
    ├── decisions/                    # ADR (아키텍처 결정 기록)
    └── runbooks/                     # 장애 대응 절차
```

### 3.2 권장 기술 스택 및 선정 이유

> 원칙: 소규모 팀이 최소 비용으로 운영할 수 있고, Claude Code가 구현·유지보수하기 쉬운 보편적 스택을 우선한다. 사내 표준 스택이 있으면 그것을 우선한다 [확인 필요].

| 영역 | 권장 | 선정 이유 | 대안 [옵션] |
|---|---|---|---|
| 언어 (파이프라인) | Python 3.12+ | 데이터 수집·파싱·분석 생태계, LLM SDK 지원 | — |
| 패키지 관리 | uv | 빠르고 재현 가능한 잠금 파일 | Poetry |
| 워크플로/스케줄러 | Prefect (OSS, self-hosted) | 재시도·스케줄·실행 UI를 직접 구현하지 않아도 됨, Python 네이티브 | MVP 초기에는 cron + 자체 `run` 테이블, 대규모화 시 Dagster |
| DB | PostgreSQL 16 | 관계형 + JSONB + 시계열 집계 충분, 운영 단순 | — |
| 벡터 검색 | pgvector (PostgreSQL 확장) | 뉴스·VOC 의미 검색을 별도 DB 없이 처리 | 필요 시 전용 벡터 DB |
| 분석 쿼리 | PostgreSQL 머티리얼라이즈드 뷰 | MVP 규모에서 충분 | 데이터 증가 시 DuckDB/ClickHouse |
| Object Storage | S3 호환 스토리지 | 원본 문서·스크린샷 저렴하게 보관, 수명주기(TTL) 정책 | 사내 NAS |
| HTTP 수집 | httpx | 비동기, 타임아웃·재시도 제어 | — |
| HTML 파싱 | selectolax 또는 BeautifulSoup | 속도/편의 선택 | — |
| PDF 파싱 | pdfplumber + 표 추출 도구 | 표 단위 추출 | 실패 시 LLM 보조 |
| 브라우저 캡처 | Playwright | PC/모바일 뷰포트, DOM 스냅샷, 안정적 | — |
| 이미지 비교 | Pillow + 지각 해시(perceptual hash) / SSIM | 결정적 diff | — |
| 데이터 검증 | Pydantic v2 + JSON Schema | 레코드·LLM 출력 스키마 공통화 | — |
| LLM | Claude API (역할별 모델 등급 분리) | 구조화 출력, 긴 문서, 이미지 입력 | 설정으로 모델 교체 가능하게 추상화 |
| Backend API | FastAPI | Python 파이프라인과 모델 공유, OpenAPI 자동 문서 | — |
| Frontend | Next.js + TypeScript + 차트 라이브러리 | 13개 메뉴의 맞춤 화면, 근거 링크 UX | **MVP 대안: Metabase/Superset으로 대시보드 선구축 후 전환** |
| 인증 | 사내 SSO (OIDC) | 사내 사용자 한정 | — |
| 알림 | 메일 + 사내 메신저 웹훅 | 사내 메신저 종류 [확인 필요] | — |
| 배포 | Docker Compose (단일 VM) → 필요 시 컨테이너 오케스트레이션 | 초기 비용 최소 | 사내 클라우드 표준 |
| 관측성 | 구조화 로그(JSON) + 오류 추적 도구 | 디버깅, 비용 추적 | — |

**MVP 프론트엔드 결정 포인트 [옵션]**: Phase 1에서 BI 도구(Metabase 등)를 쓰면 대시보드 구축 기간을 크게 줄일 수 있으나, "근거 링크 → 원문 → 캡처 비교" 같은 맞춤 UX는 제한된다. 권장안은 **Phase 1 = BI 도구 + 간단한 보고서 뷰어, Phase 2 = Next.js 전환**이다. 최종 결정은 Phase 0에서 기획팀과 확정한다.

### 3.3 CLAUDE.md 핵심 섹션 목록

1. **Project Overview** — 목적 한 단락, 본 설계서 링크, 현재 Phase
2. **Golden Rules (위반 금지)** — 확인되지 않은 수치 생성 금지, 수치 계산은 코드로, 약관·접근 제한 우회 금지, 외부 LLM에 내부 기밀 전송 금지, 매물 삭제≠판매, 사실/분석/가설/제안 분리
3. **Architecture Map** — 계층 구조와 폴더 대응, 환경 A/B/C 구분(§2.2)
4. **Data Contract** — observation 필수 메타데이터, append-only, 자연키, 상태값 목록
5. **Adding a Source** — 실사 체크리스트(`docs/sources/`), `sources.yaml` 등록, 수집기·파서·픽스처·테스트 필수
6. **Adding a Company / Metric** — 설정 파일 수정 절차, 지표 정의 작성 규칙
7. **LLM Role Conventions** — 프롬프트 위치, 입출력 스키마, 골든셋 평가 통과 조건, 모델 등급 선택 기준
8. **Coding Standards** — 타입, 에러 처리, 로깅 필드, 비밀정보 취급
9. **Testing** — 단위/통합/파서 회귀/LLM 평가 실행 방법과 통과 기준
10. **Commands** — 로컬 실행, 특정 run 재실행, 백필, 마이그레이션
11. **Do / Don't** — 예: 수집기에서 LLM 호출 금지, 대시보드 쿼리에서 계산 로직 중복 금지
12. **Open Questions** — 본 설계서 §5의 미확정 사항 링크

### 3.4 런타임 에이전트(LLM 역할) 및 코드 컴포넌트 구조

#### 3.4.1 구조도

```mermaid
flowchart TB
    RC["run_controller (코드)<br/>최상위 실행 제어"]
    SV["orchestrator-supervisor (LLM)<br/>판단 전용"]
    RC <--> SV

    subgraph CODE["코드 컴포넌트"]
        CO[collectors] --> PR[processing] --> CD[change_detector]
        MT[metrics] --- PR
        OG[output_guard]
        RR[render_report]
    end

    subgraph ROLES["LLM 역할"]
        IA[intel-analyst]
        VA[voc-analyst]
        UA[ux-analyst]
        PS[planning-strategist]
        RW[report-writer]
    end

    RC --> CODE
    CD -- change_event --> RC
    RC -- task payload --> IA & VA & UA
    IA & VA & UA -- insight --> OG
    RC -- insight 묶음 --> PS
    PS -- proposal --> OG
    RR -- 수치 표 --> RW
    RW --> OG
```

#### 3.4.2 역할별 정의

| 이름 | 역할 | 책임 | 권한 (할 수 있는 것) | 금지 (할 수 없는 것) | 입력 | 출력 |
|---|---|---|---|---|---|---|
| `run_controller` (코드) | 최상위 실행 제어 | run/task 생성, DAG 실행, 상태 전이, 재시도, 락, 예산 확인 | 모든 컴포넌트 호출, 소스 pause | 비즈니스 판단 | schedules, sources, 요청 | run, task 레코드 |
| `orchestrator-supervisor` | 판단 보조 | 충돌 판단(J5), 온디맨드 계획(J8), 검수 경고 2차 판단 | DB 읽기(템플릿 쿼리), 판단 결과 기록 | DB 쓰기 직접 수행, 신규 소스 수집 실행, 공식 수치 충돌 확정 | 충돌 레코드, 요청 텍스트 | decision JSON, plan JSON |
| `intel-analyst` | 비정형 문서 해석 | 수치 추출 보조(J1), 사건 분류(J2), 서비스 변경 해석(J3), 실적·시장·경쟁·트렌드 인사이트(J6) | 문서·이벤트 읽기 | 원문에 없는 수치 생성, 계산 | 문서 조각, change_event, 근거 레코드 | extraction, classification, insight JSON |
| `voc-analyst` | 리뷰 의미 분류 | 감성·불편 유형·요청 분류(J4), VOC 인사이트(J6) | 비식별 리뷰 읽기 | 작성자 식별, 빈도 계산(코드 담당) | 리뷰 배치(최대 N건) | 분류 JSON, insight JSON |
| `ux-analyst` | UI 변경 해석 | 캡처 전후 비교 해석(J3), 여정 단계 분석, 패턴 분류 | 캡처·DOM diff 읽기 | diff 판정 자체(코드 담당) | 전/후 이미지, DOM diff 요약 | ux_change JSON, insight JSON |
| `planning-strategist` | 기획 제안 | 개선 과제·신규 사업 제안(J7), 우선순위 근거 서술 | insight·매트릭스·VOC 집계 읽기 | KPI 수치 확정, 매출 예측 확정 | insight 묶음, feature_matrix, voc_aggregate | planning_proposal JSON |
| `report-writer` | 보고서 서술 | 일·주·월간 보고서 서술(J9) | 코드가 준 표·이벤트 읽기 | 표에 없는 수치 서술 | report_context JSON | Markdown 섹션 |

#### 3.4.3 데이터 전달 방식

- **DB가 단일 전달 매체**다. 역할 간 직접 호출(에이전트 → 에이전트 대화)은 없다. `run_controller`가 DB에서 입력을 조립해 역할을 호출하고, 출력을 DB에 저장한다. **[확정]**
- 호출 payload는 **ID 참조 + 최소 본문**으로 구성한다. 예: `{task_id, role, input_refs: [observation_id...], context: {...}}`. 전체 DB 덤프를 LLM에 넘기지 않는다(비용·누출 방지).
- 모든 LLM 호출은 `llm_call` 테이블에 기록한다: 역할, 모델, 프롬프트 버전, 입력 해시, 토큰, 비용, 지연, 스키마 통과 여부.
- 동일 입력 해시 + 동일 프롬프트 버전 호출은 캐시를 재사용한다.

### 3.5 Claude Code 개발용 서브에이전트 (`.claude/agents/`)

운영 파이프라인과 별개로, 구현 생산성을 위한 서브에이전트다. 최소 구성으로 시작한다.

| 이름 | 역할 | 호출 시점 | 입력 | 출력 |
|---|---|---|---|---|
| `source-auditor` | 신규 소스 실사 | 소스 추가 시 | 소스 URL, 목적 | `docs/sources/<source_id>.md`(제공 데이터, API 문서, 약관 요약, robots 확인, 갱신 주기, 비용, 미확인 항목), `sources.yaml` 초안 |
| `collector-builder` | 수집기·파서 구현 | 실사 승인 후 | 실사 문서, 원본 샘플 | 수집기, 파서, 픽스처, 테스트 |
| `pipeline-reviewer` | 코드 리뷰 | PR 전 | 변경 diff | Golden Rules 위반, 데이터 계약 위반, 테스트 누락 리포트 |
| `llm-role-tuner` | LLM 역할 프롬프트 개선 | 평가 점수 하락 또는 오분류 리포트 시 | 골든셋, 실패 사례 | 프롬프트 변경안, 평가 결과 비교 |

### 3.6 스킬 및 스크립트 파일 목록

#### 3.6.1 런타임 스크립트·모듈 (운영 파이프라인)

| 파일/모듈 | 역할 | 호출 조건(트리거) | 처리 |
|---|---|---|---|
| `collectors/api/opendart` | 공시 목록·재무 수집 | `disclosure_watch`, `quarterly` | 코드 |
| `collectors/api/kosis`, `data_go_kr`, `molit_stat` | 시장 통계 수집 | `release_watch`가 신규 발표 감지 시 | 코드 |
| `collectors/api/naver_datalab` | 검색 트렌드 | `weekly` | 코드 |
| `collectors/documents/ir_pdf` | IR 자료 다운로드 | 공시·IR 페이지 변경 감지 시 | 코드 |
| `collectors/documents/press_release` | 보도자료·뉴스룸 | `daily` | 코드 |
| `collectors/web/news_feeds` | 뉴스 RSS/검색 API | `daily` | 코드 |
| `collectors/web/service_pages` | 경쟁사 서비스·정책·공지 페이지 | `daily` (pages.yaml 대상) | 코드 |
| `collectors/capture/screens` | PC/모바일 캡처 + DOM 스냅샷 | `daily`(핵심 페이지), `weekly`(전체) | 코드 |
| `collectors/reviews/app_stores` | 공개 리뷰·평점 | `daily` | 코드 |
| `collectors/web/listings` | 매물 집계 관측 | `daily` — **법무 승인 후 활성화** | 코드 |
| `collectors/manual_upload` | 유료 데이터 CSV 업로드 처리 | 관리자 업로드 시 | 코드 |
| `processing/parsers/*` | 소스별 구조화 | 원본 변경 시 | 코드 (실패 시 LLM J1) |
| `processing/normalizer` | 단위·기간·기업명 표준화 | 파싱 후 | 코드 |
| `processing/deduplicator` | 자연키·해시·유사 기사 중복 제거 | 정규화 후 | 코드 |
| `processing/validator` | V-001~V-015 | 중복 제거 후 | 코드 |
| `processing/metrics` | YoY, QoQ, 점유율, 매물 지표 | 저장 후 | 코드 |
| `processing/change_detector` | 임계치·diff 기반 이벤트 | 비교 후 | 코드 |
| `processing/privacy` | 마스킹·비식별화 | 리뷰·커뮤니티 수집 직후 | 코드 |
| `llm/roles/*` | §3.4.2 역할 | change_event, 스케줄, 요청 | LLM |
| `llm/guard/output_guard` | §2.7.3 검사 | 모든 LLM 출력 후 | 코드 |
| `llm/guard/egress_filter` | 외부 전송 차단(내부 문서·키워드·개인정보 패턴) | 모든 LLM 호출 전 | 코드 |
| `reporting/render_report` | 보고서 조립 | 각 run 마지막 | 코드 + LLM(서술) |
| `notify/*` | 알림 발송 | 보고서 생성, 장애, 승인 요청 | 코드 |
| `scripts/backfill` | 과거 데이터 일괄 적재 | 소스 신규 추가 시 수동 | 코드 |
| `scripts/reprocess` | 파서·규칙 변경 후 재처리 | 수동 | 코드 |
| `scripts/source_healthcheck` | 소스 접근성·약관 재확인 알림 | 월 1회 | 코드 |

#### 3.6.2 Claude Code 개발용 스킬 (`.claude/skills/`)

| 스킬 | 역할 | 트리거 조건 |
|---|---|---|
| `add-source` | 소스 실사 → 설정 등록 → 수집기·파서·테스트 생성 절차 안내 | "새 데이터 소스 추가" 작업 시 |
| `add-company` | 기업 마스터 추가, 사업 모델 지정, 대상 페이지 등록 | 신규 분석 기업 승인 시 |
| `add-metric` | 지표 정의(정의문, 단위, 기간 유형, 임계치, 비교 가능 그룹) 작성 | 신규 지표 요구 시 |
| `fix-parser` | 저장된 실패 원본으로 파서 수정 + 회귀 테스트 추가 | `parse_failed` 이슈 발생 시 |
| `llm-role-eval` | 골든셋으로 역할 평가, 이전 버전과 비교 | 프롬프트 변경 시 |
| `data-incident` | 잘못된 수치 발견 시 원인 추적·정정 버전 생성·영향 보고서 목록화 | 데이터 오류 신고 시 |

### 3.7 데이터베이스 구조 개요

#### 3.7.1 주요 엔티티 및 관계

```mermaid
erDiagram
    company ||--o{ company_business_model : has
    company ||--o{ observation : about
    metric ||--o{ metric_definition : defined_by
    metric_definition ||--o{ observation : measures
    source ||--o{ raw_document : produces
    raw_document ||--o{ observation : evidences
    raw_document ||--o{ content_item : yields
    run ||--o{ task : contains
    task ||--o{ raw_document : collected
    observation ||--o{ change_event : triggers
    content_item ||--o{ change_event : triggers
    change_event ||--o{ insight_evidence : cited_in
    insight ||--o{ insight_evidence : cites
    insight }o--o{ planning_proposal : supports
    company ||--o{ feature_status : offers
    feature ||--o{ feature_status : tracked_in
    page_target ||--o{ page_snapshot : captured
    page_snapshot ||--o{ ux_change : compared
    content_item ||--o{ voc_label : classified
    observation ||--o{ validation_issue : flagged
    report ||--o{ report_item : contains
    llm_call }o--|| task : within
```

#### 3.7.2 엔티티 요약

| 엔티티 | 설명 | 핵심 필드 (요약) |
|---|---|---|
| `company` | 기업 마스터 | company_id, name_ko, name_en, region, listed, parent_company, phase, active |
| `company_business_model` | 기업별 사업 모델 (다대다) | company_id, business_model, valid_from, valid_to |
| `metric` | 지표 | metric_id, domain, name_ko, unit_default |
| `metric_definition` | 지표 정의(기업·출처별로 다를 수 있음) | definition_id, metric_id, definition_text, period_type, comparable_group, numerator_def, denominator_def |
| `source` | 소스 카탈로그 (설정 동기화) | source_id, tier, access_method, tos_status, robots_checked_at, cost_type, reliability_grade, status |
| `raw_document` | 수집 원본 | doc_id, source_id, url, fetched_at, content_hash, storage_key, ttl_until, mime |
| `content_item` | 기사·리뷰·공지·정책 페이지 단위 텍스트 | item_id, type, company_ids, published_at, title, summary, masked_text_ref, embedding |
| `observation` | 정량 지표값 (§2.9.1 전체 메타데이터) | observation_id, …, version, supersedes_id, validation_status |
| `validation_issue` | 검증 위반 기록 | issue_id, observation_id, rule_id, severity, resolution, resolved_by |
| `change_event` | 변화 이벤트 | event_id, type, company_id, severity, ref_ids, detected_at |
| `insight` | LLM 해석 | insight_id, role, facts, analysis, hypotheses, prompt_version, guard_status |
| `insight_evidence` | 인사이트 근거 연결 | insight_id, evidence_type, evidence_id |
| `planning_proposal` | 기획 제안 (§3.17) | proposal_id, fields(JSONB), priority_score, status, reviewer |
| `feature` / `feature_status` | 기능 분류 / 기업별 지원 현황 이력 | company_id, feature_id, supported, conditions, observed_at, evidence_id |
| `page_target` / `page_snapshot` / `ux_change` | 캡처 대상 / 캡처 / 변경 | viewport, image_key, dom_hash, diff_score, change_type |
| `voc_label` | 리뷰 분류 결과 | item_id, sentiment, pain_point_ids, request_ids, model, prompt_version |
| `run` / `task` | 실행·작업 | run_type, status, started_at, ended_at, error |
| `llm_call` | LLM 호출 원장 | role, model, prompt_version, input_hash, tokens_in/out, cost, schema_ok |
| `report` / `report_item` | 보고서 | report_type, period, file_key, sent_at |
| `user_feedback` | 사용자의 인사이트·제안 평가 | target_id, rating, comment |

### 3.8 API 구조 개요

| 그룹 | 엔드포인트 개요 | 용도 |
|---|---|---|
| `/companies` | 목록, 상세, 사업 모델 | 기업 마스터 |
| `/metrics` | 지표·정의 목록 | 툴팁, 필터 |
| `/observations` | 기업·지표·기간 필터 조회, 버전 이력 | 차트·표 |
| `/market` | 시장 지표 시계열, 분해(제조사·차종·지역) | 시장 분석 |
| `/listings` | 매물 집계 시계열 (관측 표시 포함) | 매물 분석 |
| `/traffic` | 트래픽·검색 지수 (공급사별 분리) | 트래픽 분석 |
| `/features` | 기능 매트릭스, 변경 이력 | 경쟁사 서비스 |
| `/ux` | 페이지 목록, 스냅샷, 전후 비교 | UI/UX |
| `/voc` | 분류 집계, 추이, 샘플(비식별) | VOC |
| `/events` | 변화 이벤트 피드 | 종합 대시보드, 알림 |
| `/insights` | 인사이트 + 근거 | 각 메뉴 하단 |
| `/proposals` | 기획 제안 목록·상세·상태 변경 | AI 기획 제안 |
| `/reports` | 보고서 목록·다운로드 | 자료실 |
| `/sources` | 소스 상태·품질 점수·실사 문서 | 데이터 소스 관리 |
| `/runs` | 실행 이력·task 상태·재실행 | 자동화 관리 |
| `/validation` | 검증 큐 조회·판정 | 데이터 운영 |
| `/adhoc` | 분석 요청 생성·결과 조회 | 온디맨드 |
| `/admin/config` | 설정 조회(읽기 전용) 및 변경 요청 | 관리 |

- 모든 수치 응답에는 `data_nature`, `source_id`, `as_of_date`, `validation_status`를 포함한다(프론트가 배지를 표시할 수 있도록).
- 권한: `viewer`, `planner`(제안 상태 변경), `data_ops`(검증 판정, 소스 pause), `admin`(설정).

### 3.9 BI 플랫폼 메뉴 및 화면 구조 (요구사항 §10 대응)

| # | 메뉴 | 목적 | 주요 사용자 | 핵심 지표/콘텐츠 | 데이터 소스 | 주요 기능 | 연계 |
|---|---|---|---|---|---|---|---|
| 1 | 종합 대시보드 | 오늘 알아야 할 변화 한눈에 | 전원 | 고영향 change_event, 시장 핵심 지표, 경쟁사 주요 변화, 신규 제안 수 | 전 메뉴 집계 | 이벤트 피드, 기간 선택, 데이터 신선도 표시 | 각 카드 → 해당 메뉴 상세 |
| 2 | 기업 실적 분석 | 경쟁사 재무·사업 성과 비교 | 경영기획, 기획 | 매출, 영업이익, 이익률, 판매/거래대수, YoY/QoQ | OpenDART, IR | 동일 사업 모델 비교, 정의 툴팁, 공시 원문 링크, 미공개 표시 | → 시장 분석(점유율), → 보고서 |
| 3 | 중고차 시장 분석 | 시장 성장·구조 파악 | 경영기획 | 이전등록 추이, 국산/수입, 제조사·차종·지역, 친환경차, 계절성 | 통계누리, KOSIS, 협회 | 분해 차트, 분모 명시 점유율 계산기 | → 기업 실적(점유율 분자) |
| 4 | 경쟁사 매물 분석 | 매물 규모·가격·구성 변화 | 기획, 사업 | 활성 매물, 신규, 노출 종료, 중앙값 가격, 노출 기간 | 매물 관측 (승인 시) | "관측 데이터" 경고 배지 상시, 차종별 필터 | → 시장 분석 시세 비교 |
| 5 | 트래픽 및 사용자 분석 | 관심도·이용 규모 추세 | 마케팅, 기획 | MAU/DAU(추정), 다운로드, 순위, 평점, 검색 지수 | 유료 데이터, 데이터랩, 스토어 | 공급사별 분리 표시, 상대지수 안내 | → VOC(평점 변화 원인) |
| 6 | 경쟁사 서비스 분석 | 기능·정책·프로모션 비교 | 기획 | 기능 매트릭스(§4.5 항목), 변경 이력, 프로모션 | 서비스 페이지, 보도자료, 뉴스 | 매트릭스 필터, 변경 타임라인, CSV/MD 내보내기 | → UI/UX(화면 근거), → 기획 제안 |
| 7 | UI/UX 벤치마킹 | 화면·여정 변화 파악 | 기획, 디자이너 | 페이지별 스냅샷, 변경 이력, 여정 단계 수, 패턴 사례 | 캡처 | 전후 슬라이더 비교, PC/모바일 토글, 패턴 태그 검색 | → 서비스 분석 |
| 8 | 고객 VOC 분석 | 불편사항과 요구 파악 | 기획, CS | 불편 유형 빈도·추이, 감성, 기능 요청, 경쟁사별 만족 요소 | 공개 리뷰 | 유형 드릴다운, 비식별 원문 샘플, "공개 리뷰 n건 기준" 표기 | → 기획 제안 근거 |
| 9 | 산업 및 기술 동향 | 정책·기술·투자 흐름 | 전원 | 이벤트 유형별 뉴스, 정책 변경, M&A, 신규 플랫폼 | 뉴스, 정부 발표 | 의미 검색, 기업 태그, 주간 요약 | → 신규 기업 후보 큐 |
| 10 | AI 서비스 기획 제안 | 근거 기반 기획안 | 기획 (Primary) | 제안 목록, 우선순위, 상태 | insight, 매트릭스, VOC | 근거 펼침, 상태 변경, 피드백, MD 내보내기 | ← 6, 7, 8, 9 |
| 11 | 보고서 및 자료실 | 정기 보고서 보관 | 전원 | 일·주·월·분기 보고서 | report | 검색, 다운로드, 구독 설정 | ← 전 메뉴 |
| 12 | 데이터 소스 관리 | 소스 상태·신뢰도 | 데이터 운영 | 소스별 상태, 최근 성공, 품질 점수, 약관 상태, 실사 문서 | source, task | pause/resume, 검증 큐 | → 13 |
| 13 | 에이전트 및 자동화 관리 | 실행·비용·오류 관리 | 데이터 운영, 관리자 | run 이력, 실패율, LLM 비용(역할별), 프롬프트 버전 | run, task, llm_call | 재실행, 예산 현황, 평가 점수 | ← 12 |

**공통 UI 규칙**: 모든 수치 옆에 신뢰 등급 배지(A/B/C), 기준일, 출처 링크를 둔다. 추정치는 점선, 관측치는 다른 색상으로 표시한다. 정의가 다른 지표는 같은 축에 그리지 않는다.

### 3.10 주요 산출물 파일 형식

| 산출물 | 형식 | 비고 |
|---|---|---|
| 설정 | YAML | 스키마 검증 후 로드 |
| 원본 | 원래 형식 (HTML, PDF, JSON, PNG) | Object Storage, TTL 정책 |
| 정규화 데이터 내보내기 | CSV, Parquet | 메타데이터 컬럼 포함 |
| LLM 출력 | JSON (JSON Schema 검증) | DB 저장 |
| 기능 비교 매트릭스 | JSON → CSV / Markdown 표 | 근거 링크 열 포함 |
| 보고서 | Markdown (원본) → HTML (메일·웹), PDF (선택) | 템플릿 기반 |
| 기획 제안 | JSON → Markdown | §3.17 템플릿 |
| UI diff | PNG (전/후/하이라이트) + JSON | |
| 로그 | JSON Lines | |
| 소스 실사 기록 | Markdown (`docs/sources/`) | 확인일·확인자 필수 |

### 3.11 환경변수 및 인증정보 관리

- 비밀값은 코드·설정 YAML·로그·프롬프트에 넣지 않는다. 운영은 시크릿 관리 서비스, 로컬은 `.env`(git 제외)를 쓴다.
- `.env.example`에 키 이름만 정의: `DATABASE_URL`, `OBJECT_STORAGE_*`, `LLM_API_KEY`, `OPENDART_API_KEY`, `KOSIS_API_KEY`, `DATA_GO_KR_API_KEY`, `NAVER_CLIENT_ID/SECRET`, 유료 데이터 키, `NOTIFY_*`, `SSO_*`, `LLM_MONTHLY_BUDGET`.
- API 키는 소스별 최소 권한으로 발급하고, 교체 주기를 runbook에 기록한다.
- 로그 출력 시 키·토큰 패턴 자동 마스킹.
- **외부 LLM 전송 정책**: `egress_filter`가 사내 문서 경로, 내부 키워드 사전, 개인정보 패턴이 포함된 입력을 차단한다. LLM 공급사 계약의 데이터 보관·학습 미사용 조건은 [확인 필요: 사내 보안 정책].

### 3.12 실행 로그 및 오류 관리

| 항목 | 방식 |
|---|---|
| 로그 형식 | JSON Lines, 공통 필드: `run_id`, `task_id`, `source_id`, `company_id`, `stage`, `level`, `duration_ms`, `error_code` |
| 오류 코드 체계 | `NET_*`, `RATE_*`, `ACCESS_*`, `PARSE_*`, `VALID_*`, `LLM_*`, `BUDGET_*`, `INFRA_*` |
| 실행 원장 | `run`, `task`, `llm_call` 테이블 (대시보드 13번 메뉴) |
| 알림 등급 | `critical`(인프라·접근 거부) 즉시, `warning`(파서 실패 연속, 품질 저하) 일간 요약, `info` 대시보드만 |
| 보존 | 실행 로그 90일, 원장 테이블 영구(집계 보존) [가정] |
| Runbook | 오류 코드별 대응 절차 `docs/runbooks/` |

### 3.13 테스트 및 품질 검증 전략

| 레벨 | 대상 | 방법 | 통과 기준 |
|---|---|---|---|
| 단위 | metrics, normalizer, validator, deduplicator | 경계값·단위 변환·성장률 계산 테스트 | 계산 함수 커버리지 높게 유지(목표 90%+) |
| 파서 회귀 | 소스별 parser | `tests/fixtures`의 저장된 원본 → 기대 결과 | 전 픽스처 통과. 파서 수정 시 실패 사례를 픽스처에 추가 |
| 통합 | 수집 → 저장 → 이벤트 | 모의 서버 + 테스트 DB로 run 전체 실행 | 상태 전이·부분 실패 시나리오 통과 |
| 데이터 계약 | observation | 필수 메타데이터·상태값 검증 | 위반 0 |
| LLM 역할 평가 | 각 역할 | 골든셋(사람 라벨): 추출 정확도, 분류 일치도, 근거 연결율, 금지 표현 비율 | 역할별 기준치 (예: 추출 정확도 ≥ 95%, 근거 없는 수치 0건) [가정: Phase 1에서 실측 후 확정] |
| 수치 정확성 감사 | 대시보드 수치 | 월 1회 무작위 샘플 원문 대조 | 오류율 목표 0%, 발견 시 `data-incident` 절차 |
| 사용자 피드백 | 인사이트·제안 | 유용성 평가 수집 | 추이 모니터링, 낮은 평가 사례를 골든셋에 반영 |

### 3.14 운영 비용 관리 방안

| 영역 | 방안 |
|---|---|
| LLM 호출량 | 변경분만 분석, 입력 해시 캐시, 리뷰·기사 배치 처리, 긴 문서는 관련 섹션만 추출해 전달 |
| 모델 등급 | 분류·추출 = 경량, 요약·해석 = 중간, 기획·충돌 = 상위. `llm.yaml`로 역할별 지정 |
| 비동기 배치 | 즉시성이 필요 없는 대량 분류는 배치 처리 API 활용 [확인 필요: 공급사 할인 조건] |
| 프롬프트 캐싱 | 고정 시스템 프롬프트·분류 체계는 캐시 가능한 구조로 배치 |
| 예산 가드 | 월 예산 상한, 80% 경고·강등, 100% 중단 (§2.6) |
| 인프라 | 단일 VM + 관리형 DB 최소 사양으로 시작, 스크린샷은 압축·수명주기 정책 |
| 유료 데이터 | Phase 2에서 무료 대체 지표로 충분한지 먼저 평가 후 계약 |
| 비용 가시화 | 역할별·run_type별 비용을 13번 메뉴에 표시 |

### 3.15 향후 확장 및 유지보수 전략

- **수집기 플러그인 구조**: 소스 유형별 공통 인터페이스(`fetch`, `parse`, `healthcheck`)를 두어 신규 소스는 설정 + 파서만 추가한다.
- **설정 기반 확장**: 기업·지표·주기·페이지 추가는 코드 변경 없이 YAML로.
- **프롬프트 버전 관리**: 모든 LLM 출력에 `prompt_version`을 기록하고, 변경 시 골든셋 평가를 통과해야 배포한다.
- **스키마 진화**: DB 마이그레이션 도구 사용, observation은 append-only이므로 재처리 시 신규 version으로 기록.
- **멀티 테넌트 대비(Phase 4)**: `tenant_id`를 처음부터 주요 테이블에 예약해 두는 것을 검토한다 [옵션]. 범용 SaaS 전환 여부는 Phase 4에서 결정한다.
- **해외 확장**: 통화·회계 기준(K-IFRS/US GAAP 등) 필드를 `metric_definition`에 포함해 직접 비교를 막는다.
- **ADR**: 주요 결정은 `docs/decisions/`에 기록한다.

### 3.16 설정 파일 구조 개요

| 파일 | 주요 키 (개요) |
|---|---|
| `companies.yaml` | `company_id`, `names`, `region`, `business_models[]`, `listed`, `parent`, `phase`, `dart_corp_code`, `aliases[]`(뉴스 매칭용), `pages_ref` |
| `sources.yaml` | `source_id`, `tier`, `access_method`, `endpoint_ref`, `auth_env`, `tos_status`, `tos_checked_at`, `robots_checked_at`, `rate_limit`, `cost_type`, `refresh_cycle`, `reliability_grade`, `status`, `audit_doc` |
| `metrics.yaml` | `metric_id`, `domain`, `unit`, `period_types[]`, `allowed_range`, `change_threshold`, `comparable_group`, `requires[]`(예: 점유율의 분모 정의) |
| `schedules.yaml` | `run_type`, `cron` 또는 `trigger`, `tasks[]`, `llm_roles[]`, `report_template` |
| `llm.yaml` | `role`, `model_tier`, `max_input_tokens`, `max_output_tokens`, `batch`, `cache`, `monthly_budget`, `degrade_policy` |
| `pages.yaml` | `page_id`, `company_id`, `url`, `viewports[]`, `journey_step`, `ignore_selectors[]`, `capture_cycle` |

### 3.17 서비스 기획 제안 템플릿 (요구사항 §11 대응)

`planning_proposal` JSON 필드 (Markdown 렌더 시 같은 순서):

| 필드 | 내용 | 작성 규칙 |
|---|---|---|
| `title` | 기획 과제명 | |
| `background` | 기획 배경 | |
| `market_evidence[]` | 시장·경쟁사 분석 근거 | evidence_id 필수 |
| `voc_evidence[]` | 관련 고객 VOC | 집계 수치 + 비식별 예시, "공개 리뷰 n건 기준" |
| `problem` | 해결하려는 문제 | |
| `target_users` | 타깃 사용자 | |
| `proposal` | 제안 기능·서비스 | |
| `user_scenarios[]` | 사용자 시나리오 | |
| `requirements[]` | 주요 요구사항 | |
| `expected_effects[]` | 예상 기대 효과 | 정성 서술. 수치는 `hypothesis: true` 표기 |
| `kpis[]` | 핵심 성과 지표 | `{name, definition, measurement_method, baseline: "내부 데이터 필요", target: "가설"}` |
| `validation_plan` | 검증 방법 | A/B, 파일럿, 인터뷰 등 |
| `implementation_difficulty` | 구현 난이도 (1~5) | 근거 서술 |
| `business_impact` | 사업적 영향도 (1~5) | 근거 서술 |
| `priority_score` | 우선순위 | **코드가 산식으로 계산** (예: 영향도 × 근거 강도 / 난이도) [가정: 산식은 기획팀과 확정] |
| `risks[]`, `open_questions[]` | 위험 요소 및 추가 확인 사항 | |
| `references[]` | 참고 자료·출처 | URL·기준일 |
| `claim_types` | 각 문장의 사실/분석/가설/제안 구분 | output_guard 검사 대상 |

---

## 4. 단계별 구축 로드맵

### 4.1 Phase 0. 준비 및 실사 (선행 단계)

| 항목 | 내용 |
|---|---|
| 목표 | 구현 전 확정해야 할 사실과 의사결정을 끝낸다 |
| 범위 | Tier 1~2 소스 실사(API, 약관, 한도, 비용), 법무 검토 요청(매물 관측, 리뷰 수집, 뉴스 저장), 사내 보안 검토(외부 LLM 사용), 인프라·SSO·메신저 확인, MVP 프론트 방식 결정, 지표 정의 초안 |
| 완료 기준 | `sources.yaml`의 Phase 1 소스 전부 `status: verified`, 법무·보안 검토 요청 접수(결과 대기 항목은 Phase 2 선행 조건으로 명시), ADR 3건 이상(스택, 프론트, LLM 정책) |
| 위험 | 법무 검토 지연 → Phase 2 매물·VOC 일정 영향 |

### 4.2 Phase 1. MVP 구축

| 항목 | 내용 |
|---|---|
| 목표 | 케이카·엔카·KB차차차·헤이딜러·당근 중고차 5개사의 **공식 데이터 + 뉴스 + 서비스 변경**을 매일 자동 파악하고 보고서로 받는다 |
| 구현 범위 | 설정 파일 체계, run_controller·스케줄러, OpenDART 수집·재무 정규화, 시장 통계(통계누리·KOSIS·협회) 수집, 뉴스·보도자료 수집 및 `intel-analyst` 분류·요약, 서비스·정책 페이지(기업당 핵심 5~10개) 변경 감지, validator(V-001~V-012, V-015), observation 저장·버전, change_detector, `report-writer` 일간·주간 보고서, 메뉴 1·2·3·9·11·12·13 (기본형), 검증 큐 |
| 선행 조건 | Phase 0 완료, DB·스토리지·LLM API 키 확보 |
| 우선순위 | ① 데이터 계약·검증 → ② 공시·통계 수집 → ③ 뉴스·변경 감지 → ④ 보고서 → ⑤ 대시보드 |
| 완료 기준 | (1) 일간 run이 2주 연속 사람 개입 없이 완료(부분 실패 허용, 알림 정상) (2) 대시보드 수치 무작위 샘플 원문 대조 오류 0건 (3) 모든 수치에 출처·기준일·데이터 성격 표시 (4) 일간·주간 보고서가 정해진 시각에 도착 (5) 기획팀 파일럿 사용자의 유용성 피드백 수집 시작 (6) 월 LLM 비용이 예산 내 |
| 주요 위험 | 비상장사·서비스 단위 실적 미공개 → `not_disclosed` 처리로 대응 / PDF 표 추출 정확도 → 검증 큐 운영 / 뉴스 동명이인·기업명 오매칭 → `aliases` + 분류 검증 |

### 4.3 Phase 2. 데이터 분석 고도화

| 항목 | 내용 |
|---|---|
| 목표 | 관측 데이터(매물·트래픽·VOC·UI)를 추가해 "경쟁사가 지금 무엇을 바꾸고, 고객이 무엇에 불편해하는가"를 답한다 |
| 구현 범위 | 매물 집계 관측(법무 승인 범위 내), 트래픽(데이터랩, 스토어 순위·평점, 유료 데이터 계약 시), `voc-analyst` + VOC 분류 체계, 화면 캡처·diff + `ux-analyst`, 기능 비교 매트릭스(`features.yaml`), 메뉴 4·5·6·7·8, 첫차·보배드림·리본카·현대/기아 인증중고차 추가, Next.js 프론트 전환 [옵션] |
| 선행 조건 | 법무 승인(매물·리뷰), 유료 데이터 계약 여부 결정, Phase 1 완료 기준 충족 |
| 우선순위 | ① 기능 매트릭스·UI 변경 → ② VOC → ③ 트래픽 → ④ 매물 (법무 결과에 따라 순서 조정) |
| 완료 기준 | (1) UI 변경 감지의 오탐(동적 콘텐츠)이 주간 검수에서 허용 수준 이하 [가정: 기준 Phase 2 초 확정] (2) VOC 분류가 골든셋 기준치 통과 (3) 매물 지표에 "관측" 표시 및 판매량 오해 방지 문구 상시 노출 (4) 기능 매트릭스 전 항목에 근거 링크 |
| 주요 위험 | 경쟁사 사이트 구조 변경 빈발 → 파서 유지보수 부담 / 접근 차단 → 즉시 pause 정책 / VOC 표본 편향 |

### 4.4 Phase 3. 서비스 기획 자동화

| 항목 | 내용 |
|---|---|
| 목표 | 수집·분석 결과에서 **검토 가능한 기획 제안 초안**을 정기적으로 생성한다 |
| 구현 범위 | `planning-strategist`, 기획 제안 템플릿·우선순위 산식, 사용자 여정 분석(구매·판매 단계 비교), KPI·검증 계획 생성, 제안 상태 관리·피드백 루프, 메뉴 10, 온디맨드 분석 요청 |
| 선행 조건 | Phase 2의 매트릭스·VOC·UX 데이터가 최소 1~2개월 누적 [가정] |
| 우선순위 | ① 제안 템플릿·근거 연결 → ② 우선순위 산식 → ③ 여정 분석 → ④ 온디맨드 |
| 완료 기준 | (1) 모든 제안이 템플릿 필수 항목·근거 링크 충족 (2) 근거 없는 수치·확정 예측 0건(output_guard) (3) 기획팀이 월간 제안 중 일정 비율 이상을 "검토 가치 있음"으로 평가 [가정: 비율은 Phase 3 초 합의] |
| 주요 위험 | 그럴듯하지만 근거가 약한 제안 → 근거 강도 점수 노출, 사람 승인 필수 / 내부 데이터 없이 KPI 기준선 불가 → "내부 데이터 필요"로 명시 |

### 4.5 Phase 4. 플랫폼 확장

| 항목 | 내용 |
|---|---|
| 목표 | 해외·타 산업으로 범위를 넓히고 사용자별 맞춤 경험을 제공한다 |
| 구현 범위 | 해외 경쟁사(Carvana, CarMax, Auto Trader, Cars.com, CarGurus, AutoScout24, CarSensor) IR·서비스 분석, 타 산업 UX 벤치마킹, 사용자별 대시보드·알림 구독, 맞춤 분석, 범용 SaaS 가능성 검토(멀티 테넌트, 업종 설정 분리) |
| 선행 조건 | Phase 3 안정화, 해외 데이터 소스 실사, 다국어·통화 처리 |
| 완료 기준 | 해외 기업 데이터가 회계 기준·통화 표기와 함께 분리 표시, 사용자 구독 알림 운영, SaaS 검토 보고서 |
| 주요 위험 | 해외 약관·저작권 차이, 데이터 비용 증가, 범용화로 인한 핵심 사용자 가치 희석 |

### 4.6 로드맵 요약

```mermaid
gantt
    dateFormat  YYYY-MM-DD
    title 구축 로드맵 (기간은 가정, 착수일 기준 상대 일정)
    section Phase 0
    실사·법무·보안 검토      :p0, 2027-01-04, 3w
    section Phase 1
    데이터 계약·검증         :p1a, after p0, 2w
    공시·통계 수집          :p1b, after p1a, 3w
    뉴스·변경 감지·보고서    :p1c, after p1b, 3w
    기본 대시보드·안정화     :p1d, after p1c, 3w
    section Phase 2
    매트릭스·UI·VOC·트래픽  :p2, after p1d, 10w
    section Phase 3
    기획 제안 자동화         :p3, after p2, 8w
    section Phase 4
    확장                    :p4, after p3, 12w
```

> 일정은 1~2인 개발 + Claude Code 활용을 가정한 참고치다. 법무 검토 결과와 인력에 따라 조정한다.

---

## 5. 가정 및 추가 검토 항목

| # | 항목 | 유형 | 영향 Phase | 담당(제안) |
|---|---|---|---|---|
| Q1 | OpenDART·KOSIS·공공데이터포털·통계누리·데이터랩의 실제 제공 범위, 호출 한도, 갱신 시점 | 확인 필요 | 1 | 개발 (source-auditor) |
| Q2 | 경쟁사 웹사이트 robots.txt·이용약관상 서비스 페이지 관측·캡처 허용 여부 | 확인 필요 (약관·robots 준수 규칙은 유지) | 1~2 | 본인 (source-auditor로 확인) |
| Q3 | 매물 데이터 관측 허용 범위 (사이트 약관·robots 기준. 법무 검토는 해당 없음, 약관이 허용하지 않거나 확인 전이면 `forbidden` 유지) | 확인 필요 (약관) | 2 | 본인 |
| Q4 | 앱 리뷰 수집의 공식 경로와 약관 범위 | 확인 필요 (약관) | 2 | 본인 |
| Q5 | ~~뉴스 원문 임시 저장(TTL) 및 요약 게시의 사내 저작권 기준~~ | **해당 없음 (개인 프로젝트: 사내 법무 기준 없음)**. 단, 보수적 기본값(제목·URL·발행일·자체 요약만 저장, 원문은 TTL 후 삭제)은 유지 | 1 | — |
| Q6 | ~~외부 LLM API 사용에 대한 사내 보안 정책, 데이터 보관 조건~~ | **해당 없음 (개인 프로젝트: 사내 보안 정책 없음)**. 단, API 키·개인정보를 외부 LLM에 보내지 않는 기본 원칙은 유지 | 0 | — |
| Q7 | 비상장 경쟁사의 감사보고서 공시 여부, KB차차차·당근 중고차 실적 분리 공시 여부 | 확인 필요 | 1 | 개발 |
| Q8 | 이전등록 통계의 사업자 거래 포함 범위 등 점유율 분모 정의 | 확인 필요 | 1 | 기획 + 개발 |
| Q9 | 유료 데이터(모바일인덱스·와이즈앱·Similarweb) 계약 여부와 예산 | 의사결정 | 2 | 기획팀 |
| Q10 | ~~사내 표준 인프라·SSO·메신저~~ | **해당 없음 (개인 프로젝트: 사내 시스템 연동 없음)**. 인프라·알림 수단은 본인이 선택 | 0 | — |
| Q11 | MVP 프론트엔드 방식 (BI 도구 vs 맞춤 개발) | 의사결정 | 0 | 기획팀 + 개발 |
| Q12 | 우선순위 산식, 기획 제안 평가 기준 | 의사결정 | 3 | 기획팀 |
| Q13 | 월 LLM·인프라 예산 상한 | 의사결정 | 0 | 기획팀 |
| Q14 | 보고서 수신자, 발송 시각, 경영진 보고서 형식 | 의사결정 | 1 | 기획팀 |
| Q15 | ~~케이카 내부 데이터 연동 여부와 방식 (사내 LLM 또는 비LLM 처리)~~ | **해당 없음 (개인 프로젝트: 케이카 내부 데이터를 다루지 않음)** | 4 | — |

---

## 6. 부록

### 6.1 목표 질문 → 데이터·메뉴 매핑 (요구사항 §2 대응)

| 목표 질문 | 필요 데이터 | 주 소스 | 메뉴 | Phase | 한계 |
|---|---|---|---|---|---|
| 국내 중고차 시장은 성장하고 있는가? | 이전등록 추이, 시장 규모 추정 | 통계누리, KOSIS, 협회 | 3 | 1 | 이전등록 ≠ 실거래 시장 규모. 정의 명시 |
| 경쟁사는 차량을 얼마나 판매·거래하는가? | units_sold, units_traded | 공시, IR, 보도자료 | 2 | 1 | 비상장·서비스 단위 미공개 가능 |
| 매출·영업이익·점유율 변화는? | 재무, 점유율 | OpenDART, 통계 | 2, 3 | 1 | 점유율은 분모 정의 필수 |
| 등록 매물 수·가격 변화는? | 매물 관측 | 경쟁사 사이트 | 4 | 2 | 법무 승인 필요, 관측치 |
| 새로 출시·개선한 서비스는? | 서비스 페이지 변경, 보도자료 | 사이트, 뉴스룸 | 6, 7 | 1 | 로그인 뒤 기능은 관측 불가 |
| 고객의 주요 불편사항은? | 리뷰 분류·빈도 | 앱스토어 | 8 | 2 | 표본 편향 |
| 국내외 플랫폼 차별화 전략은? | 기능 매트릭스, IR 전략 서술 | 사이트, IR | 6, 9 | 2, 4 | 해석은 분석·가설 |
| 케이카에 적용할 신규 기능·개선 방향은? | insight 종합 | 전체 | 10 | 3 | 내부 데이터 없이 효과 확정 불가 |
| 향후 사업 기회와 위험은? | 트렌드, 정책, 투자 | 뉴스, 정부 발표 | 9, 10 | 1~3 | 가설로 표기 |

### 6.2 기능 분류 체계 초안 (`config/taxonomy/features.yaml`, 요구사항 §4.5)

`search_filter`, `vehicle_detail`, `compare`, `sell_my_car`, `buy_online`, `p2p_trade`, `listing_registration`, `inspection_diagnosis`, `auto_finance`, `insurance`, `online_title_transfer`, `escrow_payment`, `chat_consultation`, `home_delivery`, `warranty_refund`, `ai_recommendation`, `personalization`, `promotion`
각 항목의 기업별 상태: `supported`(지원), `partial`(조건부), `not_supported`(미지원 확인), `unknown`(확인 불가) + 조건 텍스트 + 근거 ID + 관측일.

### 6.3 VOC 불편 유형 분류 체계 초안 (`config/taxonomy/voc.yaml`)

`listing_accuracy`(허위·불일치 매물), `price_transparency`, `inspection_trust`, `app_performance`, `search_usability`, `consultation_response`, `delivery_process`, `refund_warranty`, `finance_process`, `sell_price_offer`, `dealer_behavior`, `notification_spam`, `account_login`, `other`
분류 체계는 운영 중 `other` 비율과 신규 라벨 제안을 바탕으로 분기별 개정한다(사람 승인).

### 6.4 변경 이력

| 버전 | 날짜 | 내용 |
|---|---|---|
| v0.1 | 2026-12-08 | 초안 작성 |
| v0.1.1 | 2026-12-08 | Phase 1 첫 단계 구현 반영: DB는 SQLAlchemy 2.0 + Alembic 확정, Phase 1 테이블 18개만 생성(feature·page_*·ux_change·voc_label·planning_proposal·pgvector 제외), `observation` append-only를 DB 트리거로 강제(validation_status 외 UPDATE·DELETE 차단), enum은 VARCHAR+CHECK, 시장 지표용 `company_id='market'`은 FK 없이 저장, `config/taxonomy/events.yaml`은 부록에 초안이 없어 미작성 |
| v0.1.2 | 2026-12-08 | validator(V-001~V-015)와 observation 저장 계층 구현 반영: 규칙의 위반 동작·허용 오차를 `config/validation.yaml`로 분리(수치는 전부 [가정]), `rejected` 입력은 `observation`에 저장하지 않고 신규 테이블 `ingest_rejection`(Alembic 0002)에 원본 payload와 함께 기록, 지표 정의(`metric_definition`)가 미등록이면 `STORE-001`로 거부, 같은 출처의 값 변경은 새 version(+이전 행 superseded)·다른 출처의 값 불일치는 `conflict`, V-010은 `split_by_definition`, V-014는 `processing/privacy.mask_pii`로 구현. OpenDART 소스 실사 초안: `docs/sources/opendart.md`(`sources.yaml` 상태는 사람 검토 전까지 `unverified` 유지) |
| v0.1.3 | 2026-12-08 | 본 프로젝트는 **회사 업무가 아닌 개인 토이 프로젝트**임을 명시. §5의 법무·보안·사내 승인 관련 항목(Q5, Q6, Q10, Q15)을 "해당 없음"으로 정리하고 Q2·Q3·Q4는 사이트 약관·robots 준수 확인으로 재정의(담당 = 본인). 사이트 약관·robots 준수 규칙(`tos_status`, `robots_checked_at`, 접근 차단 시 `paused`)은 변경 없음. **본문 다른 절(§1.6, §1.8, §3.2, §3.11, §4 등)의 법무·사내 표현은 아직 정리하지 않았다** |
