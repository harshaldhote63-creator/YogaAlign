"""
YogAlign – Home Page
Dashboard with branding, feature cards, and how-it-works section.
"""

from collections import Counter
import html
import streamlit as st
import streamlit.components.v1 as components
from modules.posture_feedback import get_pose_names
from modules.recommendation_engine import (
    get_all_exercises,
    get_condition_categories,
    get_conditions,
    get_sources_list,
)
from modules.styles import section_header


# ── Breathing Circle HTML (preserved logic, updated dark sage + lime styling) ──
BREATH_HTML = '''<style>body{margin:0;font-family:'Plus Jakarta Sans','DM Sans',system-ui,sans-serif;color:#F5F7F3;background:transparent;text-align:center}
select,button{padding:9px 16px;border-radius:999px;border:1px solid rgba(198,255,0,.45);background:#181C19;color:#F5F7F3;font-weight:700;font-size:.9rem;cursor:pointer;transition:.2s}
button{background:#C6FF00;color:#080A09;border-color:#C6FF00;margin-left:6px}
button:hover{background:#D4FF38}
#c{width:200px;height:200px;border-radius:50%;margin:22px auto;display:flex;align-items:center;justify-content:center;transform:scale(.55);
background:radial-gradient(circle,#C6FF00 0%,#9DB89A 58%,rgba(157,184,154,.18) 100%);box-shadow:0 0 48px rgba(198,255,0,.22)}
#tx{font-size:1.15rem;font-weight:800;color:#080A09}#n{color:#A1AAA2;font-size:.88rem}
@media (prefers-reduced-motion:reduce){#c{transition:none!important}}</style>
<div><select id="p"><option value="4,6">Calm · in 4s, out 6s</option><option value="4,4">Even · in 4s, out 4s</option><option value="5,5">Slow · in 5s, out 5s</option></select>
<button id="b">Start</button></div><div id="c"><span id="tx">Ready</span></div><div id="n">Cycles: 0</div>
<script>
let on=false,t=null,cy=0;const c=document.getElementById('c'),tx=document.getElementById('tx');
function phase(){if(!on)return;const [a,b]=document.getElementById('p').value.split(',').map(Number);
c.style.transition='transform '+a+'s ease-in-out';c.style.transform='scale(1)';tx.textContent='Breathe in';
t=setTimeout(()=>{if(!on)return;c.style.transition='transform '+b+'s ease-in-out';c.style.transform='scale(.55)';tx.textContent='Breathe out';
t=setTimeout(()=>{cy++;document.getElementById('n').textContent='Cycles: '+cy;phase()},b*1000)},a*1000)}
document.getElementById('b').onclick=function(){if(on){on=false;clearTimeout(t);c.style.transition='transform .6s';c.style.transform='scale(.55)';tx.textContent='Ready';this.textContent='Start'}else{on=true;this.textContent='Stop';phase()}};
</script>'''


