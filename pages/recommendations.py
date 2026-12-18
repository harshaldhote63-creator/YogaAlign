"""
YogAlign – Yoga & Exercise Recommendations Page
Evidence-based adult (18+) exercise recommendations across 27 health conditions,
with multi-condition conflict detection, safety transparency, guided timer, and plan download.
"""

import html
import json
import streamlit as st
import streamlit.components.v1 as components

from modules.recommendation_engine import (
    EVIDENCE_BADGE_MAP,
    NOTICE,
    UNDER_18_NOTICE,
    extract_starting_minutes,
    format_optional,
    generate_report,
    get_condition_categories,
    get_condition_emoji,
    get_condition_records,
    get_recommendations,
)
from modules.styles import section_header


# ── Timer HTML (preserved logic, updated dark obsidian + lime styling) ──
TIMER_HTML = '''<style>body{margin:0;font-family:'Plus Jakarta Sans','DM Sans',system-ui,sans-serif;color:#F5F7F3;background:transparent}
.t{padding:20px 22px;border:1px solid rgba(157,184,154,.18);border-radius:22px;background:linear-gradient(160deg,#181C19,#111412)}
#nm{font-weight:700;color:#F5F7F3;font-size:1.05rem}#tm{font-size:2.8rem;font-weight:800;color:#C6FF00;line-height:1.1;margin:8px 0}
.bar{height:8px;border-radius:999px;background:rgba(161,170,162,.2);overflow:hidden}
.bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#9DB89A,#C6FF00);transition:width 1s linear}
button{margin:14px 8px 0 0;padding:9px 18px;border-radius:999px;border:1px solid rgba(198,255,0,.5);background:#C6FF00;color:#080A09;font-weight:700;cursor:pointer;transition:.2s}
button:hover{background:#D4FF38}
#sk,#rs{background:#202622;color:#F5F7F3;border-color:rgba(157,184,154,.25)}
#sk:hover,#rs:hover{border-color:#C6FF00}
#up{margin-top:10px;color:#A1AAA2;font-size:.85rem}</style>
<div class="t"><div id="nm"></div><div id="tm"></div><div class="bar"><i id="pb"></i></div>
<button id="go">▶ Start</button><button id="sk">⏭ Skip</button><button id="rs">↺ Reset</button><div id="up"></div></div>
<script>
const D=__DATA__;let i=0,left=D[0][1],run=false,h=null;const $=id=>document.getElementById(id);
function f(s){return String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0')}
function draw(){if(i>=D.length){$('nm').textContent='Routine complete 🎉';$('tm').textContent='00:00';$('pb').style.width='100%';$('up').textContent='Well done. Rest and breathe naturally.';return}
$('nm').textContent=(i+1)+'/'+D.length+' · '+D[i][0];$('tm').textContent=f(left);$('pb').style.width=(100*(1-left/D[i][1]))+'%';
$('up').textContent=i+1<D.length?'Up next: '+D[i+1][0]:'Last activity';}
function stop(){run=false;clearInterval(h);$('go').textContent='▶ Start'}
function next(){i++;if(i<D.length)left=D[i][1];else stop();draw()}
$('go').onclick=()=>{if(i>=D.length){i=0;left=D[0][1]}if(run){stop()}else{run=true;$('go').textContent='⏸ Pause';h=setInterval(()=>{left--;if(left<=0)next();else draw()},1000)}draw()};
$('sk').onclick=()=>{if(i<D.length)next()};
$('rs').onclick=()=>{stop();i=0;left=D[0][1];draw()};
draw();</script>'''


