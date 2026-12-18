"""
Pose detection module for YogAlign.
Wraps MediaPipe pose estimation with:
  - Support for both Legacy solutions API (mp.solutions.pose) and Tasks API (mp.tasks.vision.PoseLandmarker)
  - RunningMode.VIDEO temporal pose tracking (with static_image_mode fallback)
  - Preferred pose_landmarker_full.task model (falling back to lite)
  - Pixel-scaled 2D joint-angle extraction (8 limb joints + torso_lean + hip_tilt)
  - Frame quality & landmark visibility diagnostics (brightness, blur, framing, occlusion)
  - Multi-frame EMA angle smoothing with stale-frame reset
"""

from __future__ import annotations

import os
import threading
import time
import cv2
import numpy as np

from modules.angle_calculation import (
    TemporalAngleSmoother,
    calculate_angle,
    calculate_hip_tilt,
    calculate_torso_lean,
)

# ── Detect which MediaPipe API is available ──────────────────────────────────
MEDIAPIPE_AVAILABLE = False
MEDIAPIPE_API = None  # "solutions" or "tasks"
LM = None

_mp_draw = None
_pose_connections = None

try:
    import mediapipe as mp

    if hasattr(mp, "solutions") and hasattr(mp.solutions, "pose"):
        MEDIAPIPE_API = "solutions"
        MEDIAPIPE_AVAILABLE = True
        LM = mp.solutions.pose.PoseLandmark
        _mp_draw = mp.solutions.drawing_utils
        _pose_connections = mp.solutions.pose.POSE_CONNECTIONS
        print("[YogAlign] Using MediaPipe solutions API (legacy)")
    elif hasattr(mp, "tasks") and hasattr(mp.tasks, "vision"):
        vision = mp.tasks.vision
        if hasattr(vision, "PoseLandmarker"):
            MEDIAPIPE_API = "tasks"
            MEDIAPIPE_AVAILABLE = True
            LM = vision.PoseLandmark
            if hasattr(vision, "drawing_utils"):
                _mp_draw = vision.drawing_utils
            if hasattr(vision, "PoseLandmarksConnections"):
                _pose_connections = vision.PoseLandmarksConnections.POSE_LANDMARKS
            print("[YogAlign] Using MediaPipe Tasks API (new)")
        else:
            print("[YogAlign] MediaPipe installed but PoseLandmarker not found")
    else:
        print("[YogAlign] MediaPipe installed but no compatible pose API found")
except ImportError:
    print("[YogAlign] MediaPipe not installed")
except Exception as e:
    print(f"[YogAlign] MediaPipe error: {e}")


# ── Landmark triples for joint angle calculation ─────────────────────────────
ANGLE_TRIPLES = {
    "left_shoulder": ("LEFT_ELBOW", "LEFT_SHOULDER", "LEFT_HIP"),
    "right_shoulder": ("RIGHT_ELBOW", "RIGHT_SHOULDER", "RIGHT_HIP"),
    "left_elbow": ("LEFT_SHOULDER", "LEFT_ELBOW", "LEFT_WRIST"),
    "right_elbow": ("RIGHT_SHOULDER", "RIGHT_ELBOW", "RIGHT_WRIST"),
    "left_hip": ("LEFT_SHOULDER", "LEFT_HIP", "LEFT_KNEE"),
    "right_hip": ("RIGHT_SHOULDER", "RIGHT_HIP", "RIGHT_KNEE"),
    "left_knee": ("LEFT_HIP", "LEFT_KNEE", "LEFT_ANKLE"),
    "right_knee": ("RIGHT_HIP", "RIGHT_KNEE", "RIGHT_ANKLE"),
}

DEFAULT_REQUIRED_LANDMARKS = [
    "LEFT_SHOULDER", "RIGHT_SHOULDER",
    "LEFT_HIP", "RIGHT_HIP",
    "LEFT_KNEE", "RIGHT_KNEE",
    "LEFT_ANKLE", "RIGHT_ANKLE",
]


