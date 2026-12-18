# YogAlign – Smart Yoga Recommendation & AI Posture Monitoring

An Engineering Design and Innovation (EDI) project that combines yoga/exercise recommendations with AI-powered posture monitoring.

**Two main modules:**
1. **Yoga & Exercise Recommendations** – Select health conditions → get personalised exercises, instructions and safety notes.
2. **AI Posture Monitoring** – Open webcam → body landmark detection → joint-angle analysis → real-time posture feedback.

---

## Quick Start

### 1. Prerequisites

| Requirement | Recommended |
|-------------|-------------|
| Python | **3.11** or **3.12** (MediaPipe does not fully support Python 3.13 yet) |
| OS | Windows 10/11 (also works on macOS / Linux) |
| Webcam | Built-in or USB webcam |
| Browser | Chrome, Edge or Firefox (for webcam access) |

### 2. Create a Virtual Environment

Open a terminal (Command Prompt, PowerShell, or VS Code terminal) and navigate to the project folder:

```bash
cd YogAlign
```

Create and activate a virtual environment:

```bash
# Create
python -m venv venv

# Activate (Windows CMD)
venv\Scripts\activate

# Activate (Windows PowerShell)
venv\Scripts\Activate.ps1

# Activate (macOS / Linux)
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download the AI Model (Required for Posture Monitoring)

The AI posture monitoring feature uses MediaPipe's `pose_landmarker_full.task` model (~9 MB, included in the ZIP, with `pose_landmarker_lite.task` fallback).
If the model file is missing, run:

```bash
python download_model.py
```

This downloads `pose_landmarker_full.task` into `assets/models/`.

> **Note:** If the download fails (e.g., no internet), you can manually download it from:
> https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task
> and place it in `assets/models/pose_landmarker_full.task`.

### 5. Run the Application

```bash
streamlit run app.py
```

The app will open in your default browser at **http://localhost:8501**.

---

## Webcam / Camera Setup

### Browser Permissions

When you click **START** on the Posture Monitoring page, your browser will ask for camera permission. Click **Allow**.

### Important Notes

- **Webcam access requires `localhost` or HTTPS.** If you open the app via an IP address (e.g., `http://192.168.x.x:8501`), the browser will block camera access for security reasons. Use `http://localhost:8501` instead.
- If using an **external USB webcam**, make sure it is connected before starting the app.
- For best detection, ensure **good lighting** and stand far enough back so your **full body is visible**.

---

## Project Structure

```
YogAlign/
│
├── app.py                          # Main application entry point
├── requirements.txt                # Python dependencies
├── README.md                       # This file
│
├── pages/
│   ├── __init__.py
│   ├── home.py                     # Home / Dashboard page
│   ├── recommendations.py         # Yoga recommendations page
│   ├── posture_monitoring.py      # AI posture monitoring page
│   └── about.py                    # About project page
│
├── modules/
│   ├── __init__.py
│   ├── angle_calculation.py       # Pixel-scaled joint-angle math & EMA smoothing
│   ├── pose_detection.py          # MediaPipe VIDEO tracking, visibility & quality checks
│   ├── camera.py                   # WebRTC video processor
│   ├── posture_feedback.py        # Bilateral pose rules & stability hysteresis
│   ├── posture_data_loader.py     # Posture CSV loader, validator & calibration stats
│   ├── posture_evaluation.py      # Dataset rule benchmark & metrics
│   ├── recommendation_engine.py   # Health condition recommendations
│   └── styles.py                   # Shared CSS styles
│
├── data/
│   ├── exercise_recommendations.json       # Primary structured 27-condition database
│   ├── exercise_recommendations.csv        # Flat CSV for Pandas compatibility
│   ├── conditions.json                     # 27 health condition definitions & safety notes
│   ├── sources.json                        # 30 verified medical guideline references
│   ├── multi_condition_conflict_rules.json # Cross-condition safety conflict rules
│   ├── sources.md                          # Reference bibliography
│   ├── data_dictionary.md                  # Schema documentation
│   ├── posture_datasets/                   # Preserved posture angle & cue CSVs
│   └── backup/                             # Backup of legacy CSV data
│
└── assets/
    ├── models/                             # MediaPipe pose_landmarker_full/lite.task
    ├── images/
    └── icons/
```

