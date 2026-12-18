"""
Camera module for YogAlign.
Provides the WebRTC video processor for streamlit-webrtc integration,
with efficient frame resizing, pose-specific landmark tracking, and clean shutdown.
"""

import threading
import cv2

try:
    import av
    from streamlit_webrtc import VideoProcessorBase
    WEBRTC_AVAILABLE = True
except ImportError:
    WEBRTC_AVAILABLE = False
    VideoProcessorBase = object  # Fallback so the class can still be defined
    av = None

from modules.pose_detection import MEDIAPIPE_AVAILABLE, PoseDetector
from modules.posture_feedback import get_pose_info


class YogAlignPoseProcessor(VideoProcessorBase):
    """
    Video processor for streamlit-webrtc.
    Processes each frame through MediaPipe VIDEO tracking and returns
    the annotated frame with skeleton overlay, smoothed angles, and quality status.
    """

    def __init__(self):
        self._detector = None
        self._lock = threading.Lock()
        self._selected_pose = "Mountain Pose"
        self._init_error = None
        self._max_width = 720  # Keep laptop CPU processing responsive

        try:
            if MEDIAPIPE_AVAILABLE:
                self._detector = PoseDetector(
                    model_complexity=1,
                    min_detection_confidence=0.6,
                    min_tracking_confidence=0.6,
                    min_visibility=0.5,
                    static_image_mode=False,
                    smooth_alpha=0.45,
                )
                pose_info = get_pose_info(self._selected_pose)
                if pose_info:
                    self._detector.set_pose(self._selected_pose, pose_info.get("key_landmarks"))
            else:
                self._init_error = "MediaPipe is not installed or not compatible."
        except Exception as e:
            self._init_error = str(e)
            print(f"[YogAlign] PoseProcessor init error: {e}")

    def set_pose(self, pose_name: str):
        """Set the yoga pose and its required landmarks on the detector."""
        with self._lock:
            self._selected_pose = pose_name
            if self._detector:
                pose_info = get_pose_info(pose_name)
                req = pose_info.get("key_landmarks") if pose_info else None
                self._detector.set_pose(pose_name, req)

    def recv(self, frame):
        """Process a video frame from the webcam."""
        if self._detector is None or av is None:
            return frame

        try:
            img = frame.to_ndarray(format="bgr24")
            h, w = img.shape[:2]
            if w > self._max_width:
                scale = self._max_width / float(w)
                img = cv2.resize(img, (self._max_width, int(h * scale)), interpolation=cv2.INTER_AREA)

            processed_img, _, _ = self._detector.process_frame(img, mirror=True)
            return av.VideoFrame.from_ndarray(processed_img, format="bgr24")
        except Exception as e:
            print(f"[YogAlign] Frame processing error: {e}")
            return frame

    def get_angles(self):
        """Get the latest smoothed joint angles."""
        if self._detector:
            return self._detector.get_angles()
        return {}

    def get_visibility(self):
        """Check if required pose landmarks are reliably visible."""
        if self._detector:
            return self._detector.get_visibility()
        return False

    def get_quality_report(self):
        """Get frame quality and visibility diagnostics."""
        if self._detector:
            return self._detector.get_quality_report()
        return {"ok": False, "issues": ["Pose detector unavailable."]}

    def get_model_info(self):
        """Get active MediaPipe model/tracking info."""
        if self._detector:
            return self._detector.get_model_info()
        return {}

    def get_error(self):
        """Get any initialisation error."""
        return self._init_error

    def on_ended(self):
        """Clean up MediaPipe resources when the camera stream stops."""
        if self._detector:
            self._detector.release()
