"""V-014: 텍스트 내 개인정보 마스킹. 리뷰·커뮤니티 수집 직후 저장 전에 적용한다."""

from __future__ import annotations

import re
from dataclasses import dataclass

# 한국 휴대전화·유선전화, 이메일, 차량번호(구형 12가1234 / 신형 123가4567)
_PATTERNS: tuple[tuple[str, re.Pattern[str], str], ...] = (
    ("phone", re.compile(r"(?<!\d)0\d{1,2}[-.\s]?\d{3,4}[-.\s]?\d{4}(?!\d)"), "[전화번호]"),
    ("email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[이메일]"),
    ("plate", re.compile(r"(?<!\d)\d{2,3}\s?[가-힣]\s?\d{4}(?!\d)"), "[차량번호]"),
)


@dataclass(frozen=True)
class MaskResult:
    text: str
    found: tuple[str, ...]  # 마스킹한 패턴 종류


def mask_pii(text: str) -> MaskResult:
    found: list[str] = []
    for name, pat, repl in _PATTERNS:
        text, n = pat.subn(repl, text)
        if n:
            found.append(name)
    return MaskResult(text, tuple(found))