---

## Troubleshooting

### MediaPipe `AttributeError: module 'mediapipe' has no attribute 'solutions'`

This error usually means:

1. **Wrong Python version.** MediaPipe requires Python 3.8–3.12. Check with `python --version`. If you are on 3.13+, install Python 3.11 or 3.12.

2. **A local file is shadowing MediaPipe.** Make sure you do NOT have a file or folder named `mediapipe.py` or `mediapipe/` in your project directory. Rename or delete it if present.

3. **Corrupted installation.** Reinstall MediaPipe:
   ```bash
   pip uninstall mediapipe
   pip install mediapipe>=0.10.14
   ```

4. **Verify the installed location:**
   ```bash
   python -c "import mediapipe; print(mediapipe.__file__)"
   ```
   This should point to your virtual environment's `site-packages/mediapipe/`, NOT your project directory.

### Webcam not working

- Use `http://localhost:8501` (not an IP address).
- Try a different browser (Chrome usually works best).
- Check that another app is not already using the webcam.
- On Windows, check **Settings → Privacy → Camera** and make sure camera access is allowed for your browser.

### Streamlit errors on startup

- Make sure you are in the correct directory: `cd YogAlign`
- Make sure the virtual environment is activated (you should see `(venv)` in your terminal prompt).
- Make sure all dependencies are installed: `pip install -r requirements.txt`

### `pip install` fails

- Upgrade pip first: `python -m pip install --upgrade pip`
- If `opencv-python-headless` fails, try `pip install opencv-python` instead.

---

## Supported Yoga Poses (Posture Monitoring)

| Pose | Sanskrit Name | Key Angles Monitored |
|------|--------------|---------------------|
| Mountain Pose | Tadasana | Knees, shoulders, hips |
| Tree Pose | Vrikshasana | Standing knee, bent knee, elbows |
| Warrior II Pose | Virabhadrasana II | Front knee, back knee, arms, shoulders |
| Chair Pose | Utkatasana | Knees, hips, shoulders |

---

## Health Conditions Covered (Recommendations – Adults 18+)

All **27 health conditions** across **8 clinical domains** are loaded dynamically from `data/conditions.json`, including:

- **Diabetes & Metabolic Health:** Type 1 Diabetes, Type 2 Diabetes, Prediabetes, High Cholesterol
- **Cardiovascular Health:** High Blood Pressure (Hypertension), Heart-related Conditions (including stable coronary artery disease)
- **Musculoskeletal Health:** Lower Back Pain, Neck Pain and Stiffness, Knee Osteoarthritis, Hip Osteoarthritis, Rheumatoid Arthritis, Osteoporosis and Low Bone Density, Shoulder Pain and Stiffness, Plantar Fasciitis (Heel Pain)
- **Respiratory Health:** Asthma, COPD
- **Mental Well-Being:** Stress, Anxiety Symptoms, Low Mood and Depression Support
- **Women's Health:** PCOS, Menstrual Cramps
- **Digestive & Neurological:** Constipation, Migraine
- **Other Physical Concerns:** Fibromyalgia, Balance Problems and Fall Prevention, Weight-related Health Concerns, Posture-related Discomfort and Sedentary Lifestyle

*(For users under 18, condition-specific adult exercise prescriptions are blocked with a prompt to seek parent/guardian and qualified clinician guidance.)*

---

## Disclaimer

⚕️ **Educational use only.** This application is a college project demonstration. It does not diagnose, treat, or replace professional medical or yoga instruction. Always consult a healthcare professional before starting any exercise programme. The posture assessment uses simplified educational thresholds, not medically validated standards.

---

## Credits

**EDI Project Group 6** – Division CS-L  
Department of Engineering Sciences and Humanities (DESH)  
Vishwakarma Institute of Technology, Pune

**Project Guide:** Prof. Abhishek Wable
