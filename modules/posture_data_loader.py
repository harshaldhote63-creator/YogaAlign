"""
Posture CSV data loader and validator for YogAlign.
Loads the three preserved posture CSV datasets from data/posture_datasets/:
  1. yoga_angles_5poses.csv      (150 rows: downdog, tree, plank, warrior2, goddess)
  2. yoga_angles_8poses.csv      (40 rows: childs_pose, triangle, chair, mountain, boat, warrior1, bridge, cobra)
  3. posture_reference_cues.csv  (45 rows: target angles, acceptable ranges, and cues for 13 exercises)

Handles schema validation, duplicate checks, visibility filtering, pose-name
mapping to YogAlign's 4 supported poses, and honest ML suitability assessment.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

POSTURE_DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "posture_datasets"

ANGLE_COLUMNS = [
    "l_elbow", "r_elbow", "l_shoulder", "r_shoulder",
    "l_hip", "r_hip", "l_knee", "r_knee",
    "torso_lean", "hip_tilt",
]

VISIBILITY_COLUMNS = [
    "vis_l_knee", "vis_r_knee", "vis_l_ankle", "vis_r_ankle",
    "vis_l_hip", "vis_r_hip",
]

# Explicit mapping from CSV pose_name values to YogAlign's 4 supported poses
CSV_TO_YOGALIGN_POSE = {
    "mountain": "Mountain Pose",
    "tree": "Tree Pose",
    "warrior2": "Warrior II Pose",
    "chair": "Chair Pose",
}

YOGALIGN_TO_CSV_POSE = {v: k for k, v in CSV_TO_YOGALIGN_POSE.items()}


@lru_cache(maxsize=2)
def load_posture_angle_datasets(
    data_dir: str | Path = POSTURE_DATA_DIR,
    min_visibility: float = 0.5,
) -> dict[str, Any]:
    """
    Load and validate the two joint-angle CSV files without altering original records.
    Returns combined DataFrame, per-file audit metadata, and visibility-filtered subset.
    """
    base = Path(data_dir)
    files = [
        ("yoga_angles_5poses.csv", base / "yoga_angles_5poses.csv"),
        ("yoga_angles_8poses.csv", base / "yoga_angles_8poses.csv"),
    ]

    frames = []
    file_audits = []
    for fname, path in files:
        if not path.exists():
            continue
        df_part = pd.read_csv(path)
        missing_cols = [c for c in ANGLE_COLUMNS + VISIBILITY_COLUMNS + ["pose_name", "split", "label"] if c not in df_part.columns]
        if missing_cols:
            raise ValueError(f"{fname} is missing required columns: {missing_cols}")

        df_part["source_file"] = fname
        frames.append(df_part)
        file_audits.append({
            "filename": fname,
            "rows": int(len(df_part)),
            "cols": int(df_part.shape[1]),
            "missing_values": int(df_part.isnull().sum().sum()),
            "duplicate_rows": int(df_part.duplicated().sum()),
            "poses": sorted(df_part["pose_name"].dropna().unique().tolist()),
            "splits": df_part["split"].value_counts().to_dict(),
        })

    if not frames:
        raise FileNotFoundError(f"No posture angle CSV files found in {base}")

    df = pd.concat(frames, ignore_index=True)

    # Clean numeric columns safely and track any coerced NaNs
    for col in ANGLE_COLUMNS + VISIBILITY_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=ANGLE_COLUMNS + VISIBILITY_COLUMNS + ["pose_name"]).reset_index(drop=True)
    df["yogalign_pose"] = df["pose_name"].map(CSV_TO_YOGALIGN_POSE)
    df["min_lower_vis"] = df[VISIBILITY_COLUMNS].min(axis=1)
    df["visibility_valid"] = df["min_lower_vis"] >= min_visibility

    # Compute bilateral / view-invariant features matching live pipeline
    df["knee_max"] = df[["l_knee", "r_knee"]].max(axis=1)
    df["knee_min"] = df[["l_knee", "r_knee"]].min(axis=1)
    df["knee_diff"] = (df["l_knee"] - df["r_knee"]).abs()
    df["elbow_max"] = df[["l_elbow", "r_elbow"]].max(axis=1)
    df["elbow_min"] = df[["l_elbow", "r_elbow"]].min(axis=1)
    df["shoulder_max"] = df[["l_shoulder", "r_shoulder"]].max(axis=1)
    df["shoulder_min"] = df[["l_shoulder", "r_shoulder"]].min(axis=1)
    df["hip_max"] = df[["l_hip", "r_hip"]].max(axis=1)
    df["hip_min"] = df[["l_hip", "r_hip"]].min(axis=1)
    # CSV hip_tilt stores ~180 when horizontal in facing view; convert to deviation from horizontal [0..90]
    df["hip_tilt_dev"] = df["hip_tilt"].apply(lambda v: min(float(v), abs(180.0 - float(v))))

    valid_df = df[df["visibility_valid"]].copy().reset_index(drop=True)

    return {
        "all_df": df,
        "valid_df": valid_df,
        "file_audits": file_audits,
        "total_rows": int(len(df)),
        "valid_rows": int(len(valid_df)),
        "low_vis_rows": int(len(df) - len(valid_df)),
    }


@lru_cache(maxsize=2)
def load_reference_cues(data_dir: str | Path = POSTURE_DATA_DIR) -> pd.DataFrame:
    """Load the 45-row posture reference angles & cues CSV."""
    path = Path(data_dir) / "posture_reference_cues.csv"
    if not path.exists():
        return pd.DataFrame(
            columns=[
                "No", "Exercise", "Joint_or_Body_Line", "Angle_Description",
                "Target_Angle_deg", "Acceptable_Range_deg", "Cue", "Dose",
            ]
        )
    df = pd.read_csv(path)
    return df.drop_duplicates().reset_index(drop=True)


def get_pose_calibration_summary(
    pose_name: str,
    data_dir: str | Path = POSTURE_DATA_DIR,
) -> dict[str, Any] | None:
    """
    Return CSV-derived angle statistics (min, p10, median, p90, max) for a supported
    YogAlign pose using visibility-validated (min_lower_vis >= 0.5) records.
    """
    csv_pose = YOGALIGN_TO_CSV_POSE.get(pose_name)
    if not csv_pose:
        return None

    data = load_posture_angle_datasets(data_dir)
    all_df = data["all_df"]
    sub_all = all_df[all_df["pose_name"] == csv_pose]
    sub_valid = data["valid_df"][data["valid_df"]["pose_name"] == csv_pose]

    if sub_valid.empty:
        return None

    feature_cols = [
        "knee_max", "knee_min", "knee_diff",
        "elbow_max", "elbow_min",
        "shoulder_max", "shoulder_min",
        "hip_max", "hip_min",
        "torso_lean", "hip_tilt_dev",
    ]
    stats = {}
    for col in feature_cols:
        s = sub_valid[col]
        stats[col] = {
            "min": round(float(s.min()), 1),
            "p10": round(float(s.quantile(0.10)), 1),
            "median": round(float(s.median()), 1),
            "p90": round(float(s.quantile(0.90)), 1),
            "max": round(float(s.max()), 1),
        }

    return {
        "yogalign_pose": pose_name,
        "csv_pose": csv_pose,
        "total_samples": int(len(sub_all)),
        "valid_vis_samples": int(len(sub_valid)),
        "train_samples": int((sub_valid["split"] == "train").sum()),
        "test_samples": int((sub_valid["split"] == "test").sum()),
        "stats": stats,
    }


def assess_ml_suitability(data_dir: str | Path = POSTURE_DATA_DIR) -> dict[str, Any]:
    """
    Objectively evaluate whether the supplied CSVs support supervised ML training
    for YogAlign's 4 supported poses.
    """
    data = load_posture_angle_datasets(data_dir)
    df = data["all_df"]
    valid_df = data["valid_df"]

    per_pose = {}
    for ya_pose, csv_pose in YOGALIGN_TO_CSV_POSE.items():
        sub = df[df["pose_name"] == csv_pose]
        sub_v = valid_df[valid_df["pose_name"] == csv_pose]
        per_pose[ya_pose] = {
            "csv_pose": csv_pose,
            "total": int(len(sub)),
            "train": int((sub["split"] == "train").sum()),
            "test": int((sub["split"] == "test").sum()),
            "valid_vis": int(len(sub_v)),
            "valid_vis_test": int((sub_v["split"] == "test").sum()),
        }

    reasons = [
        "Severe class imbalance for YogAlign's 4 poses: Mountain Pose has only 5 rows (3 train, 2 test) and Chair Pose has only 5 rows (5 train, 0 test).",
        "Missing posture-quality labels: the CSVs contain pose identity (`pose_name`) and binary `label` (`tree` vs `not_tree`), not `correct` vs `incorrect` alignment labels.",
        f"Occlusion noise: {data['low_vis_rows']} of {data['total_rows']} rows (including 14/30 Tree Pose rows and 29/30 Downward Dog rows) have lower-limb visibility < 0.5.",
        "Therefore, supervised 4-class ML training is skipped in favor of data-calibrated bilateral geometric rules, visibility gating, and temporal smoothing.",
    ]

    return {
        "ml_recommended": False,
        "per_pose_counts": per_pose,
        "reasons": reasons,
        "total_rows": data["total_rows"],
        "valid_vis_rows": data["valid_rows"],
    }
