# AUTO_BI

중고차 산업 BI 플랫폼 및 에이전트 시스템. 케이카 서비스 기획팀이 시장·경쟁사 변화를 근거와 함께 파악하도록 지원한다.

- 설계서(단일 기준): [AUTO_BI_MASTER_PLAN.md](./AUTO_BI_MASTER_PLAN.md)
- 작업 지침: [CLAUDE.md](./CLAUDE.md)
- 현재 단계: Phase 0 → Phase 1 첫 단계 (폴더 구조, 설정 파일, DB 스키마). 수집기·LLM 역할·화면은 아직 없다.

## 개발 환경

```bash
cp .env.example .env   # 값은 직접 채운다 (커밋 금지)
uv sync
uv run pytest
```
