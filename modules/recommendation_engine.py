"""
Recommendation engine for YogAlign.
Loads the researched 27-condition adult (18+) clinical exercise database from JSON/CSV:
  - data/exercise_recommendations.json (primary structured source)
  - data/exercise_recommendations.csv  (flat tabular source for Pandas operations)
  - data/conditions.json               (master directory of 27 conditions)
  - data/sources.json                  (30 verified clinical/guideline references)
  - data/multi_condition_conflict_rules.json (cross-condition safety matrix)

DISCLAIMER: This database is for educational support for adults (18+) only.
It does not diagnose, treat, cure, or prevent any medical condition, and does not
replace individualised medical advice, prescribed medication, or supervised rehabilitation.
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

NOTICE = (
    "**Educational & Medical Disclaimer:** This database provides educational physical-activity "
    "guidance intended for **adults (18+)**. It does not diagnose, treat, cure, or prevent any "
    "medical condition, and does not replace personalised medical advice, prescribed medication, "
    "or supervised rehabilitation. Always consult a qualified healthcare professional before "
    "starting or changing an exercise routine—especially if you have symptoms, complications, "
    "or multiple health conditions."
)

UNDER_18_NOTICE = (
    "**Adult (18+) Research Dataset Notice:** The YogAlign exercise database is researched strictly "
    "for **adult populations (18+)** and cannot be used to generate condition-specific exercise "
    "prescriptions for children or teenagers under 18. Youth exercise needs differ by growth, "
    "development, and clinical status. Please consult a **parent or guardian** together with a "
    "**paediatrician or qualified healthcare professional** for safe, age-appropriate guidance."
)

CATEGORY_EMOJIS = {
    "Walking": "🚶",
    "Low-Impact Aerobic": "🚴",
    "Strength Training": "💪",
    "Yoga": "🧘",
    "Mobility": "🤸",
    "Stretching": "🙆",
    "Balance": "⚖️",
    "Breathing & Relaxation": "🌬️",
    "Rehabilitation": "🏥",
    "Aquatic Exercise": "🏊",
}

DOMAIN_EMOJIS = {
    "Diabetes & Metabolic Health": "🩸",
    "Cardiovascular Health": "❤️",
    "Musculoskeletal Health": "🦴",
    "Respiratory Health": "🫁",
    "Mental Well-Being": "🧠",
    "Women's Health": "🌸",
    "Digestive & Neurological": "🌿",
    "Other Physical Concerns": "⚖️",
}

EVIDENCE_BADGE_MAP = {
    "Condition-Specific Clinical Guideline": ("Clinical Guideline", "badge-guideline"),
    "Condition-Specific Clinical Research": ("Clinical Research", "badge-research"),
    "General Physical Activity Guideline": ("General Activity Guideline", "badge-general"),
    "Emerging / Limited Yoga Evidence": ("Emerging / Limited Evidence", "badge-emerging"),
}


def _is_missing(value: Any) -> bool:
    """Return True if value is None, NaN, empty string, or empty collection."""
    if value is None:
        return True
    if isinstance(value, float) and pd.isna(value):
        return True
    if isinstance(value, str) and not value.strip():
        return True
    if isinstance(value, (list, dict, tuple, set)) and len(value) == 0:
        return True
    return False


def format_optional(value: Any, fallback: str = "Not specified in cited guideline") -> str:
    """Gracefully format nullable fields without fabricating missing prescriptions."""
    if _is_missing(value):
        return fallback
    return str(value).strip()


def _parse_pipe_list(value: Any) -> list[str]:
    """Normalise list or pipe-delimited string into a clean list of strings."""
    if _is_missing(value):
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if not _is_missing(v)]
    return [part.strip() for part in str(value).split(" | ") if part.strip()]


def _parse_semicolon_tags(value: Any) -> list[str]:
    """Normalise list or semicolon-delimited safety tags into a clean list."""
    if _is_missing(value):
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if not _is_missing(v)]
    return [part.strip() for part in str(value).split(";") if part.strip()]


def _clean_record(raw: dict[str, Any], valid_condition_ids: set[str], valid_source_ids: set[str]) -> dict[str, Any] | None:
    """Validate and normalise a single exercise record without inventing missing values."""
    ex_id = raw.get("exercise_id")
    cond_id = raw.get("condition_id")
    ex_name = raw.get("exercise_name")

    if _is_missing(ex_id) or _is_missing(cond_id) or _is_missing(ex_name):
        return None
    if valid_condition_ids and str(cond_id).strip() not in valid_condition_ids:
        return None

    source_id = str(raw.get("source_id")).strip() if not _is_missing(raw.get("source_id")) else ""
    if valid_source_ids and source_id not in valid_source_ids:
        source_id = ""

    def _opt_str(key: str) -> str | None:
        val = raw.get(key)
        return None if _is_missing(val) else str(val).strip()

    return {
        "exercise_id": str(ex_id).strip(),
        "condition_id": str(cond_id).strip(),
        "condition": _opt_str("condition") or "",
        "exercise_name": str(ex_name).strip(),
        "category": _opt_str("category") or "General Activity",
        "description": _opt_str("description") or "",
        "potential_benefits": _opt_str("potential_benefits") or "",
        "instructions": _parse_pipe_list(raw.get("instructions")),
        "suggested_duration": _opt_str("suggested_duration"),
        "suggested_frequency": _opt_str("suggested_frequency"),
        "intensity": _opt_str("intensity"),
        "equipment": _opt_str("equipment") or "None",
        "modifications": _opt_str("modifications"),
        "precautions": _opt_str("precautions") or "",
        "contraindications": _opt_str("contraindications"),
        "professional_guidance": _opt_str("professional_guidance") or "",
        "evidence_type": _opt_str("evidence_type") or "General Physical Activity Guideline",
        "population": _opt_str("population") or "Adults (18+)",
        "source_id": source_id,
        "difficulty_level": _opt_str("difficulty_level") or "Beginner",
        "pose_category": _opt_str("pose_category"),
        "mediapipe_posture_eligible": bool(raw.get("mediapipe_posture_eligible", False)),
        "mediapipe_pose_key": _opt_str("mediapipe_pose_key"),
        "exercise_image_url": _opt_str("exercise_image_url"),
        "pose_reference_image_url": _opt_str("pose_reference_image_url"),
        "video_demo_url": _opt_str("video_demo_url"),
        "safety_tags": _parse_semicolon_tags(raw.get("safety_tags")),
    }


@lru_cache(maxsize=4)
def load_database(data_dir: str | Path = DATA_DIR) -> dict[str, Any]:
    """
    Load the YogAlign exercise database from JSON (primary) with CSV fallback.
    Deduplicates records by exercise_id and validates relational links.
    """
    base = Path(data_dir)

    conditions_path = base / "conditions.json"
    sources_path = base / "sources.json"
    exercises_json_path = base / "exercise_recommendations.json"
    exercises_csv_path = base / "exercise_recommendations.csv"
    conflicts_path = base / "multi_condition_conflict_rules.json"

    if not conditions_path.exists():
        raise FileNotFoundError(f"Missing conditions file: {conditions_path}")

    with conditions_path.open("r", encoding="utf-8") as f:
        conditions_raw = json.load(f)

    # Deduplicate conditions by condition_id preserving order
    conditions_list: list[dict[str, Any]] = []
    conditions_by_id: dict[str, dict[str, Any]] = {}
    name_to_id: dict[str, str] = {}
    for c in conditions_raw:
        cid = str(c.get("condition_id", "")).strip()
        cname = str(c.get("condition_name", "")).strip()
        if not cid or not cname or cid in conditions_by_id:
            continue
        conditions_by_id[cid] = c
        name_to_id[cname] = cid
        name_to_id[cname.lower()] = cid
        conditions_list.append(c)

    # Load sources
    sources_by_id: dict[str, dict[str, Any]] = {}
    if sources_path.exists():
        with sources_path.open("r", encoding="utf-8") as f:
            for s in json.load(f):
                sid = str(s.get("source_id", "")).strip()
                if sid and sid not in sources_by_id:
                    sources_by_id[sid] = s

    # Load conflict rules
    conflict_rules: list[dict[str, Any]] = []
    if conflicts_path.exists():
        with conflicts_path.open("r", encoding="utf-8") as f:
            conflict_rules = json.load(f)

    # Load exercises from JSON (primary) or CSV (fallback) — never merge both to avoid duplicates
    raw_records: list[dict[str, Any]] = []
    if exercises_json_path.exists():
        with exercises_json_path.open("r", encoding="utf-8") as f:
            raw_records = json.load(f)
    elif exercises_csv_path.exists():
        df_csv = pd.read_csv(exercises_csv_path)
        raw_records = df_csv.to_dict(orient="records")
    else:
        raise FileNotFoundError(
            f"Missing exercise_recommendations.json and .csv in {base}"
        )

    valid_cids = set(conditions_by_id.keys())
    valid_sids = set(sources_by_id.keys())

    exercises: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for raw in raw_records:
        cleaned = _clean_record(raw, valid_cids, valid_sids)
        if cleaned is None:
            continue
        if cleaned["exercise_id"] in seen_ids:
            continue
        seen_ids.add(cleaned["exercise_id"])
        # Ensure canonical condition name from conditions.json
        cond_meta = conditions_by_id.get(cleaned["condition_id"])
        if cond_meta and not cleaned["condition"]:
            cleaned["condition"] = cond_meta["condition_name"]
        # Attach resolved source dict (or empty dict if missing)
        cleaned["source"] = sources_by_id.get(cleaned["source_id"], {})
        cleaned["emoji"] = CATEGORY_EMOJIS.get(cleaned["category"], "🏃")
        exercises.append(cleaned)

    return {
        "conditions_list": conditions_list,
        "conditions_by_id": conditions_by_id,
        "name_to_id": name_to_id,
        "sources_by_id": sources_by_id,
        "conflict_rules": conflict_rules,
        "exercises": exercises,
    }


def get_recommendations_dataframe(data_dir: str | Path = DATA_DIR) -> pd.DataFrame:
    """Return a clean Pandas DataFrame built from the CSV (or JSON fallback) for tabular queries."""
    base = Path(data_dir)
    csv_path = base / "exercise_recommendations.csv"
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        df = df.drop_duplicates(subset=["exercise_id"]).reset_index(drop=True)
        return df
    db = load_database(base)
    return pd.DataFrame(db["exercises"])


def get_conditions(data_dir: str | Path = DATA_DIR) -> list[str]:
    """Return list of all condition names dynamically loaded from conditions.json."""
    db = load_database(data_dir)
    return [c["condition_name"] for c in db["conditions_list"]]


def get_condition_records(data_dir: str | Path = DATA_DIR) -> list[dict[str, Any]]:
    """Return full metadata records for all conditions."""
    return list(load_database(data_dir)["conditions_list"])


def get_condition_categories(data_dir: str | Path = DATA_DIR) -> list[str]:
    """Return unique clinical domain categories in display order."""
    seen: list[str] = []
    for c in get_condition_records(data_dir):
        cat = c.get("condition_category", "Other")
        if cat not in seen:
            seen.append(cat)
    return seen


def get_condition_emoji(condition_name: str, data_dir: str | Path = DATA_DIR) -> str:
    """Return domain emoji for a condition name or condition_id."""
    db = load_database(data_dir)
    cid = db["name_to_id"].get(condition_name) or db["name_to_id"].get(str(condition_name).lower())
    if cid is None and condition_name in db["conditions_by_id"]:
        cid = condition_name
    if cid is None:
        return "🏥"
    domain = db["conditions_by_id"][cid].get("condition_category", "")
    return DOMAIN_EMOJIS.get(domain, "🏥")


def get_all_exercises(data_dir: str | Path = DATA_DIR) -> list[dict[str, Any]]:
    """Return all deduplicated exercise records."""
    return list(load_database(data_dir)["exercises"])


def get_sources_list(data_dir: str | Path = DATA_DIR) -> list[dict[str, Any]]:
    """Return all source records."""
    return list(load_database(data_dir)["sources_by_id"].values())


def resolve_condition_ids(selected_conditions: list[str], data_dir: str | Path = DATA_DIR) -> list[str]:
    """Resolve a list of condition names or condition IDs into ordered unique condition_ids."""
    db = load_database(data_dir)
    resolved: list[str] = []
    seen: set[str] = set()
    for item in selected_conditions:
        key = str(item).strip()
        cid = None
        if key in db["conditions_by_id"]:
            cid = key
        elif key in db["name_to_id"]:
            cid = db["name_to_id"][key]
        elif key.lower() in db["name_to_id"]:
            cid = db["name_to_id"][key.lower()]
        if cid and cid not in seen:
            seen.add(cid)
            resolved.append(cid)
    return resolved


def evaluate_conflicts(selected_condition_ids: list[str], conflict_rules: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return active cross-condition safety conflicts when 2 or more conditions are selected."""
    if len(selected_condition_ids) < 2:
        return []
    selected_set = set(selected_condition_ids)
    return [
        rule
        for rule in conflict_rules
        if all(cid in selected_set for cid in rule.get("condition_ids", []))
    ]


