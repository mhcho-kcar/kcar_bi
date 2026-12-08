# AUTO_BI

중고차 산업 BI 플랫폼 및 에이전트 시스템. 케이카 서비스 기획팀이 시장·경쟁사 변화를 근거와 함께 파악하도록 지원한다.

- 설계서(단일 기준): [AUTO_BI_MASTER_PLAN.md](./AUTO_BI_MASTER_PLAN.md)
- 작업 지침: [CLAUDE.md](./CLAUDE.md)
- 현재 단계: Phase 1 첫 단계 — 폴더 구조, 설정 파일, DB 스키마, validator(V-001~V-015), observation 저장 계층. 수집기·LLM 역할·화면은 아직 없다.

## 개발 환경

필요한 것: [uv](https://docs.astral.sh/uv/), Docker (Compose v2).

### 1. 환경변수

```bash
cp .env.example .env
```

`.env` 는 커밋하지 않는다. 저장소의 `.env.example` 에는 키 이름만 있고, 값은 직접 정해서 채운다.

| 키 | 설명 |
|---|---|
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | 로컬 DB 컨테이너가 만들 계정과 DB 이름 (필수, 비어 있으면 compose 가 실행을 거부한다) |
| `POSTGRES_PORT` | 호스트에 열 포트. 비우면 5432 |
| `DATABASE_URL` | 앱·Alembic 접속 문자열. 예: `postgresql+psycopg://<사용자>:<비밀번호>@localhost:<포트>/<DB 이름>` |
| `TEST_DATABASE_URL` | 통합 테스트용. 개발 DB와 같은 값을 써도 된다(각 테스트는 롤백됨). 비우면 통합 테스트는 건너뛴다 |

### 2. 로컬 PostgreSQL 16 실행

```bash
docker compose up -d db
```

```bash
docker compose ps
```

`STATUS` 가 `healthy` 가 될 때까지 기다린다. 데이터는 도커 볼륨 `autobi-pgdata` 에 저장되어 컨테이너를 재시작해도 유지된다. 포트는 `127.0.0.1` 에만 열린다.

```bash
docker compose stop db
```

위 명령은 중지만 하고 데이터는 유지한다. 데이터까지 초기화하려면 컨테이너를 내린 뒤 `autobi-pgdata` 볼륨을 직접 삭제해야 하며, 이 작업은 되돌릴 수 없으니 필요할 때만 한다.

### 3. 스키마 적용과 테스트

`.env` 값을 셸에 올린 뒤 실행한다.

```bash
set -a && source .env && set +a
```

```bash
uv sync
```

```bash
uv run alembic upgrade head
```

```bash
uv run pytest
```

`TEST_DATABASE_URL` 이 설정되어 있으면 DB 통합 테스트(스키마 제약, append-only, 저장 계층)도 함께 실행된다.

DB 접속 확인:

```bash
docker compose exec db psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c '\dt'
```

> 이 README 의 docker 절차는 이 저장소의 개발 세션(도커 데몬 없음)에서는 실행해 보지 못했다. 설정 파일 문법만 `docker compose config` 로 확인했다. 로컬에서 처음 실행할 때 문제가 있으면 알려 달라.

### 4. 기업 실적 화면

DB(`DATABASE_URL`)에 저장된 `corp_perf` 관측값을 출처·기준일과 함께 보여주는 읽기 전용 화면이다.

```bash
uv run uvicorn --factory autobi.api.app:create_default_app --port 8000
```

- `http://localhost:8000/` — 표 화면(기업·지표 필터). `GET /api/corp-perf` — 같은 데이터 JSON. `GET /healthz`.
- 화면은 저장된 값을 그대로 표시하며 계산·추정을 하지 않는다. 수집기가 아직 없으므로 데이터가 없으면 빈 상태 안내가 표시된다.
