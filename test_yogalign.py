"""YogAlign test suite – run with: python test_yogalign.py"""
import os
import sys
from types import SimpleNamespace

import numpy as np

# Ensure we're in the project dir
os.chdir(os.path.dirname(os.path.abspath(__file__)))

passed = 0
failed = 0


def test(name, fn):
    global passed, failed
    try:
        fn()
        print(f"  PASS  {name}")
        passed += 1
    except Exception as e:
        print(f"  FAIL  {name}: {e}")
        failed += 1


print(f"Python: {sys.version}")
print(f"Working dir: {os.getcwd()}")
print()

# --- Module imports ---
print("=== MODULE IMPORTS ===")


def t_angle():
    from modules.angle_calculation import (
        TemporalAngleSmoother,
        calculate_angle,
        calculate_angle_atan2,
        calculate_hip_tilt,
        calculate_torso_lean,
    )
test("angle_calculation imports", t_angle)


def t_posture():
    from modules.posture_feedback import (
        PoseStabilityFilter,
        YOGA_POSES,
        evaluate_pose,
        get_pose_info,
        get_pose_names,
    )
test("posture_feedback imports", t_posture)


def t_posture_data():
    from modules.posture_data_loader import (
        assess_ml_suitability,
        get_pose_calibration_summary,
        load_posture_angle_datasets,
        load_reference_cues,
    )
test("posture_data_loader imports", t_posture_data)


def t_posture_eval():
    from modules.posture_evaluation import evaluate_rules_on_dataset
test("posture_evaluation imports", t_posture_eval)


def t_rec():
    from modules.recommendation_engine import (
        NOTICE,
        UNDER_18_NOTICE,
        format_optional,
        generate_report,
        get_all_exercises,
        get_condition_categories,
        get_condition_emoji,
        get_conditions,
        get_recommendations,
        get_recommendations_dataframe,
        load_database,
    )
test("recommendation_engine imports", t_rec)


def t_styles():
    from modules.styles import MAIN_CSS, inject_styles, section_header
test("styles imports", t_styles)


def t_pose_det():
    from modules.pose_detection import (
        ANGLE_TRIPLES,
        MEDIAPIPE_AVAILABLE,
        PoseDetector,
        assess_frame_quality,
        extract_angles,
    )
    print(f"         MediaPipe available: {MEDIAPIPE_AVAILABLE}")
test("pose_detection imports", t_pose_det)


def t_camera():
    from modules.camera import WEBRTC_AVAILABLE, YogAlignPoseProcessor
    print(f"         WebRTC available: {WEBRTC_AVAILABLE}")
test("camera imports", t_camera)


print()

# --- Angle calculations & Temporal smoothing ---
print("=== ANGLE CALCULATIONS & SMOOTHING ===")


def t_angle_90():
    from modules.angle_calculation import calculate_angle
    a = calculate_angle((0, 0), (1, 0), (1, 1))
    assert 85 <= a <= 95, f"Expected ~90, got {a}"
test("90-degree angle", t_angle_90)


def t_angle_180():
    from modules.angle_calculation import calculate_angle
    a = calculate_angle((0, 0), (1, 0), (2, 0))
    assert 175 <= a <= 180, f"Expected ~180, got {a}"
test("180-degree angle (straight)", t_angle_180)


def t_angle_aspect_ratio():
    from modules.angle_calculation import calculate_angle
    # In normalized [0..1] on a 1280x720 frame, dx=90/1280 and dy=90/720 form a true 90-deg angle
    p_a = SimpleNamespace(x=0.5, y=0.5 - 90 / 720)
    p_b = SimpleNamespace(x=0.5, y=0.5)
    p_c = SimpleNamespace(x=0.5 + 90 / 1280, y=0.5)
    ang_scaled = calculate_angle(p_a, p_b, p_c, frame_size=(1280, 720))
    assert 89.0 <= ang_scaled <= 91.0, f"Expected 90.0 with pixel scaling, got {ang_scaled}"
test("pixel-scaled angle eliminates aspect-ratio distortion", t_angle_aspect_ratio)


def t_torso_and_hip():
    from modules.angle_calculation import calculate_hip_tilt, calculate_torso_lean
    ls = SimpleNamespace(x=0.4, y=0.3)
    rs = SimpleNamespace(x=0.6, y=0.3)
    lh = SimpleNamespace(x=0.4, y=0.6)
    rh = SimpleNamespace(x=0.6, y=0.6)
    assert calculate_torso_lean(ls, rs, lh, rh, frame_size=(640, 480)) == 0.0
    assert calculate_hip_tilt(lh, rh, frame_size=(640, 480)) == 0.0
