"""
Download the MediaPipe Pose Landmarker model file (`pose_landmarker_full.task`).
Run this script once if the model file is not already present in assets/models/.

Usage:
    python download_model.py
"""

import os
import sys
import urllib.request

MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
    "pose_landmarker_full/float16/latest/pose_landmarker_full.task"
)

MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "models")
MODEL_PATH = os.path.join(MODEL_DIR, "pose_landmarker_full.task")


def download_model():
    """Download the full pose landmarker model if not present."""
    if os.path.exists(MODEL_PATH):
        size = os.path.getsize(MODEL_PATH)
        print(f"✅ Model already exists: {MODEL_PATH}")
        print(f"   Size: {size:,} bytes")
        return True

    os.makedirs(MODEL_DIR, exist_ok=True)

    print("📥 Downloading MediaPipe Pose Landmarker (full) model...")
    print(f"   From: {MODEL_URL}")
    print(f"   To:   {MODEL_PATH}")
    print()

    try:
        def show_progress(block_num, block_size, total_size):
            downloaded = block_num * block_size
            if total_size > 0:
                pct = min(100, downloaded * 100 // total_size)
                mb_done = downloaded / (1024 * 1024)
                mb_total = total_size / (1024 * 1024)
                bar = "█" * (pct // 5) + "░" * (20 - pct // 5)
                print(f"\r   [{bar}] {pct}% ({mb_done:.1f}/{mb_total:.1f} MB)", end="", flush=True)

        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH, reporthook=show_progress)
        print()

        size = os.path.getsize(MODEL_PATH)
        print("✅ Download complete!")
        print(f"   Size: {size:,} bytes")
        return True

    except Exception as e:
        print(f"\n❌ Download failed: {e}")
        print()
        print("Manual download instructions:")
        print("  1. Open this URL in your browser:")
        print(f"     {MODEL_URL}")
        print("  2. Save the file to:")
        print(f"     {MODEL_PATH}")
        if os.path.exists(MODEL_PATH):
            os.remove(MODEL_PATH)
        return False


if __name__ == "__main__":
    success = download_model()
    if not success:
        sys.exit(1)
    print()
    print("You can now run: streamlit run app.py")