def _render_exercise_card(ex: dict) -> None:
    """Render a clean, scannable exercise card with expandable details and clickable source."""
    emoji = ex.get("emoji", "🏃")
    cond_emoji = get_condition_emoji(ex["condition"])
    ev_type = ex.get("evidence_type", "General Physical Activity Guideline")
    ev_label, ev_class = EVIDENCE_BADGE_MAP.get(ev_type, (ev_type, "badge-general"))
    diff = ex.get("difficulty_level", "Beginner")
    conflict_warnings = ex.get("conflict_warnings", [])

    badges_html = (
        f'<span class="badge">{html.escape(ex["category"])}</span>'
        f'<span class="badge {ev_class}">{html.escape(ev_label)}</span>'
        f'<span class="badge">{html.escape(diff)}</span>'
    )
    if ex.get("mediapipe_posture_eligible"):
        pose_key = ex.get("mediapipe_pose_key") or "eligible"
        badges_html += f'<span class="badge badge-mp">📷 MediaPipe Ready: {html.escape(pose_key)}</span>'
    if conflict_warnings:
        badges_html += '<span class="badge badge-conflict">⚠️ Multi-Condition Caution</span>'

    st.markdown(
        f'<div class="ex-card reveal">'
        f'<div class="ex-top">'
        f'<div><span class="ex-emoji">{emoji}</span> '
        f'<span class="ex-name">{html.escape(ex["exercise_name"])}</span></div>'
        f'<div class="ex-condition">{cond_emoji} {html.escape(ex["condition"])} · {html.escape(ex["exercise_id"])}</div>'
        f'</div>'
        f'<div class="ex-desc">{html.escape(ex["description"])}</div>'
        f'<div class="badge-row">{badges_html}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    for rule in conflict_warnings:
        st.error(
            f"**Multi-Condition Caution ({rule['severity']}):** {rule['title']} — "
            f"{rule['guidance_action']}"
        )

    with st.expander(f"📋 View Details, Safety & Sources – {ex['exercise_name']}"):
        if ex.get("potential_benefits"):
            st.markdown(f"**🎯 Potential Benefits:** {ex['potential_benefits']}")

        c1, c2, c3, c4 = st.columns(4)
        c1.markdown(f"**⏱️ Duration**  \n{format_optional(ex.get('suggested_duration'))}")
        c2.markdown(f"**📅 Frequency**  \n{format_optional(ex.get('suggested_frequency'))}")
        c3.markdown(f"**⚡ Intensity**  \n{format_optional(ex.get('intensity'))}")
        c4.markdown(f"**🧰 Equipment**  \n{format_optional(ex.get('equipment'), 'None')}")

        instructions = ex.get("instructions") or []
        if instructions:
            st.markdown("**📝 Step-by-Step Instructions:**")
            for idx, step in enumerate(instructions, 1):
                st.markdown(f"{idx}. {step}")

        if ex.get("modifications"):
            st.markdown(f"**🪶 Easier Modifications:** {ex['modifications']}")

        if ex.get("precautions"):
            st.warning(f"**⚠️ Precautions:** {ex['precautions']}")

        if ex.get("contraindications"):
            st.error(f"**🛑 Contraindications / Stop Signs:** {ex['contraindications']}")

        st.info(
            f"**🏥 Professional Guidance:** {format_optional(ex.get('professional_guidance'))}  \n"
            f"**👥 Population Covered:** {format_optional(ex.get('population'))}  \n"
            f"**📚 Evidence Classification:** {ev_type}"
        )

        src = ex.get("source") or {}
        src_url = src.get("source_url", "")
        src_title = src.get("source_title", "Verified Medical Source")
        src_org = src.get("organisation", "Health Authority")
        pub_date = src.get("publication_date") or "N/A"
        access_date = src.get("access_date") or "N/A"
        if src_url:
            st.markdown(
                f"**🔗 Source ({ex['source_id']}):** [{src_title}]({src_url}) — "
                f"*{src_org}* (Published/Reviewed: {pub_date}; Accessed: {access_date})"
            )
        elif ex.get("source_id"):
            st.caption(f"Source ({ex['source_id']}): {src_title} — {src_org}")


def render_recommendations():
    """Render the evidence-based Yoga & Exercise Recommendations page."""

    condition_records = get_condition_records()
    domain_categories = get_condition_categories()

    # ── Page Header ──
    st.markdown(f"""
    <div class="hero" style="padding:32px 36px">
      <div class="hero-grid-bg"></div>
      <div class="hero-content">
        <div class="eyebrow">Part 1 · Evidence-Based Adult (18+) Database</div>
        <div class="hero-title" style="font-size:clamp(1.65rem,3.5vw,2.65rem)">
            💊 Yoga & Exercise Recommendations
        </div>
        <div class="hero-sub">Explore researched physical-activity and yoga guidance across
        <b>{len(condition_records)} health conditions</b> and <b>{len(domain_categories)} clinical domains</b>,
        backed by official medical guidelines, safety precautions, and multi-condition conflict checks.</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Age / Adult Population Gate ──
    age_group = st.radio(
        "Who are these recommendations for?",
        ["Adult (18 years or older)", "Under 18 (Child or Teenager)"],
        horizontal=True,
        key="age_group_selector",
    )
    is_adult = age_group == "Adult (18 years or older)"

    if not is_adult:
        st.error(UNDER_18_NOTICE)
        st.info(
            "Because this research database covers adult (18+) clinical guidelines only, "
            "condition-specific exercise recommendations are not displayed for users under 18. "
            "Please ask a parent or guardian and a qualified healthcare professional for guidance."
        )
        return

    # ── Health Condition Selection ──
    section_header(
        st, "topics",
        "1. Select Health Conditions",
        "Choose one or more conditions. You can browse by clinical domain or search directly."
    )

    domain_filter = st.selectbox(
        "Filter condition list by clinical domain (optional)",
        ["All Clinical Domains"] + domain_categories,
        key="condition_domain_filter",
    )

    if domain_filter == "All Clinical Domains":
        visible_conditions = [c["condition_name"] for c in condition_records]
    else:
        visible_conditions = [
            c["condition_name"]
            for c in condition_records
            if c.get("condition_category") == domain_filter
        ]

    if "selected_conditions" not in st.session_state:
        st.session_state["selected_conditions"] = []

    # Preserve already-selected conditions even when switching domain filter
    current_selected = [
        c for c in st.session_state["selected_conditions"]
        if c in {rec["condition_name"] for rec in condition_records}
    ]
    options = list(dict.fromkeys(current_selected + visible_conditions))

    sel_col, btn_col = st.columns([5, 1])
    with btn_col:
        st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
        if st.button("Clear All", use_container_width=True):
            st.session_state["selected_conditions"] = []
            st.rerun()

    with sel_col:
        selected = st.multiselect(
            f"Health conditions ({len(condition_records)} available):",
            options=options,
            key="selected_conditions",
            placeholder="Select one or more health conditions (type to search)...",
        )

    if not selected:
        st.info("👆 Select at least one health condition above to view evidence-based recommendations and safety guidance.")
        return

    # ── Fetch Recommendations & Conflict Analysis ──
    result = get_recommendations(selected, is_adult=True)

    # Multi-condition general notice & specific conflict rules
    if result["multi_condition_selected"]:
        st.warning(
            "**⚠️ Multi-Condition Safety Notice:** You selected multiple health conditions. "
            "Combining recommendations from separate conditions does **not** automatically make an "
            "exercise safe for your full health profile. Each condition stays grouped separately below—"
            "review precautions carefully and consult a healthcare professional before combining routines."
        )
        for rule in result["active_conflicts"]:
            st.error(
                f"**Conflict Detected ({rule['severity']} Severity) – {rule['title']}**  \n"
                f"{rule['warning_message']}  \n"
                f"*Recommended Action:* {rule['guidance_action']}"
            )

    # High clearance priority alert
    high_priority_conds = [n for n in result["safety_notes"] if n["high_priority"]]
    if high_priority_conds:
        names_str = ", ".join(n["condition_name"] for n in high_priority_conds)
        st.warning(
            f"🏥 **High Medical-Clearance Priority:** For **{names_str}**, physician or specialist "
            "clearance and/or supervised rehabilitation is strongly emphasised before starting or changing exercise."
        )

    # ── Condition Safety Notes & Evidence Transparency ──
    with st.expander("🛡️ Condition Safety Notes & Evidence Transparency", expanded=True):
        for note in result["safety_notes"]:
            cond_emoji = get_condition_emoji(note["condition_name"])
            st.markdown(
                f"**{cond_emoji} {note['condition_name']}** "
                f"*({note['condition_category']} · Clearance Priority: **{note['requires_medical_clearance_priority']}**)*  \n"
                f"{note['general_safety_note']}"
            )
            if note.get("evidence_gap_note"):
                st.caption(f"Evidence transparency note: {note['evidence_gap_note']}")
            st.markdown("---")

    # ── Search & Refine Filters ──
    all_exercises = result["exercises"]
    section_header(
        st, "exercises",
        f"2. Recommended Exercises · {len(all_exercises)} records",
        f"Selected: {', '.join(c['condition_name'] for c in result['conditions'])}"
    )

    st.markdown('<div class="filter-strip">', unsafe_allow_html=True)
    f1, f2, f3 = st.columns([2, 1.5, 1.5])
    with f1:
        search = st.text_input(
            "🔍 Search exercises",
            placeholder="Search by exercise name, benefit, or keyword...",
        )
    with f2:
        categories = sorted({ex["category"] for ex in all_exercises})
        selected_categories = st.multiselect("Category filter", categories, placeholder="All categories")
    with f3:
        evidence_levels = sorted({ex["evidence_type"] for ex in all_exercises})
        selected_evidence = st.multiselect("Evidence filter", evidence_levels, placeholder="All evidence types")

    t1, t2 = st.columns(2)
    mediapipe_only = t1.checkbox("📷 Only show MediaPipe-compatible posture exercises", value=False)
    hide_flagged = False
    if result["has_conflicts"]:
        hide_flagged = t2.checkbox("🛡️ Hide exercises flagged by multi-condition conflicts", value=False)
    st.markdown('</div>', unsafe_allow_html=True)

    # Apply filters cleanly without merging across conditions
    filtered = all_exercises
    if search:
        q = search.strip().lower()
        filtered = [
            ex for ex in filtered
            if q in ex["exercise_name"].lower()
            or q in ex["description"].lower()
            or q in ex["potential_benefits"].lower()
            or q in ex["category"].lower()
            or q in ex["exercise_id"].lower()
        ]
    if selected_categories:
        filtered = [ex for ex in filtered if ex["category"] in selected_categories]
    if selected_evidence:
        filtered = [ex for ex in filtered if ex["evidence_type"] in selected_evidence]
    if mediapipe_only:
        filtered = [ex for ex in filtered if ex.get("mediapipe_posture_eligible")]
    if hide_flagged:
        filtered = [ex for ex in filtered if not ex.get("conflict_warnings")]

    # Group exercises by condition (never blindly merge across conditions)
    if not filtered:
        st.info("No exercises match your current search or filters. Try adjusting the filters above.")
    else:
        st.markdown(f"**Showing {len(filtered)} exercise record{'s' if len(filtered) != 1 else ''}**")
        for cond_meta in result["conditions"]:
            cid = cond_meta["condition_id"]
            cond_exercises = [ex for ex in filtered if ex["condition_id"] == cid]
            cond_emoji = get_condition_emoji(cond_meta["condition_name"])
            st.markdown(
                f"#### {cond_emoji} {cond_meta['condition_name']} "
                f"({len(cond_exercises)} matching)"
            )
            if cond_meta.get("short_description"):
                st.caption(cond_meta["short_description"])
            if not cond_exercises:
                st.info("No exercises match the active filters for this condition.")
                continue
            for idx in range(0, len(cond_exercises), 2):
                pair = cond_exercises[idx:idx + 2]
                grid_cols = st.columns(2, gap="medium")
                for col, ex in zip(grid_cols, pair):
                    with col:
                        _render_exercise_card(ex)

    # ── References & Sources ──
    if result["sources"]:
        with st.expander(f"📚 Reference Sources ({len(result['sources'])})"):
            st.markdown("All recommendations are linked to the following medical guidelines and clinical reviews:")
            for src in result["sources"]:
                url = src.get("source_url", "")
                title = src.get("source_title", src["source_id"])
                org = src.get("organisation", "")
                if url:
                    st.markdown(
                        f"- **[{src['source_id']}]** [{title}]({url}) — *{org}* "
                        f"({src.get('source_type', '')})"
                    )
                else:
                    st.markdown(f"- **[{src['source_id']}]** {title} — *{org}*")

    # ── Routine Timer & Download Plan (Preserved Feature) ──
    section_header(
        st, "routine",
        "3. Practice Timer & Download Plan",
        "Pick exercises from the filtered results to time your practice or download a complete reference sheet."
    )

    selectable_pool = filtered if filtered else all_exercises
    option_labels = [
        f"[{ex['exercise_id']}] {ex['exercise_name']} ({ex['condition']})"
        for ex in selectable_pool
    ]
    label_to_ex = {lbl: ex for lbl, ex in zip(option_labels, selectable_pool)}

    chosen_labels = st.multiselect(
        "Exercises to include in timer / download:",
        option_labels,
        placeholder="Select exercises (leave empty to download all matching exercises)",
        key="routine_exercises",
    )

    chosen_exs = [label_to_ex[lbl] for lbl in chosen_labels if lbl in label_to_ex]

    if chosen_exs:
        # Build timer entries ONLY from guideline minute durations; allow user fallback if not specified
        timer_items = []
        has_unprescribed = False
        default_timer_mins = 10
        for ex in chosen_exs:
            mins = extract_starting_minutes(ex.get("suggested_duration"))
            if mins is None:
                has_unprescribed = True
            timer_items.append((ex, mins))

        if has_unprescribed:
            default_timer_mins = st.slider(
                "Custom timer minutes for activities without a guideline-specified minute duration:",
                min_value=1, max_value=30, value=10,
                help="Used only for the stopwatch display when the cited guideline does not specify minutes.",
            )

        timer_data = [
            [
                ex["exercise_name"],
                (mins if mins is not None else default_timer_mins) * 60,
            ]
            for ex, mins in timer_items
        ]
        total_mins = sum(sec // 60 for _, sec in timer_data)

        st.markdown(
            f'<div class="card">'
            f'<div class="num">{total_mins} min</div>'
            f'<div class="muted">{len(chosen_exs)} selected exercise{"s" if len(chosen_exs) != 1 else ""} · '
            f'guideline starting minutes used where specified</div></div>',
            unsafe_allow_html=True,
        )
        components.html(
            TIMER_HTML.replace("__DATA__", json.dumps(timer_data)),
            height=250,
        )

    chosen_ids = [ex["exercise_id"] for ex in chosen_exs] if chosen_exs else None
    report = generate_report(selected, chosen_exercise_ids=chosen_ids, is_adult=True)
    st.download_button(
        "⬇️ Download Reference Plan (.txt)",
        report,
        "yogalign_plan.txt",
        "text/plain",
        use_container_width=True,
    )

    # ── Disclaimer ──
    st.markdown("<br>", unsafe_allow_html=True)
    st.caption(NOTICE)
