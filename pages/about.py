"""
YogAlign – About Project Page
Project information, team details, technologies used and credits.
"""

import streamlit as st
from modules.styles import section_header


def render_about():
    """Render the about project page."""

    # ── Page Header ──
    st.markdown("""
    <div class="hero" style="padding:32px 36px">
      <div class="hero-grid-bg"></div>
      <div class="hero-content">
        <div class="eyebrow">About</div>
        <div class="hero-title" style="font-size:clamp(1.65rem,3.5vw,2.65rem)">
            ℹ️ About YogAlign
        </div>
        <div class="hero-sub">An Engineering Design and Innovation (EDI) project by B.Tech CSE students
        at Vishwakarma Institute of Technology, Pune.</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Project Overview ──
    section_header(st, "overview", "Project Overview")

    st.markdown("""
    **YogAlign – Smart Yoga Recommendation & AI Posture Monitoring** is a college EDI project
    that combines two modules:

    1. **Yoga & Exercise Recommendation System** – Users select their health conditions and
       receive relevant exercise and yoga recommendations with safety information from trusted sources.

    2. **AI-Based Posture Monitoring** – Users can open their webcam, perform yoga poses, and
       receive real-time posture feedback using MediaPipe-based body landmark detection and
       joint-angle analysis.

    The project demonstrates how computer vision and simple rule-based systems can be combined
    into a user-friendly web application for health awareness.
    """)

    st.info(
        "⚕️ **Important:** This is an educational learning aid and demonstration project. "
        "It is NOT medical advice and does NOT replace a qualified doctor, physiotherapist, "
        "or yoga instructor."
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Technologies Used ──
    section_header(st, "tech", "Technologies Used")

    tech_items = [
        ("🐍", "Python", "Main programming language for the entire application."),
        ("🌐", "Streamlit", "Python framework for building the interactive web interface."),
        ("📷", "OpenCV", "Computer vision library for video frame processing."),
        ("🤖", "MediaPipe", "Google's framework for body pose landmark detection (33 key body points)."),
        ("🔢", "NumPy", "Numerical computing library for joint-angle calculations."),
        ("📡", "streamlit-webrtc", "WebRTC integration for live webcam streaming in the browser."),
    ]

    cols = st.columns(3)
    for i, (emoji, name, desc) in enumerate(tech_items):
        with cols[i % 3]:
            st.markdown(
                f'<div class="card reveal">'
                f'<div style="font-size:2rem;margin-bottom:8px">{emoji}</div>'
                f'<h4>{name}</h4>'
                f'<div class="muted">{desc}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Architecture ──
    section_header(st, "architecture", "Project Architecture")

    st.code("""
YogAlign/
│
├── app.py                          # Main application entry point
├── requirements.txt                # Python dependencies
├── README.md                       # Setup and usage instructions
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
│   ├── angle_calculation.py       # Joint-angle math utilities
│   ├── pose_detection.py          # MediaPipe pose detection wrapper
│   ├── camera.py                   # WebRTC video processor
│   ├── posture_feedback.py        # Pose rules and feedback engine
│   ├── recommendation_engine.py   # 27-condition recommendation engine
│   └── styles.py                   # Shared CSS styles
│
├── data/
│   ├── exercise_recommendations.json
│   ├── exercise_recommendations.csv
│   ├── conditions.json
│   ├── sources.json
│   └── multi_condition_conflict_rules.json
│
└── assets/
    ├── images/
    └── icons/
    """, language="text")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── How the AI Works ──
    section_header(st, "ai-pipeline", "How the AI Posture Monitoring Works")

    pipeline_steps = [
        ("📷", "Capture", "Live webcam frames are captured via browser WebRTC."),
        ("🤖", "Detect", "MediaPipe Pose detects 33 body landmarks in each frame."),
        ("✏️", "Draw", "Skeleton connections and landmarks are drawn on the video."),
        ("📐", "Calculate", "Joint angles are computed using NumPy vector math."),
        ("📊", "Evaluate", "Angles are compared against pose-specific alignment rules."),
        ("💬", "Feedback", "Real-time feedback is displayed to help improve posture."),
    ]

    cols = st.columns(6)
    for col, (emoji, title, desc) in zip(cols, pipeline_steps):
        col.markdown(
            f'<div class="card" style="text-align:center;padding:16px 10px">'
            f'<div style="font-size:1.8rem">{emoji}</div>'
            f'<h4 style="font-size:.9rem">{title}</h4>'
            f'<div class="muted" style="font-size:.78rem">{desc}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Team ──
    section_header(st, "team", "Project Team", "EDI Project Group 6 · Division CS-L")

    team = [
        ("Harshal Rajesh Dhote", "12611427"),
        ("Aaryan Babaji Martande", "12610458"),
        ("Aaryan Manoj Pande", "12610359"),
        ("Dhyanesh Sharad Ojha", "12611994"),
        ("Divyanshu Chandrashekhar Galugade", "12611655"),
    ]

    cols = st.columns(len(team))
    for col, (name, roll) in zip(cols, team):
        col.markdown(
            f'<div class="team-card reveal">'
            f'<div style="font-size:2rem;margin-bottom:8px">👨‍💻</div>'
            f'<h4 style="font-size:.85rem">{name}</h4>'
            f'<div class="muted" style="font-size:.78rem">{roll}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        '<div class="card" style="text-align:center">'
        '<div class="muted"><b>Project Guide:</b> Prof. Abhishek Wable</div>'
        '<div class="muted" style="margin-top:4px">Department of Engineering Sciences and Humanities (DESH)</div>'
        '<div class="muted">Vishwakarma Institute of Technology, Pune</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── References ──
    section_header(st, "references", "References & Sources")

    st.markdown("""
    Health information in the recommendation system (27 adult health conditions, 139 records, 30 sources)
    is based on guidance from trusted medical organisations and peer-reviewed syntheses, including:

    - **World Health Organization (WHO)** – Physical Activity Guidelines
    - **NHS** (UK National Health Service) – Exercise and health conditions
    - **Centers for Disease Control and Prevention (CDC)** – Physical activity guidance
    - **American Diabetes Association (ADA)**, **American Heart Association (AHA)**, **American College of Rheumatology (ACR)**
    - **Bone Health & Osteoporosis Foundation (BHOF)**, **Arthritis Foundation**, **Asthma + Lung UK**
    - **NCCIH, NIAMS, NIDDK, NIMH, NINDS**, **Monash PCOS Guideline**, and **Cochrane Systematic Reviews**

    Specific clickable source links and evidence classifications are provided on every recommendation card.
    """)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Known Limitations ──
    section_header(st, "limitations", "Known Limitations")

    st.warning("""
    **Current limitations of this prototype:**

    - Posture assessment uses simplified educational angle thresholds, not medically validated standards.
    - The system supports 4 yoga poses in the initial version.
    - Detection accuracy depends on lighting, camera position, and body visibility.
    - WebRTC webcam access requires the app to run on `localhost` or HTTPS.
    - MediaPipe requires Python 3.8–3.12 (Python 3.13+ may have compatibility issues).
    - The system cannot detect poses from the side view as reliably as from the front.
    - No audio or voice feedback (visual only).
    - Video is not stored or recorded – all processing is local and in real time.
    """)

    # ── Footer ──
    st.markdown("<br>", unsafe_allow_html=True)
    st.caption(
        "⚕️ **Educational use only.** This application does not diagnose, treat, or replace "
        "professional medical or yoga instruction. Always consult a healthcare professional "
        "before starting any exercise programme."
    )
    st.caption("© 2026 YogAlign · EDI Project · VIT Pune")
