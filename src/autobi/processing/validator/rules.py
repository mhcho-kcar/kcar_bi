"""검증 규칙 V-001 ~ V-015 (설계서 §2.8.2). 각 규칙은 위반 상세 문자열 목록을 반환한다(없으면 빈 목록).

위반 시 동작(rejected/warning/...)은 config/validation.yaml 이 정한다. 여기서는 판정만 한다.
수치 파라미터도 모두 ValidationParams 에서 읽으며 코드에 상수로 박지 않는다.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from decimal import Decimal
from urllib.parse import urlparse

from autobi.core.config import ValidationParams

from .models import ObservationInput, ValidationContext

BUSINESS_MODELS = {
    "direct_sales", "listing_marketplace", "auction", "p2p",
    "certified_pre_owned", "sell_my_car", "community", "other",
}  # fmt: skip
DATA_NATURES = {"official", "third_party", "observed", "estimated"}
COLLECTION_METHODS = {"api", "file", "scrape", "capture", "manual", "llm_extract"}
AVAILABILITY = {"available", "not_disclosed", "not_collectable", "needs_check"}
PERIOD_TYPES = {"month", "quarter", "year", "cumulative", "point"}

Check = Callable[[ObservationInput, ValidationContext, ValidationParams], list[str]]


def _blank(v: object) -> bool:
    return v is None or (isinstance(v, str) and not v.strip())


def v001_metadata(o: ObservationInput, c: ValidationContext, p: ValidationParams) -> list[str]:
    out = [f"필수 필드 누락: {f}" for f in p.required_fields if _blank(getattr(o, f, None))]
    if o.value is None and o.availability_status == "available":
        out.append("value 가 없는데 availability_status 가 available")
    for field_, allowed in (
        ("business_model", BUSINESS_MODELS),
        ("data_nature", DATA_NATURES),
        ("collection_method", COLLECTION_METHODS),
        ("availability_status", AVAILABILITY),
        ("period_type", PERIOD_TYPES),
    ):
        val = getattr(o, field_)
        if not _blank(val) and val not in allowed:
            out.append(f"{field_} 허용 값 아님: {val!r}")
    return out


def v002_source(o: ObservationInput, c: ValidationContext, p: ValidationParams) -> list[str]:
    out: list[str] = []
    if not _blank(o.source_url):
        u = urlparse(o.source_url or "")
        if u.scheme not in ("http", "https") or not u.netloc:
            out.append(f"source_url 형식 오류: {o.source_url!r}")
    if not _blank(o.source_id) and o.source_id not in c.registered_source_ids:
        out.append(f"등록되지 않은 source_id: {o.source_id!r}")
    return out


def v003_unit(o: ObservationInput, c: ValidationContext, p: ValidationParams) -> list[str]:
    if _blank(o.unit):
        return []  # 누락은 V-001
    unit = o.unit or ""
    out: list[str] = []
    if any(tok in unit for tok in p.unnormalized_unit_tokens):
        out.append(f"배수 정규화 미완료 단위: {unit!r}")
    elif unit not in c.allowed_units:
        out.append(f"metrics.yaml 허용 단위 목록에 없음: {unit!r}")
    elif c.metric is not None and unit != c.metric.unit:
        out.append(
            f"지표 {c.metric.metric_id} 의 단위는 {c.metric.unit!r} 이어야 함 (입력 {unit!r})"
        )
    return out


def v004_period(o: ObservationInput, c: ValidationContext, p: ValidationParams) -> list[str]:
    if o.period_start is None or o.period_end is None:
        return []
    out: list[str] = []
    if o.period_start > o.period_end:
        return [f"period_start({o.period_start}) > period_end({o.period_end})"]
    days = (o.period_end - o.period_start).days + 1
    pt = o.period_type
    if pt in p.period_span_days:
        lo, hi = p.period_span_days[pt]
        if not lo <= days <= hi:
            out.append(f"기간 {days}일은 {pt} 유형과 맞지 않음 (허용 {lo}~{hi}일)")
    elif pt == "point" and days != 1:
        out.append(f"point 유형은 시작일과 종료일이 같아야 함 ({days}일)")
    if c.metric is not None and pt is not None and pt not in c.metric.period_types:
        # 누적 슬롯 혼용은 V-005 가 담당하므로 여기서는 중복 보고하지 않는다
        if "cumulative" not in (pt, *c.metric.period_types):
            out.append(f"지표 {c.metric.metric_id} 에 허용되지 않는 기간 유형: {pt}")
    return out


def v005_cumulative(o: ObservationInput, c: ValidationContext, p: ValidationParams) -> list[str]:
    if c.metric is None or o.period_type is None:
        return []
    allowed = c.metric.period_types
    out: list[str] = []
    if o.period_type == "cumulative" and "cumulative" not in allowed:
        out.append(f"누적 값이 기간 지표 {c.metric.metric_id} 슬롯에 들어옴")
    if o.period_type != "cumulative" and allowed == ["cumulative"]:
        out.append(f"기간 값이 누적 지표 {c.metric.metric_id} 슬롯에 들어옴")
    if c.definition_period_type is not None and (
        (o.period_type == "cumulative") != (c.definition_period_type == "cumulative")
    ):
        out.append("입력의 누적/기간 구분이 metric_definition.period_type 과 다름")
    return out


def v006_range(o: ObservationInput, c: ValidationContext, p: ValidationParams) -> list[str]:
    if o.value is None or c.metric is None or c.metric.allowed_range is None:
        return []
    lo, hi = c.metric.allowed_range
    if lo is not None and o.value < Decimal(str(lo)):
        return [f"값 {o.value} < 허용 최소 {lo}"]
    if hi is not None and o.value > Decimal(str(hi)):
        return [f"값 {o.value} > 허용 최대 {hi}"]
    return []


def v007_jump(o: ObservationInput, c: ValidationContext, p: ValidationParams) -> list[str]:
    thr = c.metric.change_threshold if c.metric else None
    if thr is None or o.value is None or c.previous_value is None:
        return []  # 임계치 미확정(null)이면 적용하지 않는다
    if c.previous_value == 0:
        return [] if o.value == 0 else ["직전 값이 0 이라 변화율을 정의할 수 없음"]
    change = abs((o.value - c.previous_value) / c.previous_value)
    if change > Decimal(str(thr)):
        return [f"직전 대비 변화율 {change:.2%} > 임계치 {thr}"]
    return []


def v008_arithmetic(o: ObservationInput, c: ValidationContext, p: ValidationParams) -> list[str]:
    out: list[str] = []
    if o.metric_id == "opm" and o.value is not None:
        oi, rev = c.related_values.get("operating_income"), c.related_values.get("revenue")
        if oi is not None and rev not in (None, Decimal(0)):
            assert rev is not None
            expected = oi / rev * 100
            if abs(o.value - expected) > Decimal(str(p.opm_tolerance_pp)):
                out.append(
                    f"영업이익률 {o.value}% vs 영업이익/매출 {expected:.2f}% (허용 ±{p.opm_tolerance_pp}pp)"
                )
    if o.period_type == "year" and o.value is not None and len(c.quarter_values) == 4:
        total = sum(c.quarter_values, Decimal(0))
        if o.value != 0:
            gap = abs(total - o.value) / abs(o.value)
            if gap > Decimal(str(p.quarter_sum_tolerance_ratio)):
                out.append(f"분기 합 {total} vs 연간 {o.value} (오차 {gap:.2%})")
        elif total != 0:
            out.append(f"분기 합 {total} vs 연간 0")
    return out


def _same(a: Decimal, b: Decimal, tol: float) -> bool:
    if a == b:
        return True
    return b != 0 and tol > 0 and abs(a - b) / abs(b) <= Decimal(str(tol))


def v009_conflict(o: ObservationInput, c: ValidationContext, p: ValidationParams) -> list[str]:
    if o.value is None:
        return []
    return [
        f"출처 {x.source_id} 의 값 {x.value} 과 다름 (입력 {o.value})"
        for x in c.other_source_values
        if not _same(o.value, x.value, p.conflict_tolerance_ratio)
    ]


def v011_estimated(o: ObservationInput, c: ValidationContext, p: ValidationParams) -> list[str]:
    if o.data_nature != "estimated":
        return []
    out: list[str] = []
    if _blank(o.estimation_method):
        out.append("estimated 인데 estimation_method 없음")
    if not o.estimation_inputs:
        out.append("estimated 인데 estimation_inputs 없음")
    return out


def v012_share(o: ObservationInput, c: ValidationContext, p: ValidationParams) -> list[str]:
    if c.metric is None:
        return []
    need = [f for f in c.metric.requires if f in ("numerator_def", "denominator_def")]
    return [f"{c.metric.metric_id} 에는 {f} 필수" for f in need if _blank(getattr(o, f))]


def v013_listing(o: ObservationInput, c: ValidationContext, p: ValidationParams) -> list[str]:
    if _blank(o.source_label) or o.metric_id is None:
        return []
    bad = p.forbidden_label_mappings.get(o.metric_id, [])
    if o.source_label in bad:
        return [f"원본 라벨 {o.source_label!r} 를 {o.metric_id} 로 매핑할 수 없음 (삭제≠판매)"]
    return []


def v015_freshness(o: ObservationInput, c: ValidationContext, p: ValidationParams) -> list[str]:
    if o.as_of_date is None or c.source_refresh_cycle is None:
        return []
    limit = p.freshness_max_age_days.get(c.source_refresh_cycle)
    if limit is None:
        return []
    age = (c.today - o.as_of_date).days
    return (
        [f"기준일이 {age}일 전 (갱신 주기 {c.source_refresh_cycle}, 허용 {limit}일)"]
        if age > limit
        else []
    )


# V-010(정의 일관성)은 레코드 단위가 아니라 비교 집합 단위 규칙이라 아래 함수로 제공한다.
# V-014(개인정보)는 텍스트 대상이라 processing/privacy 에 있다.
RECORD_RULES: dict[str, Check] = {
    "V-001": v001_metadata,
    "V-002": v002_source,
    "V-003": v003_unit,
    "V-004": v004_period,
    "V-005": v005_cumulative,
    "V-006": v006_range,
    "V-007": v007_jump,
    "V-008": v008_arithmetic,
    "V-009": v009_conflict,
    "V-011": v011_estimated,
    "V-012": v012_share,
    "V-013": v013_listing,
    "V-015": v015_freshness,
}


def split_by_definition(
    items: Sequence[ObservationInput],
) -> dict[tuple[str, str], list[ObservationInput]]:
    """V-010: 비교는 같은 (metric_id, definition_id) 안에서만 허용한다. 정의가 다르면 그룹을 분리한다.

    비교 차트는 반환된 그룹 하나 안의 값끼리만 그려야 한다. (정의가 다른 값을 합치지 않는다)
    """
    groups: dict[tuple[str, str], list[ObservationInput]] = {}
    for o in items:
        if o.metric_id is not None and o.definition_id is not None:
            groups.setdefault((o.metric_id, o.definition_id), []).append(o)
    return groups


def definitions_comparable(def_a: str, def_b: str) -> bool:
    """V-010: 두 definition_id 의 값을 같은 차트에 그려도 되는가 (같은 정의일 때만 True)."""
    return def_a == def_b
