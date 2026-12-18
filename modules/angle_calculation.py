"""
Joint-angle calculation and temporal smoothing utilities for YogAlign.
Reusable NumPy functions to compute 2D pixel-scaled angles between three body
landmarks, torso lean, hip tilt, and stabilize consecutive-frame measurements.
"""

from __future__ import annotations

import math
import numpy as np


def _to_xy(point, frame_size=None) -> np.ndarray:
    """
    Convert a landmark or (x, y) sequence to a 2D NumPy float array.
    If `frame_size=(width, height)` is provided and `point` has normalized `.x`/`.y`
    attributes, coordinates are scaled into pixel space to prevent aspect-ratio distortion.
    """
    if hasattr(point, "x"):
        x, y = float(point.x), float(point.y)
        if frame_size is not None and len(frame_size) == 2:
            w, h = float(frame_size[0]), float(frame_size[1])
            if w > 0 and h > 0:
                x *= w
                y *= h
        return np.array([x, y], dtype=float)

    arr = np.array(point[:2], dtype=float)
    if frame_size is not None and len(frame_size) == 2:
        w, h = float(frame_size[0]), float(frame_size[1])
        if w > 0 and h > 0 and 0.0 <= arr[0] <= 1.5 and 0.0 <= arr[1] <= 1.5:
            arr = np.array([arr[0] * w, arr[1] * h], dtype=float)
    return arr


def calculate_angle(point_a, point_b, point_c, frame_size=None) -> float:
    """
    Calculate the interior angle (in degrees, 0–180) at vertex `point_b`
    formed by segments point_a→point_b and point_c→point_b using NumPy.

    Args:
        point_a, point_b, point_c: (x, y) tuples/lists or objects with .x and .y.
        frame_size: optional (width, height) tuple to scale normalized [0..1] coords.

    Returns:
        float: Angle in degrees (0.0–180.0), or 0.0 if points coincide / invalid.
    """
    a = _to_xy(point_a, frame_size)
    b = _to_xy(point_b, frame_size)
    c = _to_xy(point_c, frame_size)

    if not (np.all(np.isfinite(a)) and np.all(np.isfinite(b)) and np.all(np.isfinite(c))):
        return 0.0

    ba = a - b
    bc = c - b

    mag_ba = float(np.linalg.norm(ba))
    mag_bc = float(np.linalg.norm(bc))
    if mag_ba < 1e-6 or mag_bc < 1e-6:
        return 0.0

    cosine = float(np.clip(np.dot(ba, bc) / (mag_ba * mag_bc), -1.0, 1.0))
    angle_deg = float(np.degrees(np.arccos(cosine)))
    return round(angle_deg, 1)


def calculate_angle_atan2(point_a, point_b, point_c, frame_size=None) -> int:
    """
    Alternative angle calculation using atan2 (preserved for compatibility).
    Calculates the interior angle at point_b formed by a→b→c.
    """
    a = _to_xy(point_a, frame_size)
    b = _to_xy(point_b, frame_size)
    c = _to_xy(point_c, frame_size)

    if not (np.all(np.isfinite(a)) and np.all(np.isfinite(b)) and np.all(np.isfinite(c))):
        return 0

    if np.linalg.norm(a - b) < 1e-6 or np.linalg.norm(c - b) < 1e-6:
        return 0

    ang = abs(math.degrees(
        math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(a[1] - b[1], a[0] - b[0])
    ))
    return round(360 - ang if ang > 180 else ang)


def calculate_torso_lean(left_shoulder, right_shoulder, left_hip, right_hip, frame_size=None) -> float:
    """
    Calculate torso lean angle from vertical (degrees, 0 = upright vertical).
    Matches the `torso_lean` convention in the posture CSV datasets.
    """
    ls = _to_xy(left_shoulder, frame_size)
    rs = _to_xy(right_shoulder, frame_size)
    lh = _to_xy(left_hip, frame_size)
    rh = _to_xy(right_hip, frame_size)

    sh = 0.5 * (ls + rs)
    hp = 0.5 * (lh + rh)

    dx = float(sh[0] - hp[0])
    dy = float(hp[1] - sh[1])  # image y increases downward
    if abs(dx) < 1e-6 and abs(dy) < 1e-6:
        return 0.0

    return round(abs(math.degrees(math.atan2(dx, dy))), 1)


def calculate_hip_tilt(left_hip, right_hip, frame_size=None) -> float:
    """
    Calculate deviation of the hip line from horizontal (degrees, 0 = level hips).
    Symmetric under camera mirroring.
    """
    lh = _to_xy(left_hip, frame_size)
    rh = _to_xy(right_hip, frame_size)

    dx = float(rh[0] - lh[0])
    dy = float(rh[1] - lh[1])
    if abs(dx) < 1e-6 and abs(dy) < 1e-6:
        return 0.0

    tilt = abs(math.degrees(math.atan2(dy, dx)))
    return round(min(tilt, abs(180.0 - tilt)), 1)


class TemporalAngleSmoother:
    """
    Exponential Moving Average (EMA) smoother for joint angles across consecutive
    webcam frames, with outlier damping and automatic reset when frames drop out.
    """

    def __init__(self, alpha: float = 0.45, max_jump_deg: float = 45.0, max_stale_frames: int = 5):
        self.alpha = float(np.clip(alpha, 0.05, 1.0))
        self.max_jump_deg = float(max_jump_deg)
        self.max_stale_frames = int(max_stale_frames)
        self._state: dict[str, float] = {}
        self._stale_count = 0

    def update(self, raw_angles: dict[str, float | int], reliable: bool = True) -> dict[str, float]:
        """
        Smooth a dictionary of raw angles.
        If `reliable` is False or `raw_angles` is empty, increments stale counter
        and clears state after `max_stale_frames` so stale angles are never shown.
        """
        if not reliable or not raw_angles:
            self._stale_count += 1
            if self._stale_count >= self.max_stale_frames:
                self.reset()
            return {}

        self._stale_count = 0
        smoothed: dict[str, float] = {}

        for key, raw_val in raw_angles.items():
            val = float(raw_val)
            if not math.isfinite(val):
                continue
            prev = self._state.get(key)
            if prev is None:
                new_val = val
            else:
                delta = val - prev
                # Damp sudden single-frame landmark glitches while allowing real motion
                if abs(delta) > self.max_jump_deg:
                    eff_alpha = self.alpha * 0.5
                else:
                    eff_alpha = self.alpha
                new_val = prev + eff_alpha * delta
            self._state[key] = new_val
            smoothed[key] = round(new_val, 1)

        # Remove keys no longer detected in the current frame
        for old_key in list(self._state.keys()):
            if old_key not in raw_angles:
                del self._state[old_key]

        return smoothed

    def reset(self) -> None:
        """Reset smoothing buffer."""
        self._state.clear()
        self._stale_count = 0
