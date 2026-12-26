#!/usr/bin/env python3
"""Audited Deterministic Engine for Taiwan Public-Works Statutory & Engineering Codes (12 Pillars).

Rates and limits for the tasks, compared with the official texts on 2026-12-25. Six things were wrong before that:
the class-1 limits of the air-pollution fee (replaced on 2022-11-01) and its missing class 3, full-time quality staff
from NT$20 million instead of 50, the management fee worked out on the price with tax, the 20% cap on delay damages
(the default is 10%), the load on public corridors and stairs (500, not 400), and staffing from 500 workers.

A right number is not yet a right answer. A rule holds only for the work and the dates it covers, and contract terms
(retention, delay damages, price index, concrete tests) hold only as the signed contract states them. The rule list in
packages/gym-gates (policy/tcb/rules.json) gives the source, the scope and the dates of each rule.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP
from typing import Any


def _round_twd(val: Decimal | float | int) -> int:
    d = val if isinstance(val, Decimal) else Decimal(str(val))
    return int(d.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def tax_exclusive_from_inclusive(tax_inclusive_twd: int | Decimal, vat_rate: Decimal = Decimal("0.05")) -> int:
    """Remove 5% Taiwan VAT (營業稅) to compute tax-exclusive construction base (未稅造價)."""
    d = tax_inclusive_twd if isinstance(tax_inclusive_twd, Decimal) else Decimal(str(tax_inclusive_twd))
    return _round_twd(d / (Decimal("1") + vat_rate))


# =============================================================================
# Pillar 1: MOENV Construction Air Pollution Control Fee Schedule
#   營建工程空氣污染防制費收費費率 & 營建工程空氣污染防制設施管理辦法
# =============================================================================
MOENV_AREA_MONTH_RATES: dict[str, dict[int, Decimal]] = {
    "rc_building": {1: Decimal("2.47"), 2: Decimal("2.65"), 3: Decimal("5.90")},
    "road": {1: Decimal("1.43"), 2: Decimal("1.59"), 3: Decimal("3.18")},
    "tunnel": {1: Decimal("2.08"), 2: Decimal("2.42"), 3: Decimal("4.24")},
    "pipeline": {1: Decimal("2.42"), 2: Decimal("2.99"), 3: Decimal("4.75")},
    "bridge": {1: Decimal("0.24"), 2: Decimal("0.28"), 3: Decimal("0.51")},
}

# 營建工程空氣污染防制設施管理辦法 §4 附表一 (環署空字第1101141194號令), in force since 2022-11-01
MOENV_CLASS1_SCALE_THRESHOLDS_M2_MO: dict[str, Decimal] = {
    "rc_building": Decimal("3500"),
    "road": Decimal("30000"),
    "tunnel": Decimal("227000"),
    "pipeline": Decimal("3000"),
    "bridge": Decimal("350000"),       # 橋面面積 × 工期: deck area, not the area of the site
}
MOENV_CLASS1_THRESHOLDS_SINCE = date(2022, 11, 1)
MOENV_CLASS1_SCALE_THRESHOLDS_M2_MO_UNTIL_2022_10_31: dict[str, Decimal] = {
    "rc_building": Decimal("4600"),
    "road": Decimal("227000"),
    "tunnel": Decimal("227000"),
    "pipeline": Decimal("8600"),
    "bridge": Decimal("618000"),
}
MOENV_FEE_RATES_SINCE = date(2014, 1, 1)  # 環署空字第1020057266號公告; earlier rates are not in this table


def moenv_class1_thresholds(filed_on: date | None = None) -> dict[str, Decimal]:
    """The class-1 limits in force on the day the fee is filed; without a day, the current ones."""
    if filed_on is not None and filed_on < MOENV_FEE_RATES_SINCE:
        raise ValueError(f"no checked air-pollution fee rates before {MOENV_FEE_RATES_SINCE}: {filed_on}")
    if filed_on is not None and filed_on < MOENV_CLASS1_THRESHOLDS_SINCE:
        return MOENV_CLASS1_SCALE_THRESHOLDS_M2_MO_UNTIL_2022_10_31
    return MOENV_CLASS1_SCALE_THRESHOLDS_M2_MO


def moenv_is_small_works(class3_fee_twd: Decimal | int, area_m2: Decimal | float, duration_days: int) -> bool:
    """Class 3 (管理辦法 §3): the fee at the class-3 rate is under NT$2,000, under 10,000 m² and under a year."""
    return class3_fee_twd < 2000 and Decimal(str(area_m2)) < 10_000 and duration_days < 365

MOENV_OTHER_CONSTRUCTION_RATES: dict[int, Decimal] = {
    1: Decimal("0.0028"),  # 2.8‰ (>= NT$1,800,000 untaxed contract cost)
    2: Decimal("0.0035"),  # 3.5‰
    3: Decimal("0.0054"),  # 5.4‰
}


def moenv_other_construction_fee(
    untaxed_contract_twd: int,
    *,
    force_class: int | None = None,
    area_m2: Decimal | float | None = None,
    duration_days: int | None = None,
) -> dict[str, Any]:
    """Compute MOENV '其他營建工程' air pollution tier and fee on tax-exclusive contract sum.

    A job so small that class 3 is possible also needs its area and its days."""
    cls = force_class if force_class is not None else (1 if untaxed_contract_twd >= 1_800_000 else 2)
    class3_fee = Decimal(untaxed_contract_twd) * MOENV_OTHER_CONSTRUCTION_RATES[3]
    if force_class is None and class3_fee < 2000:
        if area_m2 is None or duration_days is None:
            raise ValueError("class 2 or 3? Give area_m2 and duration_days for a fee under NT$2,000")
        cls = 3 if moenv_is_small_works(class3_fee, area_m2, duration_days) else cls
    rate = MOENV_OTHER_CONSTRUCTION_RATES[cls]
    fee = _round_twd(Decimal(untaxed_contract_twd) * rate)
    return {"class_level": cls, "rate": float(rate), "fee_twd": fee}


def moenv_area_duration_fee(
    project_type: str,
    area_m2: Decimal | float,
    duration_days: int,
    *,
    force_class: int | None = None,
    filed_on: date | None = None,
) -> dict[str, Any]:
    """Compute MOENV area × (duration_days / 30) air pollution tier and fee, with the limits of the filing date."""
    if project_type not in MOENV_AREA_MONTH_RATES:
        raise ValueError(f"Unsupported MOENV project_type: {project_type}")
    scale = Decimal(str(area_m2)) * Decimal(duration_days) / Decimal("30")  # divide last: a limit met exactly is met
    rates = MOENV_AREA_MONTH_RATES[project_type]
    limit = moenv_class1_thresholds(filed_on)[project_type]
    small = moenv_is_small_works(scale * rates[3], area_m2, duration_days)
    cls = force_class if force_class is not None else (3 if small else 1 if scale >= limit else 2)
    rate = rates[cls]
    fee = _round_twd(scale * rate)
    return {"class_level": cls, "scale_m2_mo": float(scale), "rate_twd_m2_mo": float(rate), "fee_twd": fee}


# =============================================================================
# Pillar 2: Taiwan Building Technical Rules (建築技術規則)
# =============================================================================
BUILDING_TECH_LIVE_LOADS_KGF_M2: dict[str, int] = {
    "assembly_fixed_seats": 300,       # 建築構造編 §17: 固定座位之集會堂
    "assembly_movable_seats": 400,     # 建築構造編 §17: 無固定座位之集會堂 / 活動中心
    "assembly_corridor_stairs": 500,   # 建築構造編 §17: 人群聚集之公共走廊、樓梯 (since 2024-01-01; 400 before)
    "residential": 200,                # 建築構造編 §17: 住宅
    "office": 300,                     # 建築構造編 §17: 辦公室
}

# Scope (§46): floors between dwellings, and under lift-machine or equipment rooms. Not the floor of a hall.
FLOOR_IMPACT_SOUND_ART46_6: dict[str, int] = {
    "min_rc_slab_cm": 15,
    "min_delta_lw_db": 17,             # 建築設計施工編 §46-6: 表面材衝擊音降低量 ΔLw >= 17 dB
    "max_lnw_db": 58,                  # 建築設計施工編 §46-6: 評定指標 Ln,w <= 58 dB
}


# =============================================================================
# Pillar 3: PCC Chapter 03310 / CNS 3090 Structural Concrete Acceptance
# =============================================================================
PCC_03310_CONCRETE: dict[str, int] = {
    "exempt_below_m3": 20,
    "lot_increment_m3": 100,           # 20-100 m3 -> 1 set; >100 m3 -> +1 set per 100 m3 or part (Taipei City's table;
                                       # other official texts treat the remainder differently: the contract decides)
    "cylinders_per_set_min": 3,        # >=1 @ 7d, >=2 @ 28d
    "consecutive_sets_avg_min_delta": 0,   # any 3 consecutive sets avg >= f'c
    "single_set_lower_bound_delta_kgf_cm2": 35,  # no single set avg < (f'c - 35) kgf/cm2
}


def pcc_03310_required_test_sets(pour_volume_m3: float) -> int:
    if pour_volume_m3 < 20:
        return 0
    if pour_volume_m3 <= 100:
        return 1
    import math
    return int(math.ceil(pour_volume_m3 / 100.0))


# =============================================================================
# Pillar 4: Taiwan OSHA Construction Staffing, WBGT Heat Stress & Crane Wind
# =============================================================================
# Scope (§2): the hot workplaces that standard lists, such as boiler rooms and foundries. Not outdoor construction work.
OSHA_WBGT_CONTINUOUS_LIMITS_C: dict[str, Decimal] = {
    "light": Decimal("30.6"),          # 高溫作業勞工作息時間標準 §5 輕工作
    "moderate": Decimal("28.0"),       # 中度工作
    "heavy": Decimal("25.9"),          # 重工作
}

# From a ministry letter (89台勞安二字第0042784號), for inspections after strong wind. The rules for cranes give no speed.
CRANE_STRONG_WIND_SHUTDOWN_MS: int = 10


def osha_construction_staffing(combined_site_workers: int) -> dict[str, Any]:
    """職業安全衛生管理辦法 §2-1, §3 & 附表二 (營造業 — 第一類事業)."""
    if combined_site_workers < 30:
        return {"supervisor_class": "CLASS_C", "specialists": 0, "engineers": 0, "fulltime_level1_unit": False}
    if combined_site_workers < 100:
        return {"supervisor_class": "CLASS_B", "specialists": 1, "engineers": 0, "fulltime_level1_unit": False}
    if combined_site_workers < 300:
        return {"supervisor_class": "CLASS_A", "specialists": 1, "engineers": 0, "fulltime_level1_unit": True}
    engineers = 1 if combined_site_workers < 500 else 2  # from 500 workers: at least two of each
    return {"supervisor_class": "CLASS_A", "specialists": 2, "engineers": engineers, "fulltime_level1_unit": True}


# =============================================================================
# Pillar 5: SWCB Soil & Water Conservation Bond (水土保持保證金繳納及保管運用辦法 §2)
# =============================================================================
SWCB_BOND_RATES_PCT: dict[str, int] = {
    "mining": 30,                      # §2(1) 探礦、採礦
    "quarrying": 30,                   # §2(2) 山坡地取土石
    "road_ditch": 20,                  # §2(3) 修建鐵路、公路、溝渠或農路以外道路
    "building_land": 30,               # §2(4) 開發建築用地
    "golf_spoil_waste": 40,            # §2(5) 高爾夫球場、堆積土石、廢棄物
    "park_sports_grading": 20,         # §2(6) 公園、墳墓、遊憩、運動場地或其他開挖整地
    "other_swc": 20,                   # §2(7) 其他
}


def swcb_bond_twd(approved_swc_cost_twd: int, category: str, *, public_developer: bool = False) -> int:
    """Compute statutory SWCB bond truncated down to whole NT$10,000 (§2(3): 未滿萬元部分不計).

    Government bodies, state enterprises and public schools that carry out the plan owe none (§5)."""
    pct = SWCB_BOND_RATES_PCT[category]
    if public_developer:
        return 0
    raw = (Decimal(approved_swc_cost_twd) * Decimal(pct)) / Decimal("100")
    return int(raw // Decimal("10000")) * 10_000


# =============================================================================
# Pillar 6: PCC Technical Service Fee (附表一 / 附表二 + §29 VAT Exclusion) & Agency Mgmt Fee
# =============================================================================
def _progressive_fee(base_twd: int | Decimal, brackets: list[tuple[Decimal | None, Decimal]]) -> int:
    rem = base_twd if isinstance(base_twd, Decimal) else Decimal(str(base_twd))
    prev = Decimal("0")
    total = Decimal("0")
    for upper, rate in brackets:
        if upper is None:
            chunk = max(Decimal("0"), rem - prev)
        else:
            chunk = max(Decimal("0"), min(rem, upper) - prev)
        total += chunk * rate
        if upper is not None:
            prev = upper
    return _round_twd(total)


# 中央政府各機關工程管理費支用要點 第四點: (in force since, last day, shares of the price up to 5, 25, 100, 500 million and above)
AGENCY_MGMT_FEE_VERSIONS: tuple[tuple[date, date | None, tuple[str, str, str, str, str]], ...] = (
    (date(2021, 11, 4), date(2026, 7, 14), ("0.030", "0.015", "0.010", "0.007", "0.005")),
    (date(2026, 7, 15), None, ("0.035", "0.030", "0.020", "0.010", "0.007")),
)


def agency_engineering_mgmt_fee_cap_twd(
    price_with_tax_twd: int | None = None,
    *,
    tax_exclusive_twd: int | None = None,
    other_excluded_twd: int = 0,
    entrusted_design_supervision: bool = True,
    as_of: date | None = None,
) -> int:
    """中央政府各機關工程管理費支用要點 (委託設計監造累退費率).

    The shares apply to the price WITHOUT tax (第五點). Give the price with tax, and the tax is taken out here, or give
    `tax_exclusive_twd`. `other_excluded_twd` is what else 第五點 leaves out: insurance, statutory fees, land, interest.
    Without `as_of` the shares of 2021-11-04 to 2026-07-14 apply. The rule is for central agencies, and for cities and
    counties that have none of their own."""
    if not entrusted_design_supervision:
        raise ValueError("Self-designed brackets not requested")
    if (price_with_tax_twd is None) == (tax_exclusive_twd is None):
        raise ValueError("Give the price with tax or tax_exclusive_twd, one of the two")
    net = tax_exclusive_twd if tax_exclusive_twd is not None else tax_exclusive_from_inclusive(price_with_tax_twd)
    day = as_of or AGENCY_MGMT_FEE_VERSIONS[0][0]
    shares = next((s for start, end, s in AGENCY_MGMT_FEE_VERSIONS if start <= day and (end is None or day <= end)), None)
    if shares is None:
        raise ValueError(f"no checked management-fee shares for {day}")
    limits = (Decimal("5000000"), Decimal("25000000"), Decimal("100000000"), Decimal("500000000"), None)
    return _progressive_fee(net - other_excluded_twd, [(u, Decimal(s)) for u, s in zip(limits, shares)])


def pcc_table2_non_building_tech_fee(tax_exclusive_cost_twd: int) -> dict[str, int]:
    """機關委託技術服務廠商評選及計費辦法 附表二 (非建築物工程, 依§29(2)不含營業稅).

    Since 2020-09-09 these are reference shares, not caps; the keys keep their old names. The base also leaves out
    insurance, statutory fees and interest, and the table does not cover works in national parks or remote areas, very
    small works, or strengthening an existing structure (附註三, 五)."""
    design_brackets = [
        (Decimal("5000000"), Decimal("0.059")),
        (Decimal("10000000"), Decimal("0.056")),
        (Decimal("50000000"), Decimal("0.050")),
        (Decimal("100000000"), Decimal("0.043")),
        (Decimal("500000000"), Decimal("0.036")),
        (None, Decimal("0.032")),
    ]
    supervision_brackets = [
        (Decimal("5000000"), Decimal("0.046")),
        (Decimal("10000000"), Decimal("0.044")),
        (Decimal("50000000"), Decimal("0.039")),
        (Decimal("100000000"), Decimal("0.033")),
        (Decimal("500000000"), Decimal("0.028")),
        (None, Decimal("0.024")),
    ]
    return {
        "design_and_tender_cap_twd": _progressive_fee(tax_exclusive_cost_twd, design_brackets),
        "supervision_cap_twd": _progressive_fee(tax_exclusive_cost_twd, supervision_brackets),
    }


def pcc_table1_building_tech_fee(tax_exclusive_cost_twd: int, building_class: int) -> int:
    """機關委託技術服務廠商評選及計費辦法 附表一 (建築物工程 第一至四類, 不含營業稅)."""
    rates_by_class: dict[int, tuple[str, str, str]] = {
        1: ("0.086", "0.080", "0.069"),
        2: ("0.093", "0.087", "0.076"),
        3: ("0.098", "0.093", "0.082"),
        4: ("0.105", "0.100", "0.089"),
    }
    r1, r2, r3 = rates_by_class[building_class]
    if tax_exclusive_cost_twd > 50_000_000:
        raise ValueError("Extend Table 1 upper brackets for >50M projects")
    return _progressive_fee(
        tax_exclusive_cost_twd,
        [
            (Decimal("5000000"), Decimal(r1)),
            (Decimal("10000000"), Decimal(r2)),
            (Decimal("50000000"), Decimal(r3)),
        ],
    )


# =============================================================================
# Pillar 7: Construction Industry Act (營造業法 §§7, 23, 30 & 施行細則 §§4, 18)
# =============================================================================
CONSTRUCTION_ACT_GRADES: dict[str, dict[str, int | None]] = {
    "CLASS_C": {"min_capital_twd": 3_600_000, "single_contract_cap_twd": 27_000_000},
    "CLASS_B": {"min_capital_twd": 12_000_000, "single_contract_cap_twd": 90_000_000, "upgrade_5yr_cumulative_twd": 200_000_000},
    "CLASS_A": {"min_capital_twd": 22_500_000, "single_contract_cap_twd": None, "upgrade_5yr_cumulative_twd": 300_000_000},
}

SITE_SUPERINTENDENT_TRIGGERS_ART18: dict[str, int] = {
    "contract_value_twd": 50_000_000,
    "building_height_m": 36,
    "basement_excavation_m": 10,
    "bridge_pier_span_m": 25,
}


# =============================================================================
# Pillar 8: Taiwan Public-Works Stamp Tax (印花稅法 §7 & 台財稅第851915494號)
# =============================================================================
def contractor_stamp_tax_twd(*, tax_inclusive_twd: int | None = None, tax_exclusive_twd: int | None = None) -> int:
    """Compute exact 1‰ contractor stamp tax strictly on tax-exclusive contract sum.

    Per Taiwan Stamp Tax Act practice (每件按1‰計算，不足新台幣1元之部分免貼/無條件捨去),
    fractional NT$1 is truncated downward (ROUND_DOWN), never rounded half-up.
    """
    if tax_exclusive_twd is None:
        if tax_inclusive_twd is None:
            raise ValueError("Provide tax_inclusive_twd or tax_exclusive_twd")
        tax_exclusive_twd = tax_exclusive_from_inclusive(tax_inclusive_twd)
    return int((Decimal(tax_exclusive_twd) * Decimal("0.001")).to_integral_value(rounding=ROUND_DOWN))


# =============================================================================
# Pillar 9: GPA Art. 58 Low-Bid Guarantee, Tiers & Bond Validity
# =============================================================================
GPA_THRESHOLDS_TWD: dict[str, int] = {
    "central_small_procurement": 150_000,
    "public_announcement": 1_500_000,
    "supervision_threshold": 50_000_000,
    "large_procurement": 200_000_000,
}

GPA_BOND_VALIDITY_EXTRA_DAYS: dict[str, int] = {
    "bid_bond_bank_guarantee_extra_days": 30,
    "warranty_bond_bank_guarantee_extra_days": 90,
}


def gpa_art58_differential_bond_twd(approved_base_price_twd: int, bid_price_twd: int) -> dict[str, Any]:
    """押標金保證金辦法 §30 & 採購法 §58執行程序."""
    if approved_base_price_twd <= 0:
        raise ValueError(f"approved_base_price_twd must be > 0, got {approved_base_price_twd}")
    ratio = Decimal(bid_price_twd) / Decimal(approved_base_price_twd)
    below_70 = ratio < Decimal("0.70")
    threshold_80 = _round_twd(Decimal(approved_base_price_twd) * Decimal("0.80"))
    # Under GPA Art. 58 execution procedure, <70% is the no-cure band (cannot cure by differential bond).
    diff_bond = 0 if below_70 else max(0, threshold_80 - bid_price_twd)
    return {
        "ratio_pct": float((ratio * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
        "triggers_art58_explanation": ratio < Decimal("0.80"),
        "below_70pct_no_cure_band": below_70,
        "differential_bond_twd": diff_bond,
    }


# =============================================================================
# Pillar 10: Roadway Traffic Control Standards (道路交通標誌標線號誌設置規則 §§142, 144)
# =============================================================================
# §13 asks for the enlarged sign on faster or wide roads and gives no speed: the traffic plan or the city's rules decide.
TRAFFIC_WORKZONE_STANDARDS: dict[str, int] = {
    "diamond_sign_standard_side_cm": 70,
    "diamond_sign_enlarged_side_cm": 90,
    "rect_sign_length_cm": 100,
    "rect_sign_width_cm": 60,
    "warning_lamp_mount_height_cm": 120,
    "flashing_lamp_min_cd": 20,
    "flashing_lamp_max_cd": 40,
    "steady_lamp_min_cd": 5,
    "steady_lamp_max_cd": 10,
}


# =============================================================================
# Pillar 11: Construction Noise Control Standards (噪音管制標準 §6)
# =============================================================================
NOISE_CONSTRUCTION_LIMITS_DB: dict[int, dict[str, int]] = {
    1: {"day_leq": 67, "evening_leq": 47, "night_leq": 47, "day_lmax": 100, "evening_lmax": 80, "night_lmax": 70, "day_lf": 44, "night_lf": 39},
    2: {"day_leq": 67, "evening_leq": 57, "night_leq": 47, "day_lmax": 100, "evening_lmax": 80, "night_lmax": 70, "day_lf": 44, "night_lf": 39},
    3: {"day_leq": 72, "evening_leq": 67, "night_leq": 62, "day_lmax": 100, "evening_lmax": 85, "night_lmax": 75, "day_lf": 46, "night_lf": 41},
    4: {"day_leq": 80, "evening_leq": 70, "night_leq": 65, "day_lmax": 100, "evening_lmax": 85, "night_lmax": 75, "day_lf": 49, "night_lf": 44},
}


# =============================================================================
# Pillar 12: PCC Model Contract Defaults (Art. 5, 16, 17 & Enforcement Rules §§92-101)
# =============================================================================
PCC_MODEL_CONTRACT_DEFAULTS: dict[str, Any] = {
    "retention_pct": 5,
    "ld_daily_permille": 1,
    "ld_cap_pct": 10,                  # the default since 2022-12-22; it was 20 before
    "ld_cap_max_pct": 20,              # the most an agency may state in its tender
    "cpi_individual_threshold_pct": Decimal("10.0"),
    "cpi_mid_category_threshold_pct": Decimal("5.0"),
    "cpi_general_index_threshold_pct": Decimal("2.5"),
    "warranty_non_structural_years": 1,
    "warranty_structural_years": 5,
    "gpa_rule92_site_verify_days": 7,
    "gpa_rule92_prelim_inspection_days": 30,
    "gpa_rule93_formal_acceptance_days": 20,
    "gpa_rule101_settlement_cert_days": 15,
}


# =============================================================================
# 10-Stage / 118-Node Public-Works SOP Coverage (`營造廠政府工程流程.docx`, S01..S10)
# =============================================================================
SOP_STAGES_10: dict[str, dict[str, Any]] = {
    "S01": {
        "doc_stage": 0,
        "name": "Qualification & Pre-Bid Tender Notice / Waiting Period",
        "zh_name": "資格準備與找標等標期",
        "node_start": 1,
        "node_end": 22,
        "node_count": 22,
        "statutes": ["營造業法 §§7, 23, 30", "政府採購法 §28", "招標期限標準 §§2, 9"],
    },
    "S02": {
        "doc_stage": 1,
        "name": "Bid Opening, Price Reduction & Over-Base Award",
        "zh_name": "開標、減價比減與超底價決標",
        "node_start": 23,
        "node_end": 31,
        "node_count": 9,
        "statutes": ["政府採購法 §§53, 58", "政府採購法施行細則 §§70, 73"],
    },
    "S03": {
        "doc_stage": 2,
        "name": "Bid Bond, Performance Bond & Contract Execution",
        "zh_name": "估價備標、押標金與履約保證金",
        "node_start": 32,
        "node_end": 46,
        "node_count": 15,
        "statutes": ["押標金保證金暨其他擔保作業辦法 §§9, 15, 16", "印花稅法 §7"],
    },
    "S04": {
        "doc_stage": 3,
        "name": "Pre-Commencement Mobilization, Staffing & Permits",
        "zh_name": "開工前人員報備、保險與環保水保許可",
        "node_start": 47,
        "node_end": 60,
        "node_count": 14,
        "statutes": ["營造業法施行細則 §18", "職業安全衛生管理辦法 §2-1", "空氣污染防制費收費辦法", "水土保持保證金辦法 §2"],
    },
    "S05": {
        "doc_stage": 4,
        "name": "Construction Execution & 3-Tier Quality Control",
        "zh_name": "施工執行與三級品管人員配置",
        "node_start": 61,
        "node_end": 74,
        "node_count": 14,
        "statutes": ["公共工程施工品質管理作業要點 §4", "施工綱要規範第03310章", "建築技術規則 §§17, 46-6"],
    },
    "S06": {
        "doc_stage": 5,
        "name": "Site Safety, Noise, Traffic, Weather & Change Orders",
        "zh_name": "工地職安、噪音、交維、天候與契約變更",
        "node_start": 75,
        "node_end": 82,
        "node_count": 8,
        "statutes": ["噪音管制標準 §6", "高溫作業勞工作息時間標準 §5", "道路交通標誌標線號誌設置規則 §§142, 144"],
    },
    "S07": {
        "doc_stage": 6,
        "name": "Progress Billing, Retention, Payment SLA & CPI Escalation",
        "zh_name": "估驗計價、保留款、付款期限與物價調整",
        "node_start": 83,
        "node_end": 91,
        "node_count": 9,
        "statutes": ["政府採購法 §73-1", "工程採購契約範本 §5", "行政院預付款及保留款函示"],
    },
    "S08": {
        "doc_stage": 7,
        "name": "Procurement Objections, Appeals & Contract Disputes",
        "zh_name": "異議、申訴與履約爭議處理時效",
        "node_start": 92,
        "node_end": 99,
        "node_count": 8,
        "statutes": ["政府採購法 §§75, 76, 85-1", "工程採購契約範本(履約期限及監造異議條款)"],
    },
    "S09": {
        "doc_stage": 8,
        "name": "Completion Verification, Preliminary/Formal Acceptance & LD",
        "zh_name": "竣工確認、初驗、正式驗收與逾期違約金",
        "node_start": 100,
        "node_end": 112,
        "node_count": 13,
        "statutes": ["政府採購法 §72", "政府採購法施行細則 §§92-95, 101", "工程採購契約範本 §17"],
    },
    "S10": {
        "doc_stage": 9,
        "name": "Final Settlement, Warranty Bond & Project Closeout",
        "zh_name": "結算尾款、保固保證金與保固期滿結案",
        "node_start": 113,
        "node_end": 118,
        "node_count": 6,
        "statutes": ["工程採購契約範本 §16", "押標金保證金暨其他擔保作業辦法 §§25, 26", "政府採購法 §101"],
    },
}


# S01: GPA Open-Tender Waiting Periods (招標期限標準 §§2, 9)
def gpa_waiting_period_days(
    procurement_budget_twd: int,
    *,
    had_public_review: bool = False,
    electronic_retrieval: bool = False,
    electronic_bidding: bool = False,
    covered_by_trade_agreement: bool = False,
) -> int:
    """Compute statutory minimum open-tender waiting period in calendar days (招標期限標準 §§2, 9).

    Base brackets:
      - < NT$1.5M (未達公告金額): 7 days
      - NT$1.5M to < NT$50M (公告金額以上未達查核金額): 14 days
      - NT$50M to < NT$200M (查核金額以上未達巨額): 21 days
      - >= NT$200M (巨額): 28 days
    Reductions:
      - Public review (公開閱覽, §9(1)): -5 days, floor 10 days (floor 5 for a tender under NT$1.5M)
      - Electronic retrieval (電子領標, §9(2)): -3 days; electronic bidding (電子投標): -2 days, floor 5 days
    A tender that a trade agreement covers (in 2025-2026 works from NT$209,740,000, if the buyer is on the list) needs
    35 days, 30 with one electronic step and 25 with both, whatever its public review (工程會 各種採購方式等標期下限表).
    """
    if procurement_budget_twd < 0:
        raise ValueError(f"procurement_budget_twd must be >= 0, got {procurement_budget_twd}")
    if covered_by_trade_agreement:
        return 35 - (5 if electronic_retrieval else 0) - (5 if electronic_bidding else 0)
    if procurement_budget_twd < GPA_THRESHOLDS_TWD["public_announcement"]:
        days = 7
    elif procurement_budget_twd < GPA_THRESHOLDS_TWD["supervision_threshold"]:
        days = 14
    elif procurement_budget_twd < GPA_THRESHOLDS_TWD["large_procurement"]:
        days = 21
    else:
        days = 28

    if had_public_review:
        days = max(10 if days >= 10 else 5, days - 5)

    e_reduction = (3 if electronic_retrieval else 0) + (2 if electronic_bidding else 0)
    if e_reduction > 0:
        days = max(5, days - e_reduction)
    return days


# S02: GPA Art. 53 Bid Reduction & Over-Base Award Rules (採購法 §53; 施行細則 §§70, 73)
GPA_BID_REDUCTION_RULES: dict[str, Any] = {
    "initial_lowest_bidder_reductions": 1,               # 先洽最低標減價 1 次
    "max_competitive_reductions": 3,                     # 合格廠商比減價格不得逾 3 次 (§53(1))
    "max_over_base_award_pct": Decimal("8.0"),           # 超底價決標不得超過底價 8% (§53(2))
    "supervision_tier_superior_approval_pct": Decimal("4.0"),  # 查核金額以上逾 4% 應先報上級機關核准
    "cannot_exceed_budget": True,                        # 不得逾預算數額 (§53(2))
}


def gpa_art53_over_base_award_check(
    approved_base_twd: int,
    budget_twd: int,
    final_bid_twd: int,
    *,
    emergency_approved: bool = False,
) -> dict[str, Any]:
    """Evaluate GPA §53(2) super-budget/over-base award eligibility and superior-agency approval."""
    if approved_base_twd <= 0 or budget_twd <= 0:
        raise ValueError("approved_base_twd and budget_twd must be > 0")
    over_pct = ((Decimal(final_bid_twd) - Decimal(approved_base_twd)) / Decimal(approved_base_twd)) * Decimal("100")
    within_budget = final_bid_twd <= budget_twd
    within_8pct = over_pct <= GPA_BID_REDUCTION_RULES["max_over_base_award_pct"]
    needs_superior = (
        budget_twd >= GPA_THRESHOLDS_TWD["supervision_threshold"]
        and over_pct > GPA_BID_REDUCTION_RULES["supervision_tier_superior_approval_pct"]
    )
    can_award = (final_bid_twd <= approved_base_twd) or (
        within_budget and within_8pct and emergency_approved
    )
    return {
        "over_base_pct": float(over_pct.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
        "within_budget": within_budget,
        "within_8pct_cap": within_8pct,
        "requires_superior_agency_approval": needs_superior,
        "can_award": can_award,
    }


# S03: Bid Bond, Performance Bond & Warranty Bond Caps (押標金保證金暨其他擔保作業辦法 §§9, 15, 25)
def gpa_bid_bond_cap_twd(budget_twd: int) -> int:
    """Maximum statutory bid bond: <= 5% of procurement budget, capped at NT$50,000,000 (辦法 §9)."""
    if budget_twd < 0:
        raise ValueError(f"budget_twd must be >= 0, got {budget_twd}")
    return min(50_000_000, _round_twd(Decimal(budget_twd) * Decimal("0.05")))


def gpa_performance_bond_cap_twd(contract_twd: int) -> int:
    """Maximum statutory performance bond: <= 10% of contract amount (辦法 §15)."""
    if contract_twd < 0:
        raise ValueError(f"contract_twd must be >= 0, got {contract_twd}")
    return _round_twd(Decimal(contract_twd) * Decimal("0.10"))


def gpa_warranty_bond_cap_twd(contract_twd: int) -> int:
    """Maximum statutory warranty bond: <= 3% of contract amount (辦法 §25)."""
    if contract_twd < 0:
        raise ValueError(f"contract_twd must be >= 0, got {contract_twd}")
    return _round_twd(Decimal(contract_twd) * Decimal("0.03"))


# S04: Pre-Commencement Mobilization & Statutory Trigger Evaluation (營造業法 §§18, 30; OSHA)
def site_mobilization_triggers(
    contract_twd: int,
    *,
    building_height_m: float = 0.0,
    basement_excavation_m: float = 0.0,
    bridge_pier_span_m: float = 0.0,
    combined_site_workers: int = 0,
) -> dict[str, Any]:
    """Check statutory Site Superintendent (工地主任) and OSHA mobilization triggers."""
    superintendent_required = (
        contract_twd >= SITE_SUPERINTENDENT_TRIGGERS_ART18["contract_value_twd"]
        or building_height_m >= SITE_SUPERINTENDENT_TRIGGERS_ART18["building_height_m"]
        or basement_excavation_m >= SITE_SUPERINTENDENT_TRIGGERS_ART18["basement_excavation_m"]
        or bridge_pier_span_m >= SITE_SUPERINTENDENT_TRIGGERS_ART18["bridge_pier_span_m"]
    )
    return {
        "site_superintendent_required": superintendent_required,
        "osha_staffing": osha_construction_staffing(combined_site_workers),
    }


# S05: PCC 3-Tier Quality Control Staffing (公共工程施工品質管理作業要點 §4)
def pcc_3tier_qc_staffing(procurement_amount_twd: int) -> dict[str, Any]:
    """Compute statutory contractor QC engineer staffing under 公共工程施工品質管理作業要點 §4.

    - < NT$20M: no number set; the agency may apply the rule (得比照)
    - NT$20M to < NT$50M: >= 1 QC engineer, who may hold other permitted duties on the same site
    - NT$50M to < NT$200M (查核/未達巨額): >= 1 full-time dedicated QC engineer
    - >= NT$200M (巨額): >= 2 full-time dedicated QC engineers
    """
    if procurement_amount_twd < 0:
        raise ValueError(f"procurement_amount_twd must be >= 0, got {procurement_amount_twd}")
    if procurement_amount_twd < 20_000_000:
        return {
            "tier": "UNDER_20M_AGENCY_DECIDES",
            "fulltime_required": False,
            "min_fulltime_qc_engineers": 0,
            "min_qc_personnel": 0,
            "part_time_allowed": True,
        }
    if procurement_amount_twd < GPA_THRESHOLDS_TWD["supervision_threshold"]:
        return {
            "tier": "20M_TO_50M_ONE_OTHER_DUTIES_ALLOWED",
            "fulltime_required": False,
            "min_fulltime_qc_engineers": 0,
            "min_qc_personnel": 1,
            "part_time_allowed": True,
        }
    if procurement_amount_twd < GPA_THRESHOLDS_TWD["large_procurement"]:
        return {
            "tier": "50M_TO_200M_ONE_FULLTIME",
            "fulltime_required": True,
            "min_fulltime_qc_engineers": 1,
            "min_qc_personnel": 1,
            "part_time_allowed": False,
        }
    return {
        "tier": "OVER_200M_TWO_FULLTIME",
        "fulltime_required": True,
        "min_fulltime_qc_engineers": 2,
        "min_qc_personnel": 2,
        "part_time_allowed": False,
    }


# S06: PCC Art. 5(1)(6) CPI Escalation Trigger Evaluation
def pcc_cpi_adjustment_triggered(
    *,
    general_index_change_pct: Decimal | float = Decimal("0"),
    mid_category_change_pct: Decimal | float = Decimal("0"),
    individual_item_change_pct: Decimal | float = Decimal("0"),
) -> dict[str, bool]:
    """Check whether PCC Model Contract Art. 5(1)(6) CPI thresholds (2.5% / 5.0% / 10.0%) are exceeded."""
    g = abs(Decimal(str(general_index_change_pct)))
    m = abs(Decimal(str(mid_category_change_pct)))
    i = abs(Decimal(str(individual_item_change_pct)))
    return {
        "general_index_triggered": g > PCC_MODEL_CONTRACT_DEFAULTS["cpi_general_index_threshold_pct"],
        "mid_category_triggered": m > PCC_MODEL_CONTRACT_DEFAULTS["cpi_mid_category_threshold_pct"],
        "individual_item_triggered": i > PCC_MODEL_CONTRACT_DEFAULTS["cpi_individual_threshold_pct"],
    }


# S07: Progress Retention & Payment SLA (採購法 §73-1 & 工程採購契約範本 §5)
def pcc_retention_and_payment_sla(
    progress_billing_twd: int | None = None,
    *,
    involves_subsidy: bool = False,
    retention_pct: Decimal | int = 5,
) -> dict[str, Any]:
    """Compute PCC Model Contract §5 progress retention (default 5%) and 15+15 workday payment SLA."""
    ret_pct = Decimal(str(retention_pct))
    review_workdays = 15
    payment_workdays = 30 if involves_subsidy else 15
    out: dict[str, Any] = {
        "retention_pct": float(ret_pct),
        "review_sla_workdays": review_workdays,
        "payment_sla_workdays": payment_workdays,
        "total_sla_workdays": review_workdays + payment_workdays,
        "final_payment_sla_workdays": 15,
    }
    if progress_billing_twd is not None:
        retention_twd = _round_twd(Decimal(progress_billing_twd) * ret_pct / Decimal("100"))
        out["retention_twd"] = retention_twd
        out["net_payable_twd"] = progress_billing_twd - retention_twd
    return out


# S08: GPA Objection, Appeal & Contract Dispute Clocks (政府採購法 §§75, 76 & 契約範本)
GPA_DISPUTE_CLOCKS_DAYS: dict[str, Any] = {
    "tender_doc_objection_fraction": Decimal("0.25"),          # §75(1)(1): 等標期 1/4
    "tender_doc_objection_min_days": 10,                       # §75(1)(1): 不得少於 10 日
    "objection_days": 10,                                      # §75(1)(2)-(3): 接獲通知或公告次日起 10 日內異議
    "unnotified_award_objection_max_days": 15,                 # §75(1)(3): 未經通知最遲決標次日起 15 日
    "agency_objection_response_days": 15,                      # §75(2): 機關收受異議次日起 15 日內處理
    "appeal_days": 15,                                         # §76(1): 不服異議結果或逾期 15 日內向申訴會申訴
    "supervisor_decision_objection_days": 10,                  # 契約範本: 對監造單位決定 10 日內書面異議
    "extension_notice_days": 2,                                # 契約範本: 事故發生/消滅後 2 日內通知
    "extension_written_application_days": 5,                   # 契約範本: 5 日內書面申請展延
}


# S09: Acceptance Deadlines & Liquidated Damages (採購法施行細則 §§92-95, 101 & 契約範本 §17)
def pcc_acceptance_and_ld_schedule(
    contract_twd: int,
    *,
    overdue_calendar_days: int = 0,
    has_prelim_inspection: bool = True,
    ld_cap_pct: int | Decimal | None = None,
) -> dict[str, Any]:
    """Compute statutory completion/acceptance SLA clocks and holiday-inclusive 1‰/day LD.

    `ld_cap_pct` is the cap the signed contract states. Without one the model contract's default applies (10%)."""
    cap_pct = Decimal(str(PCC_MODEL_CONTRACT_DEFAULTS["ld_cap_pct"] if ld_cap_pct is None else ld_cap_pct))
    if not 0 < cap_pct <= PCC_MODEL_CONTRACT_DEFAULTS["ld_cap_max_pct"]:
        raise ValueError(f"a cap on delay damages is above 0% and at most 20%, got {cap_pct}")
    eff_overdue = max(0, int(overdue_calendar_days))
    raw_ld = _round_twd(Decimal(contract_twd) * Decimal("0.001") * Decimal(eff_overdue))
    ld_cap = _round_twd(Decimal(contract_twd) * cap_pct / Decimal("100"))
    return {
        "site_verify_days": PCC_MODEL_CONTRACT_DEFAULTS["gpa_rule92_site_verify_days"],
        "prelim_inspection_days": PCC_MODEL_CONTRACT_DEFAULTS["gpa_rule92_prelim_inspection_days"] if has_prelim_inspection else 0,
        "formal_acceptance_days": PCC_MODEL_CONTRACT_DEFAULTS["gpa_rule93_formal_acceptance_days"] if has_prelim_inspection else 30,
        "settlement_cert_days": PCC_MODEL_CONTRACT_DEFAULTS["gpa_rule101_settlement_cert_days"],
        "ld_daily_permille": PCC_MODEL_CONTRACT_DEFAULTS["ld_daily_permille"],
        "ld_cap_twd": ld_cap,
        "liquidated_damages_twd": min(raw_ld, ld_cap),
    }


# S10: Warranty Period, Warranty Bond & Bank Guarantee Validity (契約範本 §16 & 押標金辦法 §§25, 26)
def pcc_warranty_and_closeout_terms(contract_twd: int, *, is_structural: bool = True) -> dict[str, Any]:
    """Compute default warranty duration, <=3% warranty bond cap, and +90d bank guarantee validity."""
    return {
        "warranty_years": (
            PCC_MODEL_CONTRACT_DEFAULTS["warranty_structural_years"]
            if is_structural
            else PCC_MODEL_CONTRACT_DEFAULTS["warranty_non_structural_years"]
        ),
        "warranty_bond_cap_twd": gpa_warranty_bond_cap_twd(contract_twd),
        "bank_guarantee_extra_days": GPA_BOND_VALIDITY_EXTRA_DAYS["warranty_bond_bank_guarantee_extra_days"],
    }