def _get_landmark_index(name: str):
    """Get landmark index by name string, compatible with both MediaPipe APIs."""
    if LM is None:
        return None
    val = getattr(LM, name, None)
    if val is None:
        return None
    return val.value if hasattr(val, "value") else int(val)


def _lm_visibility(lm) -> float:
    """Safely extract landmark visibility without masking 0.0 as 1.0."""
    vis = getattr(lm, "visibility", None)
    return 1.0 if vis is None else float(vis)


def _lm_presence(lm) -> float:
    """Safely extract landmark presence when provided by Tasks API."""
    pres = getattr(lm, "presence", None)
    return 1.0 if pres is None else float(pres)


def _is_lm_reliable(lm, min_visibility: float = 0.5) -> bool:
    """Check both visibility and presence against minimum threshold."""
    return _lm_visibility(lm) >= min_visibility and _lm_presence(lm) >= min_visibility


def _find_model_path() -> str | None:
    """Find the best available MediaPipe pose landmarker model file (full preferred)."""
    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(project_dir, "assets", "models", "pose_landmarker_full.task"),
        os.path.join(project_dir, "assets", "models", "pose_landmarker_lite.task"),
        os.path.join(project_dir, "assets", "models", "pose_landmarker_heavy.task"),
        os.path.join(project_dir, "pose_landmarker_full.task"),
        os.path.join(project_dir, "pose_landmarker_lite.task"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def extract_angles(landmarks, angle_names=None, min_visibility: float = 0.5, frame_size=None) -> dict[str, float]:
    """
    Extract pixel-scaled 2D joint angles plus torso_lean and hip_tilt from landmarks.

    Args:
        landmarks: sequence of MediaPipe landmark objects.
        angle_names: optional subset of limb angle keys to compute.
        min_visibility: minimum visibility/presence threshold.
        frame_size: (width, height) of the frame to eliminate aspect-ratio distortion.

    Returns:
        dict of {angle_name: degrees}.
    """
    if not MEDIAPIPE_AVAILABLE or landmarks is None:
        return {}

    if angle_names is None:
        angle_names = list(ANGLE_TRIPLES.keys())

    angles: dict[str, float] = {}
    for name in angle_names:
        if name not in ANGLE_TRIPLES:
            continue
        a_name, b_name, c_name = ANGLE_TRIPLES[name]
        a_idx = _get_landmark_index(a_name)
        b_idx = _get_landmark_index(b_name)
        c_idx = _get_landmark_index(c_name)

        if a_idx is None or b_idx is None or c_idx is None:
            continue
        if max(a_idx, b_idx, c_idx) >= len(landmarks):
            continue

        pts = [landmarks[a_idx], landmarks[b_idx], landmarks[c_idx]]
        if all(_is_lm_reliable(p, min_visibility) for p in pts):
            angles[name] = calculate_angle(pts[0], pts[1], pts[2], frame_size=frame_size)

    # Torso lean & hip tilt (used for uprightness and hip-level evaluation)
    ls_i = _get_landmark_index("LEFT_SHOULDER")
    rs_i = _get_landmark_index("RIGHT_SHOULDER")
    lh_i = _get_landmark_index("LEFT_HIP")
    rh_i = _get_landmark_index("RIGHT_HIP")

    if all(i is not None and i < len(landmarks) for i in (ls_i, rs_i, lh_i, rh_i)):
        ls, rs, lh, rh = landmarks[ls_i], landmarks[rs_i], landmarks[lh_i], landmarks[rh_i]
        if all(_is_lm_reliable(p, min_visibility) for p in (ls, rs, lh, rh)):
            angles["torso_lean"] = calculate_torso_lean(ls, rs, lh, rh, frame_size=frame_size)
        if _is_lm_reliable(lh, min_visibility) and _is_lm_reliable(rh, min_visibility):
            angles["hip_tilt"] = calculate_hip_tilt(lh, rh, frame_size=frame_size)

    return angles


def check_landmarks_visible(landmarks, landmark_names, min_visibility: float = 0.5):
    """Check if specific landmarks meet minimum visibility & presence thresholds."""
    if not MEDIAPIPE_AVAILABLE or landmarks is None:
        return False, {}

    details = {}
    for name in landmark_names:
        idx = _get_landmark_index(name)
        if idx is None or idx >= len(landmarks):
            details[name] = 0.0
            continue
        lm = landmarks[idx]
        details[name] = min(_lm_visibility(lm), _lm_presence(lm))

    all_visible = all(v >= min_visibility for v in details.values())
    return all_visible, details


def assess_frame_quality(
    frame_bgr: np.ndarray,
    landmarks=None,
    required_landmarks: list[str] | None = None,
    min_visibility: float = 0.5,
) -> dict:
    """
    Evaluate camera frame quality and body visibility so the app distinguishes
    poor camera view / lighting from an incorrect yoga posture.
    """
    issues: list[str] = []
    brightness = 0.0
    blur_score = 0.0

    if frame_bgr is not None and frame_bgr.size > 0:
        # Downscale for fast brightness + blur estimation on CPU
        small = cv2.resize(frame_bgr, (160, 120), interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        brightness = float(np.mean(gray))
        blur_score = float(cv2.Laplacian(gray, cv2.CV_64F).var())

        if brightness < 40.0:
            issues.append("Improve the lighting — camera feed looks too dim.")
        elif brightness > 238.0:
            issues.append("Reduce harsh backlight — camera feed is overexposed.")

        if blur_score < 18.0:
            issues.append("Camera feed looks blurry — hold steady or clean the lens.")

    if landmarks is None:
        issues.append("No person detected — step into the camera frame so your full body is visible.")
        return {
            "ok": False,
            "issues": issues,
            "missing_landmarks": list(required_landmarks or DEFAULT_REQUIRED_LANDMARKS),
            "brightness": round(brightness, 1),
            "blur_score": round(blur_score, 1),
        }

    req = required_landmarks or DEFAULT_REQUIRED_LANDMARKS
    all_vis, vis_map = check_landmarks_visible(landmarks, req, min_visibility=min_visibility)
    missing = [name for name, score in vis_map.items() if score < min_visibility]

    # Check framing bounds and body scale on visible required landmarks
    xs, ys = [], []
    clipped = False
    for name in req:
        idx = _get_landmark_index(name)
        if idx is None or idx >= len(landmarks):
            continue
        lm = landmarks[idx]
        if _is_lm_reliable(lm, min_visibility):
            xs.append(float(lm.x))
            ys.append(float(lm.y))
            if lm.x < 0.02 or lm.x > 0.98 or lm.y < 0.02 or lm.y > 0.98:
                clipped = True

    if clipped:
        issues.append("Keep your full body inside the camera frame.")

    if ys and (max(ys) - min(ys)) < 0.22:
        issues.append("You appear too far from the camera — move slightly closer.")

    if missing:
        lower_missing = any(k in m for m in missing for k in ("KNEE", "ANKLE"))
        upper_missing = any(k in m for m in missing for k in ("SHOULDER", "ELBOW", "WRIST"))
        if lower_missing:
            issues.append("Move slightly backward so your full body (including knees and ankles) is visible.")
        elif upper_missing:
            issues.append("Keep your arms and shoulders clearly inside the camera frame.")
        else:
            issues.append("Required body landmarks are not clearly visible.")

    # Evaluation can only run reliably when required landmarks are visible (brightness/blur warnings remain advisory unless detection failed)
    pose_reliable = all_vis and not clipped

    return {
        "ok": pose_reliable,
        "issues": issues,
        "missing_landmarks": missing,
        "visibility_map": vis_map,
        "brightness": round(brightness, 1),
        "blur_score": round(blur_score, 1),
    }


class PoseDetector:
    """
    Thread-safe pose detector supporting MediaPipe Tasks VIDEO tracking mode
    (or legacy solutions API) with pixel-scaled angles, visibility gating, and
    multi-frame EMA angle smoothing.
    """

    def __init__(
        self,
        model_complexity: int = 1,
        min_detection_confidence: float = 0.6,
        min_tracking_confidence: float = 0.6,
        min_visibility: float = 0.5,
        static_image_mode: bool = False,
        smooth_alpha: float = 0.45,
    ):
        if not MEDIAPIPE_AVAILABLE:
            raise RuntimeError(
                "MediaPipe is not available. Install with: pip install mediapipe>=0.10.14"
            )

        self._lock = threading.Lock()
        self._angles: dict[str, float] = {}
        self._landmarks_visible = False
        self._quality_report: dict = {"ok": False, "issues": ["Waiting for camera frames."]}
        self._selected_pose = "Mountain Pose"
        self._required_landmarks = list(DEFAULT_REQUIRED_LANDMARKS)
        self._min_visibility = float(min_visibility)
        self._smoother = TemporalAngleSmoother(alpha=smooth_alpha, max_jump_deg=45.0, max_stale_frames=5)
        self._last_ts_ms = 0

        self._api = MEDIAPIPE_API
        self._static_image_mode = bool(static_image_mode)
        self._pose = None
        self._landmarker = None
        self._model_path = None

        if self._api == "solutions":
            self._pose = mp.solutions.pose.Pose(
                static_image_mode=static_image_mode,
                model_complexity=model_complexity,
                smooth_landmarks=not static_image_mode,
                min_detection_confidence=min_detection_confidence,
                min_tracking_confidence=min_tracking_confidence,
            )
        elif self._api == "tasks":
            model_path = _find_model_path()
            if model_path is None:
                raise RuntimeError(
                    "Pose landmarker model file not found. Run `python download_model.py` "
                    "to download pose_landmarker_full.task into assets/models/."
                )
            self._model_path = model_path
            running_mode = (
                mp.tasks.vision.RunningMode.IMAGE
                if static_image_mode
                else mp.tasks.vision.RunningMode.VIDEO
            )
            base_options = mp.tasks.BaseOptions(model_asset_path=model_path)
            options = mp.tasks.vision.PoseLandmarkerOptions(
                base_options=base_options,
                running_mode=running_mode,
                num_poses=1,
                min_pose_detection_confidence=min_detection_confidence,
                min_pose_presence_confidence=min_detection_confidence,
                min_tracking_confidence=min_tracking_confidence,
            )
            self._landmarker = mp.tasks.vision.PoseLandmarker.create_from_options(options)

        # BGR colors matching dark obsidian + neon lime (#C6FF00 -> BGR 0,255,198) + sage (#9DB89A -> BGR 154,184,157)
        self._dot_color = (0, 255, 198)
        self._line_color = (154, 184, 157)
        self._warn_color = (68, 191, 251)

    def set_pose(self, pose_name: str, required_landmarks: list[str] | None = None) -> None:
        with self._lock:
            if pose_name != self._selected_pose:
                self._smoother.reset()
            self._selected_pose = pose_name
            if required_landmarks is not None:
                self._required_landmarks = list(required_landmarks)

    def get_selected_pose(self) -> str:
        with self._lock:
            return self._selected_pose

    def process_frame(self, frame_bgr: np.ndarray, mirror: bool = True):
        """
        Process a BGR video frame: detect pose, check frame/landmark reliability,
        draw landmarks, and compute smoothed pixel-scaled angles.

        Returns:
            (processed_frame_bgr, smoothed_angles_dict, pose_reliable_bool)
        """
        if mirror:
            frame_bgr = cv2.flip(frame_bgr, 1)

        h, w = frame_bgr.shape[:2]
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        landmarks = None

        with self._lock:
            req_landmarks = list(self._required_landmarks)

        if self._api == "solutions" and self._pose:
            results = self._pose.process(rgb)
            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark
                _mp_draw.draw_landmarks(
                    frame_bgr,
                    results.pose_landmarks,
                    _pose_connections,
                    _mp_draw.DrawingSpec(color=self._dot_color, thickness=3, circle_radius=3),
                    _mp_draw.DrawingSpec(color=self._line_color, thickness=2),
                )

        elif self._api == "tasks" and self._landmarker:
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            if self._static_image_mode:
                results = self._landmarker.detect(mp_image)
            else:
                now_ms = int(time.monotonic() * 1000)
                ts_ms = max(self._last_ts_ms + 1, now_ms)
                self._last_ts_ms = ts_ms
                results = self._landmarker.detect_for_video(mp_image, ts_ms)

            if results.pose_landmarks and len(results.pose_landmarks) > 0:
                landmarks = results.pose_landmarks[0]
                self._draw_landmarks_tasks(frame_bgr, landmarks)

        quality = assess_frame_quality(
            frame_bgr,
            landmarks=landmarks,
            required_landmarks=req_landmarks,
            min_visibility=self._min_visibility,
        )

        raw_angles = {}
        if landmarks is not None:
            raw_angles = extract_angles(
                landmarks,
                min_visibility=self._min_visibility,
                frame_size=(w, h),
            )

        pose_reliable = bool(quality["ok"] and len(raw_angles) >= 4)
        smoothed_angles = self._smoother.update(raw_angles, reliable=pose_reliable)

        if pose_reliable and smoothed_angles and landmarks is not None:
            for name, angle_val in smoothed_angles.items():
                if name not in ANGLE_TRIPLES:
                    continue
                _, joint_name, _ = ANGLE_TRIPLES[name]
                j_idx = _get_landmark_index(joint_name)
                if j_idx is not None and j_idx < len(landmarks):
                    lm = landmarks[j_idx]
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    cv2.putText(
                        frame_bgr,
                        f"{round(angle_val)}",
                        (cx + 8, cy - 8),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.48,
                        self._dot_color,
                        1,
                        cv2.LINE_AA,
                    )

        with self._lock:
            self._angles = smoothed_angles if pose_reliable else {}
            self._landmarks_visible = pose_reliable
            self._quality_report = quality

        return frame_bgr, (smoothed_angles if pose_reliable else {}), pose_reliable

    def _draw_landmarks_tasks(self, frame_bgr: np.ndarray, landmarks) -> None:
        """Draw pose landmarks and connections for the Tasks API using safe visibility checks."""
        h, w = frame_bgr.shape[:2]

        connections = [
            (0, 1), (1, 2), (2, 3), (3, 7), (0, 4), (4, 5), (5, 6), (6, 8),
            (9, 10), (11, 12), (11, 13), (13, 15), (15, 17), (15, 19), (15, 21),
            (12, 14), (14, 16), (16, 18), (16, 20), (16, 22),
            (11, 23), (12, 24), (23, 24), (23, 25), (24, 26), (25, 27), (26, 28),
            (27, 29), (28, 30), (29, 31), (30, 32), (27, 31), (28, 32),
        ]

        for i, j in connections:
            if i < len(landmarks) and j < len(landmarks):
                lm1, lm2 = landmarks[i], landmarks[j]
                if _is_lm_reliable(lm1, 0.35) and _is_lm_reliable(lm2, 0.35):
                    x1, y1 = int(lm1.x * w), int(lm1.y * h)
                    x2, y2 = int(lm2.x * w), int(lm2.y * h)
                    cv2.line(frame_bgr, (x1, y1), (x2, y2), self._line_color, 2, cv2.LINE_AA)

        for lm in landmarks:
            vis = _lm_visibility(lm)
            if vis >= 0.35:
                cx, cy = int(lm.x * w), int(lm.y * h)
                color = self._dot_color if vis >= self._min_visibility else self._warn_color
                cv2.circle(frame_bgr, (cx, cy), 4, color, -1, cv2.LINE_AA)

    def get_angles(self) -> dict[str, float]:
        with self._lock:
            return dict(self._angles)

    def get_visibility(self) -> bool:
        with self._lock:
            return self._landmarks_visible

    def get_quality_report(self) -> dict:
        with self._lock:
            return dict(self._quality_report)

    def get_model_info(self) -> dict:
        return {
            "api": self._api,
            "model_file": os.path.basename(self._model_path) if self._model_path else "solutions_default",
            "tracking_mode": "IMAGE" if self._static_image_mode else "VIDEO",
        }

    def release(self) -> None:
        try:
            if self._pose:
                self._pose.close()
            if self._landmarker:
                self._landmarker.close()
        except Exception:
            pass
