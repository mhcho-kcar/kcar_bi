"""JSON Lines 로깅 (설계서 §3.12). 공통 필드를 항상 같은 키로 낸다."""

from __future__ import annotations

import json
import logging
import re
from datetime import UTC, datetime
from typing import Any

COMMON_FIELDS = (
    "run_id", "task_id", "source_id", "company_id", "stage", "level", "duration_ms", "error_code",
)  # fmt: skip

# 키·토큰 패턴 자동 마스킹 (쿼리스트링의 crtfc_key=... 등)
_SECRET = re.compile(r"(?i)(crtfc_key|api[_-]?key|token|secret|password)=([^&\s\"']+)")

logger = logging.getLogger("autobi")


def mask_secrets(text: str) -> str:
    return _SECRET.sub(lambda m: f"{m.group(1)}=***", text)


def log_event(level: str, message: str, **fields: Any) -> dict[str, Any]:
    """공통 필드(없으면 null)를 채운 한 줄 JSON 로그를 남기고 레코드를 반환한다."""
    record: dict[str, Any] = {k: None for k in COMMON_FIELDS}
    record.update(
        {k: (str(v) if k.endswith("_id") and v is not None else v) for k, v in fields.items()}
    )
    record["level"] = level
    record["message"] = mask_secrets(message)
    record["ts"] = datetime.now(UTC).isoformat()
    for k, v in record.items():
        if isinstance(v, str):
            record[k] = mask_secrets(v)
    logger.log(
        getattr(logging, level.upper(), logging.INFO), json.dumps(record, ensure_ascii=False)
    )
    return record