test("torso_lean and hip_tilt vertical/level geometry", t_torso_and_hip)


def t_smoother():
    from modules.angle_calculation import TemporalAngleSmoother
    sm = TemporalAngleSmoother(alpha=0.5, max_stale_frames=2)
    s1 = sm.update({"left_knee": 170.0}, reliable=True)
    s2 = sm.update({"left_knee": 160.0}, reliable=True)
    assert 160.0 < s2["left_knee"] < 170.0, f"Expected smoothed value, got {s2}"
    # Unreliable frames reset buffer cleanly
    assert sm.update({}, reliable=False) == {}
    assert sm.update({}, reliable=False) == {}
    s3 = sm.update({"left_knee": 100.0}, reliable=True)
    assert s3["left_knee"] == 100.0, "Buffer should reset after stale frames"
test("TemporalAngleSmoother EMA & stale-frame reset", t_smoother)


def t_angle_atan2():
    from modules.angle_calculation import calculate_angle_atan2
    a = calculate_angle_atan2((0, 0), (1, 0), (1, 1))
    assert 85 <= a <= 95, f"Expected ~90, got {a}"
test("atan2 angle calc", t_angle_atan2)


def t_angle_zero():
    from modules.angle_calculation import calculate_angle
    a = calculate_angle((1, 1), (1, 1), (1, 1))
    assert a == 0.0
test("zero-length vectors", t_angle_zero)


print()

# --- Posture CSV datasets & MediaPipe detection ---
print("=== POSTURE CSV DATASETS & MEDIAPIPE ===")


def t_posture_csv_load():
    from modules.posture_data_loader import load_posture_angle_datasets, load_reference_cues
    data = load_posture_angle_datasets()
    assert data["total_rows"] == 190, f"Expected 190 rows, got {data['total_rows']}"
    assert data["valid_rows"] == 126, f"Expected 126 valid-vis rows, got {data['valid_rows']}"
    assert data["low_vis_rows"] == 64
    cues = load_reference_cues()
    assert len(cues) == 45, f"Expected 45 cue rows, got {len(cues)}"
test("all 3 posture CSVs load cleanly (190 angle + 45 cue rows)", t_posture_csv_load)


def t_calibration_and_ml_audit():
    from modules.posture_data_loader import assess_ml_suitability, get_pose_calibration_summary
    for pose in ("Mountain Pose", "Tree Pose", "Warrior II Pose", "Chair Pose"):
        cal = get_pose_calibration_summary(pose)
        assert cal is not None and cal["valid_vis_samples"] >= 5
    ml = assess_ml_suitability()
    assert ml["ml_recommended"] is False
    assert ml["per_pose_counts"]["Chair Pose"]["test"] == 0
test("CSV calibration summaries & honest ML audit", t_calibration_and_ml_audit)


def t_mediapipe_init_and_frame():
    from modules.pose_detection import MEDIAPIPE_AVAILABLE, PoseDetector
    if not MEDIAPIPE_AVAILABLE:
        return
    det = PoseDetector(static_image_mode=False)
    info = det.get_model_info()
    assert info["tracking_mode"] == "VIDEO"
    blank = np.zeros((480, 640, 3), dtype=np.uint8)
    out, angles, reliable = det.process_frame(blank, mirror=True)
    assert out.shape == (480, 640, 3)
    assert angles == {}
    assert reliable is False
    q = det.get_quality_report()
    assert q["ok"] is False and len(q["issues"]) >= 1
    det.release()
test("MediaPipe VIDEO tracking, quality checks & safe blank-frame handling", t_mediapipe_init_and_frame)


def t_visibility_zero_bug_fixed():
    from modules.pose_detection import _lm_visibility
    lm_zero = SimpleNamespace(x=0.5, y=0.5, visibility=0.0)
    assert _lm_visibility(lm_zero) == 0.0, "Zero visibility must not become 1.0"
test("landmark visibility=0.0 preserved (not masked as 1.0)", t_visibility_zero_bug_fixed)


def t_eval_benchmark():
    from modules.posture_evaluation import evaluate_rules_on_dataset
    rep = evaluate_rules_on_dataset()
    assert rep["rows_evaluated"] == 126
    assert rep["per_pose"]["Mountain Pose"]["tp"] == 5
    assert rep["per_pose"]["Chair Pose"]["tp"] == 5
    assert rep["per_pose"]["Tree Pose"]["tp"] >= 12
    assert rep["per_pose"]["Warrior II Pose"]["tp"] >= 20