def exercise_conflict_warnings(safety_tags: list[str], active_conflicts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return active conflict rules whose flagged_safety_tags overlap an exercise's safety_tags."""
    if not active_conflicts or not safety_tags:
        return []
    tag_set = set(safety_tags)
    return [
        rule
        for rule in active_conflicts
        if any(tag in tag_set for tag in rule.get("flagged_safety_tags", []))
    ]


def get_recommendations(
    selected_conditions: list[str],
    is_adult: bool = True,
    data_dir: str | Path = DATA_DIR,
) -> dict[str, Any]:
    """
    Get condition-specific exercise recommendations, safety metadata, conflict checks,
    and source citations for selected health conditions.

    For users under 18 (`is_adult=False`), returns no adult condition-specific exercises
    and sets `adult_only_blocked=True`.
    """
    db = load_database(data_dir)
    selected_ids = resolve_condition_ids(selected_conditions, data_dir)

    if not is_adult:
        return {
            "adult_only_blocked": True,
            "under_18_notice": UNDER_18_NOTICE,
            "selected_condition_ids": selected_ids,
            "conditions": [],
            "exercises": [],
            "safety_notes": [],
            "sources": [],
            "multi_condition_selected": len(selected_ids) > 1,
            "active_conflicts": [],
            "has_conflicts": False,
            "conflict_warning": None,
        }

    condition_metas = [db["conditions_by_id"][cid] for cid in selected_ids]

    active_conflicts = evaluate_conflicts(selected_ids, db["conflict_rules"])
    multi_selected = len(selected_ids) > 1

    # Collect matching exercises grouped in condition selection order
    exercises: list[dict[str, Any]] = []
    sources_seen: dict[str, dict[str, Any]] = {}

    for cid in selected_ids:
        for ex in db["exercises"]:
            if ex["condition_id"] != cid:
                continue
            flagged = exercise_conflict_warnings(ex.get("safety_tags", []), active_conflicts)
            ex_copy = {**ex, "conflict_warnings": flagged}
            exercises.append(ex_copy)
            src = ex.get("source")
            if src and src.get("source_id"):
                sources_seen[src["source_id"]] = src

    # Safety notes preserving clearance priority and evidence gaps
    safety_notes = []
    for cond in condition_metas:
        priority = cond.get("requires_medical_clearance_priority", "Standard")
        safety_notes.append({
            "condition_id": cond["condition_id"],
            "condition_name": cond["condition_name"],
            "condition_category": cond.get("condition_category", ""),
            "requires_medical_clearance_priority": priority,
            "general_safety_note": cond.get("general_safety_note", ""),
            "evidence_gap_note": cond.get("evidence_gap_note", ""),
            "high_priority": priority == "High",
        })

    conflict_warning = None
    if active_conflicts:
        titles = "; ".join(r["title"] for r in active_conflicts)
        conflict_warning = (
            f"Multi-condition clinical safety conflict(s) detected: {titles}. "
            "Review flagged exercises and consult a qualified healthcare professional before combining routines."
        )

    return {
        "adult_only_blocked": False,
        "under_18_notice": UNDER_18_NOTICE,
        "selected_condition_ids": selected_ids,
        "conditions": condition_metas,
        "exercises": exercises,
        "safety_notes": safety_notes,
        "sources": list(sources_seen.values()),
        "multi_condition_selected": multi_selected,
        "active_conflicts": active_conflicts,
        "has_conflicts": len(active_conflicts) > 0,
        "conflict_warning": conflict_warning,
    }


def extract_starting_minutes(duration_text: str | None) -> int | None:
    """
    Extract a starting minute number ONLY if the guideline duration explicitly mentions minutes.
    Returns None if duration is null or not expressed in minutes (e.g., 'As individually prescribed').
    """
    if _is_missing(duration_text):
        return None
    text = str(duration_text).lower()
    if "minute" not in text and "min" not in text:
        return None
    match = re.search(r"(\d+)", text)
    return int(match.group(1)) if match else None


def generate_report(
    selected_conditions: list[str],
    chosen_exercise_ids: list[str] | None = None,
    is_adult: bool = True,
    data_dir: str | Path = DATA_DIR,
) -> str:
    """Generate a downloadable plain-text educational report grounded strictly in the dataset."""
    if not is_adult:
        return "\n".join([
            "=" * 64,
            "  YogAlign – Youth Safety Advisory (Under 18)",
            "=" * 64,
            f"  Generated: {datetime.now():%d %B %Y, %I:%M %p}",
            "",
            UNDER_18_NOTICE,
            "",
            "=" * 64,
        ])

    result = get_recommendations(selected_conditions, is_adult=True, data_dir=data_dir)
    cond_names = [c["condition_name"] for c in result["conditions"]]

    lines = [
        "=" * 64,
        "  YogAlign – Evidence-Based Exercise & Yoga Reference Plan",
        "=" * 64,
        f"  Generated:  {datetime.now():%d %B %Y, %I:%M %p}",
        "  Population: Adults (18+)",
        f"  Conditions: {', '.join(cond_names)}",
        "=" * 64,
        "",
    ]

    if result["multi_condition_selected"]:
        lines.append("MULTI-CONDITION SAFETY NOTICE")
        lines.append(
            "You selected multiple health conditions. An exercise listed for one condition "
            "is NOT automatically safe for your other selected conditions. Consult a qualified "
            "healthcare professional before combining routines."
        )
        lines.append("")

    if result["active_conflicts"]:
        lines.append("ACTIVE MULTI-CONDITION CONFLICTS")
        lines.append("-" * 44)
        for rule in result["active_conflicts"]:
            lines.append(f"[{rule['severity']} Severity] {rule['title']}")
            lines.append(f"  Warning:  {rule['warning_message']}")
            lines.append(f"  Guidance: {rule['guidance_action']}")
        lines.append("")

    lines.append("CONDITION SAFETY NOTES & EVIDENCE TRANSPARENCY")
    lines.append("-" * 44)
    for note in result["safety_notes"]:
        lines.append(
            f"\n* {note['condition_name']} ({note['condition_id']}) "
            f"[Medical Clearance Priority: {note['requires_medical_clearance_priority']}]"
        )
        lines.append(f"  Safety: {note['general_safety_note']}")
        if note.get("evidence_gap_note"):
            lines.append(f"  Evidence Note: {note['evidence_gap_note']}")

    lines.append("\n" + "-" * 44)
    lines.append("SELECTED / MATCHING EXERCISES")
    lines.append("-" * 44)

    chosen_set = set(chosen_exercise_ids) if chosen_exercise_ids else None
    for ex in result["exercises"]:
        if chosen_set is not None and ex["exercise_id"] not in chosen_set and ex["exercise_name"] not in chosen_set:
            continue

        lines.append(f"\n[{ex['exercise_id']}] {ex['exercise_name']}")
        lines.append(f"  Condition:      {ex['condition']}")
        lines.append(f"  Category:       {ex['category']} | Difficulty: {ex['difficulty_level']}")
        lines.append(f"  Evidence Type:  {ex['evidence_type']}")
        if ex.get("conflict_warnings"):
            for cw in ex["conflict_warnings"]:
                lines.append(f"  CONFLICT CAUTION ({cw['severity']}): {cw['title']} — {cw['guidance_action']}")
        lines.append(f"  Overview:       {ex['description']}")
        lines.append(f"  Benefits:       {ex['potential_benefits']}")
        lines.append(f"  Duration:       {format_optional(ex.get('suggested_duration'))}")
        lines.append(f"  Frequency:      {format_optional(ex.get('suggested_frequency'))}")
        lines.append(f"  Intensity:      {format_optional(ex.get('intensity'))}")
        lines.append(f"  Equipment:      {format_optional(ex.get('equipment'), 'None')}")
        if ex.get("instructions"):
            lines.append("  Instructions:")
            for idx, step in enumerate(ex["instructions"], 1):
                lines.append(f"    {idx}. {step}")
        if ex.get("modifications"):
            lines.append(f"  Modifications:  {ex['modifications']}")
        lines.append(f"  Precautions:    {ex['precautions']}")
        if ex.get("contraindications"):
            lines.append(f"  Contraindications: {ex['contraindications']}")
        lines.append(f"  Prof. Guidance: {ex['professional_guidance']}")

        src = ex.get("source") or {}
        if src:
            lines.append(
                f"  Source ({ex['source_id']}): {src.get('source_title', '')} — "
                f"{src.get('organisation', '')} ({src.get('source_url', '')})"
            )

    lines.append("\n" + "-" * 44)
    lines.append("REFERENCE SOURCES")
    lines.append("-" * 44)
    for src in result["sources"]:
        lines.append(
            f"  - [{src['source_id']}] {src.get('source_title', '')} | "
            f"{src.get('organisation', '')} | {src.get('source_url', '')}"
        )

    lines.append("\n" + "=" * 64)
    lines.append("DISCLAIMER")
    lines.append(
        "Educational use for adults (18+) only. Does not diagnose, treat, cure, or prevent "
        "any disease, and does not replace professional medical advice or supervised rehabilitation."
    )
    lines.append("=" * 64)

    return "\n".join(lines)
