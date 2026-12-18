"""
Posture feedback module for YogAlign.
Defines pose-specific, bilateral alignment rules calibrated against the supplied
posture CSV datasets (`yoga_angles_5poses.csv`, `yoga_angles_8poses.csv`, and
`posture_reference_cues.csv`), plus multi-frame hysteresis to prevent flicker.

IMPORTANT DISCLAIMER:
These rules are educational approximations for a college project demonstration.
They are NOT medically validated thresholds and should NOT be treated as
professional yoga instruction or medical diagnosis.
"""

from __future__ import annotations

from collections import deque

# ─── Pose definitions ────────────────────────────────────────────────────────
# Each rule tuple: (feature_key, min_angle, max_angle, good_msg, adjust_msg)
YOGA_POSES = {
    "Mountain Pose": {
        "name": "Mountain Pose",
        "sanskrit": "Tadasana",
        "emoji": "🏔️",
        "description": "A foundational standing pose that promotes body awareness, balance and upright posture.",
        "instructions": [
            "Stand with your feet together or hip-width apart.",
            "Distribute your weight evenly across both feet.",
            "Keep your legs straight but not locked.",
            "Relax your shoulders down and back.",
            "Let your arms hang naturally at your sides, palms facing forward.",
            "Keep your chin level and gaze forward.",
            "Hold for 30–60 seconds while breathing steadily.",
        ],
        "relevant_angles": [
            "left_knee", "right_knee", "left_shoulder", "right_shoulder",
            "left_hip", "right_hip", "torso_lean", "hip_tilt",
        ],
        "rules": [
            ("left_knee", 165, 180, "Left leg alignment looks good.", "Try to straighten your left leg a bit more."),
            ("right_knee", 165, 180, "Right leg alignment looks good.", "Try to straighten your right leg a bit more."),
            ("left_shoulder", 0, 40, "Left arm resting naturally.", "Relax your left arm down by your side."),
            ("right_shoulder", 0, 40, "Right arm resting naturally.", "Relax your right arm down by your side."),
            ("left_hip", 160, 180, "Left hip alignment looks consistent.", "Try to stand up straighter through your left hip."),
            ("right_hip", 160, 180, "Right hip alignment looks consistent.", "Try to stand up straighter through your right hip."),
            ("torso_lean", 0, 15, "Torso looks upright and balanced.", "Stand tall — avoid leaning forward or sideways."),
            ("hip_tilt", 0, 25, "Hips look level.", "Keep your hips level without shifting weight to one side."),
        ],
        "key_landmarks": [
            "LEFT_SHOULDER", "RIGHT_SHOULDER", "LEFT_HIP", "RIGHT_HIP",
            "LEFT_KNEE", "RIGHT_KNEE", "LEFT_ANKLE", "RIGHT_ANKLE",
        ],
        "calibration_basis": (
            "Calibrated from CSV `mountain` samples (knees 176.3–180°, shoulders 5.3–25.2°, "
            "hips 161.1–180°, torso lean 1.0–12.6°) and `General posture check` standing alignment (175–180°)."
        ),
        "precautions": "If you feel dizzy or unbalanced, stand near a wall for support. Avoid locking your knees.",
    },

    "Tree Pose": {
        "name": "Tree Pose",
        "sanskrit": "Vrikshasana",
        "emoji": "🌳",
        "description": "A one-legged balancing pose that helps develop balance, focus and leg strength.",
        "instructions": [
            "Start in Mountain Pose.",
            "Shift your weight onto your standing foot.",
            "Place your raised foot on your inner calf or thigh (avoid placing it on the knee).",
            "Bring your hands to prayer position at your chest, or raise them overhead.",
            "Focus your gaze on a fixed point in front of you.",
            "Hold for 20–30 seconds, then switch sides.",
        ],
        "relevant_angles": [
            "standing_knee", "bent_knee", "knee_diff", "standing_hip",
            "torso_lean", "hip_tilt",
        ],
        "rules": [
            ("standing_knee", 145, 180, "Standing leg looks steady and extended.", "Try to straighten your standing leg more."),
            ("bent_knee", 15, 125, "Raised/bent knee angle looks appropriate.", "Bend your raised knee more and place the foot comfortably on your calf or thigh."),
            ("knee_diff", 25, 180, "Clear separation between standing and raised leg.", "Lift your foot higher off the ground to form the tree leg shape."),
            ("standing_hip", 145, 180, "Standing hip alignment looks upright.", "Engage your standing hip rather than sinking to one side."),
            ("torso_lean", 0, 16, "Torso looks upright and centered.", "Keep your torso upright — avoid leaning sideways."),
            ("hip_tilt", 0, 25, "Hips look fairly level.", "Try to keep your hips level."),
        ],
        "key_landmarks": [
            "LEFT_SHOULDER", "RIGHT_SHOULDER", "LEFT_HIP", "RIGHT_HIP",
            "LEFT_KNEE", "RIGHT_KNEE", "LEFT_ANKLE", "RIGHT_ANKLE",
        ],
        "calibration_basis": (
            "Bilateral standing/bent-leg rules (supports either left or right standing leg and mirrored webcams) "
            "calibrated from visibility-valid CSV `tree` records (torso lean 0–14.4°, standing hip 146.5–180°)."
        ),
        "precautions": "Use a wall for support if needed. Never place your foot directly on the knee of your standing leg. Stop if you feel pain.",
    },

    "Warrior II Pose": {
        "name": "Warrior II Pose",
        "sanskrit": "Virabhadrasana II",
        "emoji": "⚔️",
        "description": "A standing pose that strengthens legs and core while opening the hips and chest.",
        "instructions": [
            "Stand with your feet wide apart (about 3–4 feet).",
            "Turn your front foot out 90° and your back foot in slightly.",
            "Bend your front knee toward 90° (or as far as comfortable), keeping it over your ankle.",
            "Extend both arms out to the sides at shoulder height, palms down.",
            "Turn your head to look over your front hand.",
            "Hold for 20–30 seconds, then switch sides.",
        ],
        "relevant_angles": [
            "front_knee", "back_knee", "left_elbow", "right_elbow",
            "left_shoulder", "right_shoulder", "torso_lean",
        ],
        "rules": [
            ("front_knee", 75, 140, "Front knee bend looks appropriate.", "Try to bend your front knee deeper toward 90°."),
            ("back_knee", 145, 180, "Back leg looks well extended.", "Try to keep your back leg straighter."),
            ("left_elbow", 140, 180, "Left arm is nicely extended.", "Try to straighten your left arm more."),
            ("right_elbow", 140, 180, "Right arm is nicely extended.", "Try to straighten your right arm more."),
            ("left_shoulder", 55, 135, "Left arm is near shoulder height.", "Raise or lower your left arm toward shoulder level."),
            ("right_shoulder", 55, 135, "Right arm is near shoulder height.", "Raise or lower your right arm toward shoulder level."),
            ("torso_lean", 0, 25, "Torso looks centered between your hips.", "Keep your torso upright over your pelvis — avoid leaning forward."),
        ],
        "key_landmarks": [
            "LEFT_SHOULDER", "RIGHT_SHOULDER", "LEFT_ELBOW", "RIGHT_ELBOW",
            "LEFT_WRIST", "RIGHT_WRIST", "LEFT_HIP", "RIGHT_HIP",
            "LEFT_KNEE", "RIGHT_KNEE", "LEFT_ANKLE", "RIGHT_ANKLE",
        ],
        "calibration_basis": (
            "Bilateral front/back-leg rules (supports facing either direction) calibrated from visibility-valid CSV "
            "`warrior2` records (P10–P90: front knee 85.9–140.4°, back knee 142.3–180°, elbows 154.7–180°, torso lean ≤ 29.1°)."
        ),
        "precautions": "Do not let your bent knee extend past your ankle. If you have knee or hip issues, reduce the depth of the lunge.",
    },

    "Chair Pose": {
        "name": "Chair Pose",
        "sanskrit": "Utkatasana",
        "emoji": "🪑",
        "description": "A standing squat-like pose that strengthens the legs, core and back.",
        "instructions": [
            "Stand with feet together or hip-width apart.",
            "Bend your knees and lower your hips as if sitting in a chair.",
            "Keep your knees behind your toes if possible.",
            "Raise your arms overhead, keeping your shoulders relaxed.",
            "Keep your spine as upright as comfortable.",
            "Hold for 15–30 seconds.",
        ],
        "relevant_angles": [
            "left_knee", "right_knee", "left_hip", "right_hip",
            "left_shoulder", "right_shoulder", "torso_lean",
        ],
        "rules": [
            ("left_knee", 85, 145, "Left knee bend looks appropriate.", "Bend your knees comfortably as if sitting into a chair."),
            ("right_knee", 85, 145, "Right knee bend looks appropriate.", "Bend your knees comfortably as if sitting into a chair."),
            ("left_hip", 80, 145, "Left hip flexion looks consistent.", "Lower your hips gently while keeping your chest lifted."),
            ("right_hip", 80, 145, "Right hip flexion looks consistent.", "Lower your hips gently while keeping your chest lifted."),
            ("left_shoulder", 140, 180, "Left arm is raised well overhead.", "Try to raise your left arm higher overhead."),
            ("right_shoulder", 140, 180, "Right arm is raised well overhead.", "Try to raise your right arm higher overhead."),
            ("torso_lean", 10, 40, "Natural forward torso lean for Chair Pose.", "Keep your torso angled cleanly with chest lifted (avoid rounding)."),
        ],
        "key_landmarks": [
            "LEFT_SHOULDER", "RIGHT_SHOULDER", "LEFT_HIP", "RIGHT_HIP",
            "LEFT_KNEE", "RIGHT_KNEE", "LEFT_ANKLE", "RIGHT_ANKLE",
        ],
        "calibration_basis": (
            "Calibrated from CSV `chair` samples (knees 93.2–109.9°, hips 86.0–108.2°, shoulders 158.3–180°, "
            "torso lean 22.2–33.8°) and `Wall sit` reference range (knees/hips 85–100°)."
        ),
        "precautions": "Avoid this pose if you have knee injuries. Keep your weight in your heels. Do not let knees extend far past toes.",
    },
}