test("upgraded rules benchmarked on CSV dataset", t_eval_benchmark)


print()

# --- Recommendation engine (27-condition database) ---
print("=== RECOMMENDATION ENGINE ===")


def t_db_load():
    from modules.recommendation_engine import load_database
    db = load_database()
    assert len(db["conditions_list"]) == 27
    assert len(db["exercises"]) == 139
    assert len(db["sources_by_id"]) == 30
    assert len(db["conflict_rules"]) == 14
test("database loads cleanly (27 conds / 139 ex / 30 src / 14 rules)", t_db_load)


def t_json_csv_consistency():
    from modules.recommendation_engine import get_all_exercises, get_recommendations_dataframe
    ex_json = get_all_exercises()
    df_csv = get_recommendations_dataframe()
    assert len(df_csv) == len(ex_json) == 139
    json_ids = [e["exercise_id"] for e in ex_json]
    assert len(set(json_ids)) == 139
    assert json_ids == df_csv["exercise_id"].tolist()
test("JSON and CSV parity & no duplicates", t_json_csv_consistency)


def t_all_conditions_work():
    from modules.recommendation_engine import get_conditions, get_recommendations
    conditions = get_conditions()
    assert len(conditions) == 27
    for cname in conditions:
        res = get_recommendations([cname], is_adult=True)
        assert len(res["exercises"]) >= 1
        assert len(res["safety_notes"]) == 1
        assert len(res["sources"]) >= 1
        for ex in res["exercises"]:
            assert ex["source"].get("source_url")
test("all 27 conditions return valid exercises & clickable URLs", t_all_conditions_work)


def t_multi_condition_conflict():
    from modules.recommendation_engine import get_recommendations
    res = get_recommendations(["Osteoporosis and Low Bone Density", "Lower Back Pain"], is_adult=True)
    assert res["multi_condition_selected"] is True
    assert res["has_conflicts"] is True
    assert any(r["rule_id"] == "CONF-01" for r in res["active_conflicts"])
    assert len([e for e in res["exercises"] if e.get("conflict_warnings")]) >= 1
test("multi-condition conflict detection (CONF-01 Osteoporosis + LBP)", t_multi_condition_conflict)


def t_under_18_gate():
    from modules.recommendation_engine import UNDER_18_NOTICE, generate_report, get_recommendations
    res = get_recommendations(["Asthma"], is_adult=False)
    assert res["adult_only_blocked"] is True
    assert res["exercises"] == []
    assert res["under_18_notice"] == UNDER_18_NOTICE
    rep = generate_report(["Asthma"], is_adult=False)
    assert "Under 18" in rep and "EX-AST" not in rep
test("under-18 adult-dataset gate blocks adult prescriptions", t_under_18_gate)


def t_null_handling():
    from modules.recommendation_engine import extract_starting_minutes, format_optional
    assert format_optional(None) == "Not specified in cited guideline"
    assert format_optional(float("nan")) == "Not specified in cited guideline"
    assert extract_starting_minutes(None) is None
    assert extract_starting_minutes("As individually prescribed") is None
    assert extract_starting_minutes("10-30 minutes") == 10
test("missing/null field handling without fabrication", t_null_handling)


def t_report():
    from modules.recommendation_engine import generate_report
    report = generate_report(["Type 2 Diabetes", "Stress"], is_adult=True)
    assert "YogAlign" in report and "Type 2 Diabetes" in report and "https://" in report
    assert "DISCLAIMER" in report
test("report generation with clickable URLs & disclaimer", t_report)


print()

# --- Posture feedback & symmetry ---
print("=== POSTURE FEEDBACK ===")


def t_poses():
    from modules.posture_feedback import get_pose_names
    p = get_pose_names()
    assert len(p) == 4
    for name in ("Mountain Pose", "Tree Pose", "Warrior II Pose", "Chair Pose"):
        assert name in p
test("4 poses defined", t_poses)


def t_pose_info():
    from modules.posture_feedback import get_pose_info
    info = get_pose_info("Tree Pose")
    assert info is not None
    assert info["sanskrit"] == "Vrikshasana"
    assert len(info["rules"]) > 0 and len(info["instructions"]) > 0 and info.get("precautions")
test("pose info completeness", t_pose_info)


