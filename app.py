"""
YogAlign – Smart Yoga Recommendation & AI Posture Monitoring
Main application entry point.

Run with:  streamlit run app.py
"""

import streamlit as st

# ── Page config (must be the first Streamlit command) ──
st.set_page_config(
    page_title="YogAlign | Smart Yoga Companion",
    page_icon="🧘",
    layout="wide",
    initial_sidebar_state="expanded",
)

from modules.styles import inject_styles

# Inject global styles
inject_styles(st)

# ── Sidebar navigation ──
st.sidebar.markdown(
    '<div class="brand" style="margin-bottom:4px">'
    '<span class="brand-icon">🧘</span>'
    '<span class="brand-name" style="font-size:1.55rem">YogAlign</span>'
    '</div>',
    unsafe_allow_html=True,
)
st.sidebar.markdown(
    '<div class="brand-tag" style="margin-bottom:18px">Smart Yoga Companion</div>',
    unsafe_allow_html=True,
)

# Handle navigation from home page buttons
nav_options = ["🏠 Home", "💊 Yoga Recommendations", "📷 AI Posture Monitoring", "ℹ️ About Project"]
nav_target = st.session_state.pop("nav_target", None)
default_index = nav_options.index(nav_target) if nav_target in nav_options else 0

page = st.sidebar.radio(
    "Navigate",
    nav_options,
    index=default_index,
    label_visibility="collapsed",
)

# ── Route to pages ──
if page == "🏠 Home":
    from pages.home import render_home
    render_home()
elif page == "💊 Yoga Recommendations":
    from pages.recommendations import render_recommendations
    render_recommendations()
elif page == "📷 AI Posture Monitoring":
    from pages.posture_monitoring import render_posture_monitoring
    render_posture_monitoring()
elif page == "ℹ️ About Project":
    from pages.about import render_about
    render_about()
