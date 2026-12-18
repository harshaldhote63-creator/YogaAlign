"""
YogAlign – AI Posture Monitoring Page
Real-time webcam-based yoga posture detection and feedback using MediaPipe.
"""

import html
import streamlit as st
from modules.styles import section_header
from modules.posture_data_loader import (
    assess_ml_suitability,
    get_pose_calibration_summary,
    load_reference_cues,
)
from modules.posture_feedback import (
    PoseStabilityFilter,
    YOGA_POSES,
    evaluate_pose,
    get_pose_info,
    get_pose_names,
)

# Check availability of camera packages
try:
    from streamlit_webrtc import webrtc_streamer, WebRtcMode
    from modules.camera import YogAlignPoseProcessor, WEBRTC_AVAILABLE
    CAMERA_READY = WEBRTC_AVAILABLE
except ImportError:
    CAMERA_READY = False

from modules.pose_detection import MEDIAPIPE_AVAILABLE

RTC_CONFIG = {"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}


def render_posture_monitoring():
    """Render the AI posture monitoring page."""

    # ── Page Header ──
    st.markdown("""
    <div class="hero" style="padding:32px 36px">
      <div class="hero-grid-bg"></div>
      <div class="hero-content">
        <div class="eyebrow">Part 2</div>
        <div class="hero-title" style="font-size:clamp(1.65rem,3.5vw,2.65rem)">
            📷 AI Posture Monitoring
        </div>
        <div class="hero-sub">Select a yoga pose, open your webcam and receive real-time posture
        feedback. The AI detects your body landmarks and analyses joint angles to help you
        improve your alignment.</div>
        <div style="margin-top:12px">
            <span class="pill">🤖 MediaPipe AI</span>
            <span class="pill">📐 Joint-angle analysis</span>
            <span class="pill">🔒 Processed locally</span>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Important disclaimer ──
    st.info(
        "⚕️ **Educational Prototype:** This is an educational posture-monitoring prototype for a "
        "college project demonstration. It is NOT a medical diagnosis tool and does NOT replace "
        "a qualified yoga instructor or healthcare professional. The angle thresholds used are "
        "simplified approximations, not medically validated standards."
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── System Status ──
    col_mp, col_cam = st.columns(2)
    with col_mp:
        if MEDIAPIPE_AVAILABLE:
            st.markdown(
                '<div class="status-pill"><span class="status-dot status-active"></span> <b>MediaPipe:</b> Ready</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="status-pill"><span class="status-dot status-inactive"></span> <b>MediaPipe:</b> Not available</div>',
                unsafe_allow_html=True,
            )
            st.error(
                "MediaPipe is not installed or not compatible with your Python version. "
                "Install it with: `pip install mediapipe>=0.10.14`\n\n"
                "**Note:** MediaPipe requires Python 3.8–3.12. If you are using Python 3.13+, "
                "you may need to downgrade to Python 3.11 or 3.12."
            )

    with col_cam:
        if CAMERA_READY:
            st.markdown(
                '<div class="status-pill"><span class="status-dot status-active"></span> <b>Camera packages:</b> Ready</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="status-pill"><span class="status-dot status-inactive"></span> <b>Camera packages:</b> Not available</div>',
                unsafe_allow_html=True,
            )
            st.warning(
                "Camera packages not available. Install with:\n"
                "`pip install streamlit-webrtc>=0.60.0 av`"
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Pose Selection ──
    section_header(
        st, "pose-select",
        "Select a Yoga Pose",
        "Choose the pose you want to practise. Instructions and monitoring criteria will update accordingly."
    )

    pose_names = get_pose_names()
    selected_pose = st.selectbox(
        "Choose a yoga pose",
        pose_names,
        index=0,
        label_visibility="collapsed",
    )

    pose_info = get_pose_info(selected_pose)

    if pose_info:
        # ── Pose Information Card ──
        st.markdown(
            f'<div class="pose-info reveal">'
            f'<div style="font-size:2.5rem;margin-bottom:8px">{pose_info["emoji"]}</div>'
            f'<div class="pose-name">{pose_info["name"]}</div>'
            f'<div class="pose-sanskrit">{pose_info["sanskrit"]}</div>'
            f'<div class="muted">{pose_info["description"]}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        # Instructions
        with st.expander(f"📝 Instructions – {pose_info['name']}", expanded=False):
            for i, step in enumerate(pose_info["instructions"], 1):
                st.markdown(f"**{i}.** {step}")

        # Precautions
        with st.expander(f"⚠️ Precautions – {pose_info['name']}", expanded=False):
            st.warning(pose_info["precautions"])

        # What we monitor
        with st.expander("📐 What We Monitor", expanded=False):
            st.markdown("**Joint angles monitored for this pose:**")
            for angle_name, min_ang, max_ang, good_msg, _ in pose_info["rules"]:
                label = angle_name.replace("_", " ").title()
                st.markdown(
                    f"- **{label}:** approximate range {min_ang}°–{max_ang}° "
                    f"*(simplified educational threshold, not a medical standard)*"
                )
            if pose_info.get("calibration_basis"):
                st.caption(f"📊 **Calibration Basis:** {pose_info['calibration_basis']}")

        # Posture CSV data calibration & reference cues
        with st.expander("📊 Posture CSV Reference Data & Calibration", expanded=False):
            cal = get_pose_calibration_summary(selected_pose)
            if cal:
                st.markdown(
                    f"**CSV Angle Summary for {selected_pose}** (`{cal['csv_pose']}`): "
                    f"{cal['valid_vis_samples']}/{cal['total_samples']} records passed visibility check (`min_vis ≥ 0.5`)."
                )
                rows_cal = []
                for feat, vals_dict in cal["stats"].items():
                    rows_cal.append({
                        "Feature": feat.replace("_", " ").title(),
                        "Min": f"{vals_dict['min']}°",
                        "P10": f"{vals_dict['p10']}°",
                        "Median": f"{vals_dict['median']}°",
                        "P90": f"{vals_dict['p90']}°",
                        "Max": f"{vals_dict['max']}°",
                    })
                st.dataframe(rows_cal, use_container_width=True, hide_index=True)

            ml_info = assess_ml_suitability()
            if not ml_info["ml_recommended"]:
                st.info(
                    "**Why Data-Calibrated Rules Are Used Instead of ML Classification:** "
                    + " ".join(ml_info["reasons"])
                )

            ref_df = load_reference_cues()
            if not ref_df.empty:
                st.markdown("**General Posture & Mobility Reference Cues (`posture_reference_cues.csv`):**")
                st.dataframe(ref_df, use_container_width=True, hide_index=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Live Camera Section ──
    section_header(
        st, "camera",
        "Live Camera",
        "Click START to open your webcam. Allow browser camera access when prompted."
    )

    if not CAMERA_READY or not MEDIAPIPE_AVAILABLE:
        st.error(
            "**Camera system not available.** To use live posture monitoring, you need:\n"
            "1. Python 3.8–3.12 (MediaPipe does not fully support Python 3.13 yet)\n"
            "2. All packages installed: `pip install -r requirements.txt`\n"
            "3. A webcam connected to your computer\n"
            "4. Run the app on `localhost` (browsers require localhost or HTTPS for webcam access)\n\n"
            "See the README for detailed setup instructions."
        )

        # ── Fallback: Slider-based posture preview ──
        section_header(
            st, "preview",
            "Posture Score Preview (Slider Mode)",
            "Use sliders to simulate joint angles and see how the scoring system works."
        )
        _render_slider_preview(selected_pose, pose_info)
        return

    # ── WebRTC Camera ──
    st.markdown(
        "**📹 Camera Tips:**\n"
        "- Click **START** below and allow camera access in your browser.\n"
        "- Stand back so your **full body** is visible in the frame.\n"
        "- Ensure good lighting for better detection.\n"
        "- The video is processed **locally** – nothing is uploaded or recorded."
    )

    cam_col, feedback_col = st.columns([1, 1])

    with cam_col:
        ctx = webrtc_streamer(
            key="yogalign-pose",
            mode=WebRtcMode.SENDRECV,
            rtc_configuration=RTC_CONFIG,
            video_processor_factory=YogAlignPoseProcessor,
            async_processing=True,
            media_stream_constraints={"video": True, "audio": False},
        )

    with feedback_col:
        # Camera status indicator
        if ctx.state.playing:
            st.markdown(
                '<div class="status-pill" style="margin-bottom:12px"><span class="status-dot status-active"></span> <b>Camera:</b> Active</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="status-pill" style="margin-bottom:12px"><span class="status-dot status-waiting"></span> '
                '<b>Camera:</b> Click START to begin</div>',
                unsafe_allow_html=True,
            )

        # Set the selected pose on the processor
        if ctx.video_processor:
            ctx.video_processor.set_pose(selected_pose)

        if "pose_stability_filter" not in st.session_state:
            st.session_state["pose_stability_filter"] = PoseStabilityFilter(window_size=4, confirm_frames=3)

        # ── Live feedback panel (auto-refreshing) ──
        def live_feedback():
            vp = ctx.video_processor if ctx.state.playing else None
            angles = vp.get_angles() if vp else {}
            vis_ok = vp.get_visibility() if vp else False
            quality = vp.get_quality_report() if vp else {}
            issues = quality.get("issues", []) if quality else []

            if not vp:
                st.session_state["pose_stability_filter"].reset()
                st.markdown(
                    '<div class="card">'
                    '<div class="muted">Posture Score</div>'
                    '<div class="score">--</div>'
                    '<div class="muted" style="margin-top:12px">Press START and allow camera access.</div>'
                    '</div>',
                    unsafe_allow_html=True,
                )
                return

            raw_result = evaluate_pose(
                selected_pose,
                angles,
                visibility_ok=vis_ok,
                quality_issues=issues,
            )
            result = st.session_state["pose_stability_filter"].stabilize(selected_pose, raw_result)

            if not result["enough_data"]:
                issue_list = "".join(f"<li>{html.escape(m)}</li>" for m in result["feedback"])
                st.markdown(
                    f'<div class="card">'
                    f'<div class="muted">Posture Score · {html.escape(result.get("status_label", "Unable to assess reliably"))}</div>'
                    f'<div class="score">--</div>'
                    f'<ul class="muted" style="margin-top:12px;padding-left:18px">{issue_list}</ul>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                return

            # Score display with circular lime ring gauge
            score = result["score"]
            score_color = "#C6FF00" if score >= 75 else "#fbbf24" if score >= 50 else "#f87171"
            circumference = 276.46
            offset = circumference * (1 - score / 100)
            status_lbl = html.escape(result.get("status_label", "Posture Score"))

            st.markdown(
                f'<div class="card">'
                f'<div class="score-ring-wrap">'
                f'  <div class="score-ring">'
                f'    <svg viewBox="0 0 100 100">'
                f'      <circle cx="50" cy="50" r="44" fill="none" stroke="rgba(161,170,162,0.18)" stroke-width="8"/>'
                f'      <circle cx="50" cy="50" r="44" fill="none" stroke="{score_color}" stroke-width="8" '
                f'        stroke-linecap="round" stroke-dasharray="{circumference}" stroke-dashoffset="{offset:.1f}"/>'
                f'    </svg>'
                f'    <div class="score-ring-val" style="color:{score_color}">{score}%<span class="score-ring-sub">Posture Score</span></div>'
                f'  </div>'
                f'  <div style="flex:1;min-width:160px">'
                f'    <div class="muted">{status_lbl}</div>'
                f'    <div class="score" style="color:{score_color}">{score}%</div>'
                f'    <div class="bar"><i style="width:{score}%;background:{score_color}"></i></div>'
                f'  </div>'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

            # Joint angle details
            if result["details"]:
                st.markdown("**📐 Joint Angles:**")
                for detail in result["details"]:
                    label = detail["angle_name"].replace("_", " ").title()
                    status_class = "ok" if detail["status"] == "Good" else "adj"
                    st.markdown(
                        f'<div style="display:flex;justify-content:space-between;padding:4px 0">'
                        f'<span>{label}</span>'
                        f'<span>{detail["measured"]}° '
                        f'<span class="{status_class}">{detail["status"]}</span>'
                        f'</span></div>',
                        unsafe_allow_html=True,
                    )

            # Feedback messages
            st.markdown("**💬 Feedback:**")
            for fb in result["feedback"]:
                st.markdown(fb)

        # Auto-refresh the feedback panel when camera is playing
        refresh_interval = 0.5 if ctx.state.playing else None
        st.fragment(run_every=refresh_interval)(live_feedback)()

    # ── Slider preview below camera ──
    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander("📊 Manual Angle Tester (Educational Tool)", expanded=False):
        st.caption(
            "Use sliders to manually set joint angles and see how the scoring system "
            "evaluates them. This helps understand the posture assessment logic."
        )
        _render_slider_preview(selected_pose, pose_info)


def _render_slider_preview(selected_pose, pose_info):
    """Render the slider-based posture preview (educational tool)."""
    if not pose_info:
        return

    rules = pose_info["rules"]
    slider_col, result_col = st.columns([1, 1])

    vals = {}
    with slider_col:
        st.markdown(f"**Pose: {pose_info['emoji']} {pose_info['name']}**")
        for angle_name, min_ang, max_ang, _, _ in rules:
            label = angle_name.replace("_", " ").title()
            default = (min_ang + max_ang) // 2
            vals[angle_name] = st.slider(
                f"{label} angle (°)",
                0, 180, default,
                key=f"slider_{selected_pose}_{angle_name}",
                help=f"Educational range: {min_ang}°–{max_ang}°",
            )

    with result_col:
        # Evaluate using the slider values
        result = evaluate_pose(selected_pose, vals)
        score = result["score"]
        score_color = "#C6FF00" if score >= 75 else "#fbbf24" if score >= 50 else "#f87171"
        circumference = 276.46
        offset = circumference * (1 - score / 100)

        # Build result table
        rows = ""
        for detail in result["details"]:
            label = detail["angle_name"].replace("_", " ").title()
            status_class = "ok" if detail["status"] == "Good" else "adj"
            rows += (
                f'<tr><td style="padding:7px 12px 7px 0;border-bottom:1px solid rgba(157,184,154,.1)">{label}</td>'
                f'<td style="padding:7px 12px;border-bottom:1px solid rgba(157,184,154,.1)">{detail["measured"]}°</td>'
                f'<td class="{status_class}" style="border-bottom:1px solid rgba(157,184,154,.1)">{detail["status"]}</td></tr>'
            )

        feedback_msgs = result["feedback"]
        fb_text = " ".join(feedback_msgs) if feedback_msgs else "Great alignment — hold steady."

        st.markdown(
            f'<div class="card">'
            f'<div class="score-ring-wrap" style="margin-bottom:14px">'
            f'  <div class="score-ring">'
            f'    <svg viewBox="0 0 100 100">'
            f'      <circle cx="50" cy="50" r="44" fill="none" stroke="rgba(161,170,162,0.18)" stroke-width="8"/>'
            f'      <circle cx="50" cy="50" r="44" fill="none" stroke="{score_color}" stroke-width="8" '
            f'        stroke-linecap="round" stroke-dasharray="{circumference}" stroke-dashoffset="{offset:.1f}"/>'
            f'    </svg>'
            f'    <div class="score-ring-val" style="color:{score_color}">{score}%<span class="score-ring-sub">Score</span></div>'
            f'  </div>'
            f'  <div style="flex:1;min-width:140px">'
            f'    <div class="muted">Posture Score</div>'
            f'    <div class="score" style="color:{score_color}">{score}%</div>'
            f'    <div class="bar"><i style="width:{score}%;background:{score_color}"></i></div>'
            f'  </div>'
            f'</div>'
            f'<table style="width:100%;color:#F5F7F3;border-collapse:collapse">{rows}</table>'
            f'<div class="muted" style="margin-top:12px"><b>Feedback:</b> {fb_text}</div>'
            f'<div style="margin-top:10px;color:#A1AAA2;font-size:.78rem">'
            f'Educational sample data. These are simplified thresholds for demonstration purposes.</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