def t_tree_bilateral():
    from modules.posture_feedback import evaluate_pose
    # Left standing, right bent
    r1 = evaluate_pose("Tree Pose", {
        "left_knee": 175, "right_knee": 60, "left_hip": 175, "right_hip": 135,
        "torso_lean": 4, "hip_tilt": 3,
    })
    # Right standing, left bent (mirrored / opposite side)
    r2 = evaluate_pose("Tree Pose", {
        "left_knee": 60, "right_knee": 175, "left_hip": 135, "right_hip": 175,
        "torso_lean": 4, "hip_tilt": 3,
    })
    assert r1["score"] == 100 and r2["score"] == 100
test("Tree Pose bilateral symmetry (either leg standing)", t_tree_bilateral)


def t_warrior2_bilateral():
    from modules.posture_feedback import evaluate_pose
    base = {
        "left_elbow": 172, "right_elbow": 174,
        "left_shoulder": 92, "right_shoulder": 95, "torso_lean": 8,
    }
    r_right = evaluate_pose("Warrior II Pose", {**base, "left_knee": 172, "right_knee": 98})
    r_left = evaluate_pose("Warrior II Pose", {**base, "left_knee": 98, "right_knee": 172})
    assert r_right["score"] == 100 and r_left["score"] == 100
test("Warrior II Pose bilateral symmetry (either lunge side)", t_warrior2_bilateral)


def t_chair_calibrated():
    from modules.posture_feedback import evaluate_pose
    r = evaluate_pose("Chair Pose", {
        "left_knee": 96, "right_knee": 99, "left_hip": 92, "right_hip": 95,
        "left_shoulder": 165, "right_shoulder": 163, "torso_lean": 28,
    })
    assert r["score"] == 100
test("Chair Pose calibrated CSV squat angles pass", t_chair_calibrated)


def t_visibility_gate_and_hysteresis():
    from modules.posture_feedback import PoseStabilityFilter, evaluate_pose
    r_bad = evaluate_pose("Tree Pose", {"left_knee": 175, "right_knee": 60}, visibility_ok=False, quality_issues=["Move back"])
    assert r_bad["enough_data"] is False and r_bad["score"] == 0
    flt = PoseStabilityFilter(window_size=4, confirm_frames=3)
    good = evaluate_pose("Mountain Pose", {
        "left_knee": 176, "right_knee": 178, "left_shoulder": 15, "right_shoulder": 18,
        "left_hip": 172, "right_hip": 174, "torso_lean": 4, "hip_tilt": 3,
    })
    s1 = flt.stabilize("Mountain Pose", good)
    assert s1["score"] == 100
    # 1 noisy frame should not flip status immediately (hysteresis confirm_frames=3)
    noisy = evaluate_pose("Mountain Pose", {
        "left_knee": 160, "right_knee": 178, "left_shoulder": 15, "right_shoulder": 18,
        "left_hip": 172, "right_hip": 174, "torso_lean": 4, "hip_tilt": 3,
    })
    s2 = flt.stabilize("Mountain Pose", noisy)
    lk_detail = [d for d in s2["details"] if d["angle_name"] == "left_knee"][0]
    assert lk_detail["status"] == "Good", "Single noisy frame should be damped by hysteresis"
test("visibility gating & PoseStabilityFilter hysteresis", t_visibility_gate_and_hysteresis)


def t_eval_empty():
    from modules.posture_feedback import evaluate_pose
    r = evaluate_pose("Tree Pose", {})
    assert r["score"] == 0 and r["enough_data"] is False
test("evaluate empty angles", t_eval_empty)


def t_eval_unknown():
    from modules.posture_feedback import evaluate_pose
    r = evaluate_pose("NonExistent Pose", {"left_knee": 170})
    assert r["score"] == 0 and "Unknown" in r["feedback"][0]
test("evaluate unknown pose", t_eval_unknown)


def t_all_poses_valid():
    from modules.posture_feedback import YOGA_POSES
    for name, pose in YOGA_POSES.items():
        for req in ("name", "sanskrit", "rules", "instructions", "precautions", "key_landmarks"):
            assert req in pose, f"{name} missing '{req}'"
        for rule in pose["rules"]:
            assert len(rule) == 5, f"{name} rule has wrong length: {rule}"
test("all pose definitions valid", t_all_poses_valid)


print()

# --- Summary ---
print("=" * 50)
total = passed + failed
print(f"Results: {passed}/{total} passed, {failed}/{total} failed")
if failed == 0:
    print("ALL TESTS PASSED ✓")
else:
    print(f"WARNING: {failed} test(s) failed")
    sys.exit(1)
