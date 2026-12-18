"""
Posture evaluation and CSV benchmark module for YogAlign.
Evaluates rule-based posture criteria against visibility-validated records from
`yoga_angles_5poses.csv` and `yoga_angles_8poses.csv`, reporting genuine accuracy,
precision, recall, F1, and confusion metrics (never fabricated).
"""

from __future__ import annotations

from typing import Any

from modules.posture_data_loader import (
    CSV_TO_YOGALIGN_POSE,
    YOGALIGN_TO_CSV_POSE,
    assess_ml_suitability,
    load_posture_angle_datasets,
)
from modules.posture_feedback import evaluate_pose


def _row_to_angles_dict(row) -> dict[str, float]:
    """Convert a CSV row to the live angle dictionary convention."""
    hip_tilt_dev = min(float(row["hip_tilt"]), abs(180.0 - float(row["hip_tilt"])))
    return {
        "left_elbow": float(row["l_elbow"]),
        "right_elbow": float(row["r_elbow"]),
        "left_shoulder": float(row["l_shoulder"]),
        "right_shoulder": float(row["r_shoulder"]),
        "left_hip": float(row["l_hip"]),
        "right_hip": float(row["r_hip"]),
        "left_knee": float(row["l_knee"]),
        "right_knee": float(row["r_knee"]),
        "torso_lean": float(row["torso_lean"]),
        "hip_tilt": hip_tilt_dev,
    }


def evaluate_rules_on_dataset(
    score_threshold: int = 75,
    split_filter: str | None = None,
) -> dict[str, Any]:
    """
    Evaluate YogAlign's upgraded bilateral rules on visibility-valid CSV rows.
    Treats `score >= score_threshold` as predicting the target pose vs. all other poses.
    """
    data = load_posture_angle_datasets()
    df = data["valid_df"]
    if split_filter:
        df = df[df["split"] == split_filter].reset_index(drop=True)

    per_pose_metrics = {}
    for ya_pose, csv_pose in YOGALIGN_TO_CSV_POSE.items():
        tp = fp = tn = fn = 0
        pos_scores, neg_scores = [], []

        for _, row in df.iterrows():
            angles = _row_to_angles_dict(row)
            res = evaluate_pose(ya_pose, angles, visibility_ok=True)
            pred_pos = res["score"] >= score_threshold
            is_pos = row["pose_name"] == csv_pose

            if is_pos:
                pos_scores.append(res["score"])
                if pred_pos:
                    tp += 1
                else:
                    fn += 1
            else:
                neg_scores.append(res["score"])
                if pred_pos:
                    fp += 1
                else:
                    tn += 1

        total = tp + fp + tn + fn
        acc = (tp + tn) / total if total else 0.0
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0

        per_pose_metrics[ya_pose] = {
            "csv_pose": csv_pose,
            "pos_count": len(pos_scores),
            "neg_count": len(neg_scores),
            "pos_mean_score": round(sum(pos_scores) / len(pos_scores), 1) if pos_scores else None,
            "neg_mean_score": round(sum(neg_scores) / len(neg_scores), 1) if neg_scores else None,
            "tp": tp,
            "fp": fp,
            "tn": tn,
            "fn": fn,
            "accuracy": round(acc, 3),
            "precision": round(prec, 3),
            "recall": round(rec, 3),
            "f1": round(f1, 3),
        }

    return {
        "split_filter": split_filter or "all_valid_vis",
        "score_threshold": score_threshold,
        "rows_evaluated": int(len(df)),
        "low_vis_excluded": data["low_vis_rows"],
        "per_pose": per_pose_metrics,
        "ml_audit": assess_ml_suitability(),
    }


if __name__ == "__main__":
    for split in (None, "test"):
        rep = evaluate_rules_on_dataset(split_filter=split)
        print(f"\n=== Evaluation ({rep['split_filter']}, rows={rep['rows_evaluated']}) ===")
        for pose, m in rep["per_pose"].items():
            print(
                f"  {pose:16s} | Pos={m['pos_count']:2d} (mean={m['pos_mean_score']}%) "
                f"| TP={m['tp']} FN={m['fn']} FP={m['fp']} TN={m['tn']} "
                f"| Acc={m['accuracy']:.3f} Prec={m['precision']:.3f} Rec={m['recall']:.3f} F1={m['f1']:.3f}"
            )