def get_pose_names() -> list[str]:
    """Return list of available pose names."""
    return list(YOGA_POSES.keys())


def get_pose_info(pose_name: str):
    """Return the full pose definition dict, or None if not found."""
    return YOGA_POSES.get(pose_name)


def enrich_bilateral_angles(detected_angles: dict[str, float]) -> dict[str, float]:
    """
    Derive bilateral (left/right-invariant) alignment features from raw joint angles
    when not already supplied directly (e.g., by manual slider mode).
    """
    features = dict(detected_angles or {})

    if "left_knee" in features and "right_knee" in features:
        lk, rk = float(features["left_knee"]), float(features["right_knee"])
        features.setdefault("standing_knee", round(max(lk, rk), 1))
        features.setdefault("bent_knee", round(min(lk, rk), 1))
        features.setdefault("knee_diff", round(abs(lk - rk), 1))
        features.setdefault("front_knee", round(min(lk, rk), 1))
        features.setdefault("back_knee", round(max(lk, rk), 1))

    if "left_hip" in features and "right_hip" in features:
        lh, rh = float(features["left_hip"]), float(features["right_hip"])
        features.setdefault("standing_hip", round(max(lh, rh), 1))

    return features


def evaluate_pose(
    pose_name: str,
    detected_angles: dict[str, float],
    visibility_ok: bool = True,
    quality_issues: list[str] | None = None,
) -> dict:
    """
    Evaluate the user's posture against pose-specific alignment rules.

    If `visibility_ok` is False or insufficient joints are detected, refuses to
    generate misleading posture feedback and returns camera-placement guidance.
    """
    pose = YOGA_POSES.get(pose_name)
    if pose is None:
        return {
            "score": 0,
            "total_rules": 0,
            "passed_rules": 0,
            "evaluated_rules": 0,
            "feedback": ["Unknown pose selected."],
            "details": [],
            "enough_data": False,
            "status_label": "Unknown pose",
        }

    if not visibility_ok:
        msgs = [f"📷 {msg}" for msg in (quality_issues or ["Please adjust your position so your full body is visible."])]
        return {
            "score": 0,
            "total_rules": len(pose["rules"]),
            "passed_rules": 0,
            "evaluated_rules": 0,
            "feedback": msgs,
            "details": [],
            "enough_data": False,
            "status_label": "Unable to assess reliably",
        }

    features = enrich_bilateral_angles(detected_angles)
    rules = pose["rules"]
    details = []
    feedback = []
    passed = 0
    evaluated = 0

    for angle_name, min_ang, max_ang, good_msg, adjust_msg in rules:
        if angle_name in features:
            angle_val = round(float(features[angle_name]), 1)
            is_good = min_ang <= angle_val <= max_ang
            if is_good:
                passed += 1
                feedback.append(f"✅ {good_msg}")
            else:
                feedback.append(f"⚠️ {adjust_msg}")
            details.append({
                "angle_name": angle_name,
                "measured": angle_val,
                "range": f"{min_ang}°–{max_ang}°",
                "status": "Good" if is_good else "Adjust",
                "message": good_msg if is_good else adjust_msg,
            })
            evaluated += 1

    enough_data = evaluated >= max(2, len(rules) // 2)

    if not enough_data:
        msgs = [f"📷 {msg}" for msg in (quality_issues or [])]
        if not msgs:
            msgs = ["📷 Please adjust your position so your full body is visible to the camera."]
        return {
            "score": 0,
            "total_rules": len(rules),
            "passed_rules": 0,
            "evaluated_rules": evaluated,
            "feedback": msgs,
            "details": [],
            "enough_data": False,
            "status_label": "Unable to assess reliably",
        }

    score = round(100 * passed / evaluated) if evaluated > 0 else 0
    if score >= 80:
        status_label = "Alignment looks consistent"
    elif score >= 55:
        status_label = "Minor adjustments suggested"
    else:
        status_label = "Adjust posture alignment"

    # Surface non-blocking lighting/blur advisories if present
    if quality_issues:
        for issue in quality_issues:
            if f"💡 {issue}" not in feedback and issue not in " ".join(feedback):
                feedback.append(f"💡 {issue}")

    return {
        "score": score,
        "total_rules": len(rules),
        "passed_rules": passed,
        "evaluated_rules": evaluated,
        "feedback": feedback,
        "details": details,
        "enough_data": True,
        "status_label": status_label,
    }


class PoseStabilityFilter:
    """
    Temporal hysteresis & score stabilizer for live posture evaluation.
    Smooths scores over a short frame window and requires consistent status
    frames before switching 'Good' <-> 'Adjust' for individual joints, while
    immediately clearing when visibility drops out.
    """

    def __init__(self, window_size: int = 4, confirm_frames: int = 3):
        self.window_size = max(2, int(window_size))
        self.confirm_frames = max(1, int(confirm_frames))
        self._scores: deque[int] = deque(maxlen=self.window_size)
        self._stable_status: dict[str, str] = {}
        self._pending_counts: dict[str, tuple[str, int]] = {}
        self._pose_name: str | None = None

    def reset(self) -> None:
        self._scores.clear()
        self._stable_status.clear()
        self._pending_counts.clear()

    def stabilize(self, pose_name: str, eval_result: dict) -> dict:
        if pose_name != self._pose_name:
            self.reset()
            self._pose_name = pose_name

        if not eval_result.get("enough_data"):
            self.reset()
            return eval_result

        self._scores.append(int(eval_result["score"]))
        smoothed_score = round(sum(self._scores) / len(self._scores))

        stabilized_details = []
        stabilized_feedback = []
        rules_map = {r[0]: (r[3], r[4]) for r in YOGA_POSES[pose_name]["rules"]}

        for d in eval_result.get("details", []):
            key = d["angle_name"]
            raw_status = d["status"]
            prev_status = self._stable_status.get(key)

            if prev_status is None or raw_status == prev_status:
                self._stable_status[key] = raw_status
                self._pending_counts.pop(key, None)
                final_status = raw_status
            else:
                pend_status, count = self._pending_counts.get(key, (raw_status, 0))
                count = (count + 1) if pend_status == raw_status else 1
                if count >= self.confirm_frames:
                    self._stable_status[key] = raw_status
                    self._pending_counts.pop(key, None)
                    final_status = raw_status
                else:
                    self._pending_counts[key] = (raw_status, count)
                    final_status = prev_status

            good_msg, adj_msg = rules_map.get(key, (d["message"], d["message"]))
            msg = good_msg if final_status == "Good" else adj_msg
            stabilized_feedback.append(f"{'✅' if final_status == 'Good' else '⚠️'} {msg}")
            stabilized_details.append({**d, "status": final_status, "message": msg})

        # Keep any non-blocking quality advisories at the end
        for fb in eval_result.get("feedback", []):
            if fb.startswith("💡"):
                stabilized_feedback.append(fb)

        passed_stable = sum(1 for d in stabilized_details if d["status"] == "Good")
        return {
            **eval_result,
            "score": smoothed_score,
            "passed_rules": passed_stable,
            "details": stabilized_details,
            "feedback": stabilized_feedback,
        }