def render_home():
    """Render the home page."""

    all_exercises = get_all_exercises()
    num_conditions = len(get_conditions())
    num_exercises = len(all_exercises)
    num_domains = len(get_condition_categories())
    num_sources = len(get_sources_list())
    num_poses = len(get_pose_names())
    num_mp_ready = sum(1 for ex in all_exercises if ex.get("mediapipe_posture_eligible"))

    # Genuine category breakdown from the loaded dataset (no fabricated numbers)
    cat_counts = Counter(ex.get("category", "Other") for ex in all_exercises).most_common(6)
    max_cat = max((cnt for _, cnt in cat_counts), default=1)
    bars_html = ""
    for idx, (cat_name, cnt) in enumerate(cat_counts):
        pct = max(18, round(100 * cnt / max_cat))
        short_lbl = cat_name.split()[0]
        lime_cls = " lime" if idx == 0 else ""
        bars_html += (
            f'<div class="bar-col" title="{html.escape(cat_name)}: {cnt}">'
            f'<div class="bar-fill{lime_cls}" style="height:{pct}%"></div>'
            f'<div class="bar-lbl">{html.escape(short_lbl)} ({cnt})</div>'
            f'</div>'
        )

    # ── Upper Bento Hero Section ──
    hero_left, hero_right = st.columns([1.45, 1.0], gap="large")

    with hero_left:
        st.markdown("""
        <div id="top" class="hero">
          <div class="hero-grid-bg"></div>
          <div class="hero-content">
            <div class="brand">
              <span class="brand-icon">🧘</span>
              <span class="brand-name">YogAlign</span>
            </div>
            <div class="brand-tag">Smart Yoga Companion</div>
            <div class="eyebrow">Move mindfully · Learn your way</div>
            <div class="hero-title">A smarter way to<br><span class="hero-title-accent">move with awareness.</span></div>
            <div class="hero-sub">Select your health conditions and discover personalised yoga and exercise recommendations
            with safety information. Then use AI-powered posture monitoring to check your form in real time.</div>
            <div style="margin-top:18px">
              <span class="pill">🎯 Personalised selection</span>
              <span class="pill">🛡️ Safety notes included</span>
              <span class="pill">📷 AI posture check</span>
              <span class="pill">⬇️ Downloadable plan</span>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    with hero_right:
        st.markdown(
            f'<div class="glass-panel" style="margin-bottom:14px">'
            f'  <div class="panel-head">'
            f'    <span class="panel-title">YogAlign</span>'
            f'    <span class="corner-arrow">↗</span>'
            f'  </div>'
            f'  <div class="bento-metrics">'
            f'    <div><div class="bento-stat-val">{num_conditions}</div><div class="bento-stat-lbl">Health Conditions</div></div>'
            f'    <div><div class="bento-stat-val">{num_exercises}</div><div class="bento-stat-lbl">Evidence-Based Records</div></div>'
            f'    <div><div class="bento-stat-val">{num_sources}</div><div class="bento-stat-lbl">Sources</div></div>'
            f'  </div>'
            f'  <div style="display:flex;gap:8px;flex-wrap:wrap">'
            f'    <span class="badge">{num_domains} Domains</span>'
            f'    <span class="badge">{num_poses} Supported Yoga Poses</span>'
            f'    <span class="badge badge-mp">{num_mp_ready} MediaPipe Ready</span>'
            f'  </div>'
            f'</div>'
            f'<div class="glass-panel">'
            f'  <div class="panel-head">'
            f'    <span class="panel-title">Evidence-Based Records</span>'
            f'    <span class="corner-arrow">↗</span>'
            f'  </div>'
            f'  <div class="bar-chart">{bars_html}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Feature Cards ──
    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.markdown("""
        <div class="feature-card reveal">
            <div class="feature-top">
                <div class="feature-icon">💊</div>
                <span class="corner-arrow">↗</span>
            </div>
            <div class="feature-title">Yoga & Exercise Recommendations</div>
            <div class="feature-desc">Select your health conditions and get personalised exercise
            recommendations with detailed instructions, precautions and safety notes from trusted sources.</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        if st.button("Explore Recommendations →", key="nav_rec", use_container_width=True):
            st.session_state["nav_target"] = "💊 Yoga Recommendations"
            st.rerun()

    with col2:
        st.markdown("""
        <div class="feature-card reveal">
            <div class="feature-top">
                <div class="feature-icon">📷</div>
                <span class="corner-arrow">↗</span>
            </div>
            <div class="feature-title">AI Posture Monitoring</div>
            <div class="feature-desc">Open your webcam, select a yoga pose, and receive real-time
            posture feedback using AI-powered body landmark detection and joint-angle analysis.</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        if st.button("Start Posture Monitoring →", key="nav_pose", use_container_width=True):
            st.session_state["nav_target"] = "📷 AI Posture Monitoring"
            st.rerun()

    # ── Stats Row ──
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    stats = [
        (str(num_conditions), "Health Conditions"),
        (str(num_exercises), "Evidence-Based Records"),
        (str(num_poses), "Supported Yoga Poses"),
        ("🤖", "AI-Powered Feedback"),
    ]
    for col, (num, label) in zip([c1, c2, c3, c4], stats):
        col.markdown(
            f'<div class="card reveal"><div class="num">{num}</div>'
            f'<div class="muted">{label}</div></div>',
            unsafe_allow_html=True,
        )

    # ── How It Works ──
    section_header(st, "how", "How It Works", "From your selection to guidance, in a few clear steps.")

    steps = [
        ("01", "Choose Conditions", f"Select from {num_conditions} adult health conditions across {num_domains} clinical domains."),
        ("02", "Review Evidence & Safety", "View instructions, precautions, contraindications and source citations."),
        ("03", "Build Your Plan", "Check multi-condition conflicts, use the timer and download your plan."),
        ("04", "Check Your Posture", "Open webcam → body landmarks → joint angles → real-time feedback."),
    ]
    cols = st.columns(4)
    for col, (num, title, desc) in zip(cols, steps):
        col.markdown(
            f'<div class="card reveal"><div class="num">{num}</div>'
            f'<h4>{title}</h4><div class="muted">{desc}</div></div>',
            unsafe_allow_html=True,
        )

    # ── Breathing Circle ──
    section_header(
        st, "breathe", "🫁 Breathing Circle",
        "Follow the circle and breathe naturally through the nose. Never hold your breath. Stop if you feel dizzy."
    )
    components.html(BREATH_HTML, height=380)

    # ── Footer disclaimer ──
    st.markdown("<br>", unsafe_allow_html=True)
    st.caption(
        "⚕️ **Educational use only.** This application does not diagnose, treat, or replace "
        "professional medical or yoga instruction. Always consult a healthcare professional "
        "before starting any exercise programme."
    )
