"""observation 중복 판정 (설계서 §2.9.2, §2.5.2). 순수 함수이며 DB 에 접근하지 않는다.

같은 자연키(company, metric, definition, period, source)에 대해:
  - 기존 최신 값이 없으면           → NEW        (version 1)
  - 값·단위·가용 상태가 모두 같으면  → DUPLICATE  (저장하지 않음)
  - 값이 다르면                     → REVISION   (version+1, 이전 행은 superseded)
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum


class Decision(StrEnum):
    NEW = "new"
    DUPLICATE = "duplicate"
    REVISION = "revision"


@dataclass(frozen=True)
class ExistingRow:
    observation_id: str
    version: int
    value: Decimal | None
    unit: str
    availability_status: str


def decide(
    existing: ExistingRow | None,
    value: Decimal | None,
    unit: str | None,
    availability_status: str | None,
) -> Decision:
    if existing is None:
        return Decision.NEW
    if (
        existing.value == value
        and existing.unit == unit
        and existing.availability_status == availability_status
    ):
        return Decision.DUPLICATE
    return Decision.REVISION
