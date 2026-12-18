"""
Shared CSS styles for YogAlign.
Premium dark wellness dashboard aesthetic: deep obsidian surfaces, soft sage
atmospheric glassmorphism, and strategic neon-lime accents.
"""

MAIN_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    color-scheme: dark;
    --bg-main: #080A09;
    --bg-secondary: #111412;
    --bg-card: #181C19;
    --bg-elevated: #202622;
    --accent-lime: #C6FF00;
    --accent-sage: #9DB89A;
    --text-main: #F5F7F3;
    --text-secondary: #A1AAA2;
    --border-subtle: rgba(157, 184, 154, 0.14);
    --border-glass: rgba(245, 247, 243, 0.11);
}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', 'DM Sans', system-ui, sans-serif;
    color: var(--text-main);
}

[data-testid="stMain"], section.main {
    scroll-behavior: smooth;
}

.stApp {
    background:
        radial-gradient(ellipse 85% 42% at 50% -8%, rgba(157, 184, 154, 0.15), transparent 68%),
        radial-gradient(circle at 88% 8%, rgba(198, 255, 0, 0.06), transparent 34%),
        radial-gradient(circle at 12% 18%, rgba(157, 184, 154, 0.08), transparent 38%),
        #080A09;
    color: var(--text-main);
}

[data-testid="stHeader"] {
    background: rgba(8, 10, 9, 0.65);
    backdrop-filter: blur(12px);
}

.block-container {
    max-width: 1240px;
    padding-top: 1.25rem;
    padding-bottom: 4.5rem;
}

h1, h2, h3, h4 {
    font-family: 'Space Grotesk', 'Plus Jakarta Sans', sans-serif !important;
    letter-spacing: -0.03em;
    color: var(--text-main);
}

footer { visibility: hidden; }

/* ── Sidebar Navigation ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0D100E 0%, #080A09 100%);
    border-right: 1px solid rgba(157, 184, 154, 0.12);
}

[data-testid="stSidebar"] .block-container {
    padding-top: 1.4rem;
}

[data-testid="stSidebar"] [data-testid="stRadio"] > div[role="radiogroup"] {
    gap: 8px;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: rgba(24, 28, 25, 0.72);
    border: 1px solid rgba(157, 184, 154, 0.12);
    border-radius: 999px;
    padding: 10px 16px !important;
    margin: 0 !important;
    transition: all 0.22s ease;
    cursor: pointer;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #202622;
    border-color: rgba(198, 255, 0, 0.35);
    transform: translateX(3px);
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background: linear-gradient(90deg, rgba(198, 255, 0, 0.16), rgba(157, 184, 154, 0.10));
    border-color: rgba(198, 255, 0, 0.65);
    box-shadow: 0 0 22px rgba(198, 255, 0, 0.12);
}

[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    font-weight: 600;
    font-size: 0.92rem;
    color: var(--text-main);
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p {
    color: #C6FF00;
    font-weight: 700;
}

[data-testid="stSidebar"] [data-testid="stRadio"] input[type="radio"] {
    accent-color: #C6FF00;
}

/* ── Brand ── */
.brand {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 4px;
    animation: rise .7s ease both;
}

.brand-icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 44px;
    height: 44px;
    border-radius: 14px;
    background: rgba(198, 255, 0, 0.12);
    border: 1px solid rgba(198, 255, 0, 0.32);
    font-size: 1.45rem;
    box-shadow: 0 0 22px rgba(198, 255, 0, 0.14);
}

.brand-name {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: clamp(1.9rem, 4vw, 2.7rem);
    line-height: 1;
    letter-spacing: -0.04em;
    color: var(--text-main);
}

.brand-tag {
    color: var(--accent-sage);
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.26em;
    text-transform: uppercase;
    margin: 4px 0 14px 2px;
}

/* ── Upper Atmospheric Bento Hero ── */
.hero {
    position: relative;
    overflow: hidden;
    padding: 36px 38px;
    border-radius: 28px;
    border: 1px solid var(--border-glass);
    background:
        radial-gradient(circle at 72% 20%, rgba(157, 184, 154, 0.24), transparent 52%),
        radial-gradient(circle at 92% 85%, rgba(198, 255, 0, 0.08), transparent 42%),
        linear-gradient(135deg, rgba(46, 55, 48, 0.68) 0%, rgba(24, 28, 25, 0.92) 55%, rgba(17, 20, 18, 0.96) 100%);
    backdrop-filter: blur(20px);
    box-shadow: 0 24px 64px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    animation: rise .8s ease both;
}

.hero-grid-bg {
    position: absolute;
    inset: 0;
    background-image:
        linear-gradient(rgba(157, 184, 154, 0.05) 1px, transparent 1px),
        linear-gradient(90deg, rgba(157, 184, 154, 0.05) 1px, transparent 1px);
    background-size: 42px 42px;
    mask-image: radial-gradient(circle at 75% 40%, rgba(0,0,0,0.85), transparent 72%);
    pointer-events: none;
}

.hero-content {
    position: relative;
    z-index: 2;
}

.eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 5px 12px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.14);
    color: var(--accent-lime);
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-bottom: 10px;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(2.1rem, 4.4vw, 3.45rem);
    line-height: 1.04;
    font-weight: 700;
    margin: 0.35rem 0 0.85rem;
    color: var(--text-main);
}

.hero-title-accent {
    color: var(--accent-lime);
}

.hero-sub {
    color: #D2DAD2;
    font-size: 1.02rem;
    max-width: 720px;
    line-height: 1.65;
}

.pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 7px 14px;
    border-radius: 999px;
    background: rgba(24, 28, 25, 0.72);
    color: var(--text-main);
    border: 1px solid rgba(157, 184, 154, 0.24);
    font-size: 0.78rem;
    font-weight: 600;
    margin: 8px 6px 0 0;
    backdrop-filter: blur(8px);
    transition: border-color .2s, background .2s;
}

.pill:hover {
    border-color: rgba(198, 255, 0, 0.45);
    background: rgba(32, 38, 34, 0.9);
}

/* ── Glass Bento Cards (Hero Right & Stats) ── */
.glass-panel {
    background: rgba(255, 255, 255, 0.06);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 22px;
    padding: 20px 22px;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.25);
    transition: transform .25s ease, border-color .25s ease;
}

.glass-panel:hover {
    transform: translateY(-3px);
    border-color: rgba(198, 255, 0, 0.35);
}

.panel-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
}

.panel-title {
    font-size: 0.88rem;
    font-weight: 600;
    color: #D6DDD6;
}

.corner-arrow {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.12);
    color: var(--text-main);
    font-size: 0.8rem;
}

.bento-metrics {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin: 10px 0 14px;
}

.bento-stat-val {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.75rem;
    font-weight: 700;
    color: var(--text-main);
    line-height: 1.1;
}

.bento-stat-sub {
    font-size: 0.72rem;
    color: var(--accent-lime);
    font-weight: 700;
    vertical-align: super;
    margin-left: 2px;
}

.bento-stat-lbl {
    font-size: 0.76rem;
    color: var(--text-secondary);
    margin-top: 3px;
}

.bar-chart {
    display: flex;
    align-items: flex-end;
    gap: 7px;
    height: 62px;
    padding-top: 8px;
}

.bar-col {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 5px;
    height: 100%;
    justify-content: flex-end;
}

.bar-fill {
    width: 100%;
    border-radius: 999px;
    background: rgba(245, 247, 243, 0.78);
    min-height: 8px;
    transition: height .35s ease, background .25s ease;
}

.bar-fill.lime {
    background: var(--accent-lime);
    box-shadow: 0 0 14px rgba(198, 255, 0, 0.35);
}

.bar-lbl {
    font-size: 0.64rem;
    color: var(--text-secondary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 100%;
}

/* ── Section Headers ── */
.sec {
    margin: 44px 0 16px;
    scroll-margin-top: 80px;
}

.sec h2 {
    font-size: clamp(1.45rem, 2.8vw, 2rem);
    margin: 0 0 4px;
    color: var(--text-main);
}

.muted {
    color: var(--text-secondary);
    font-size: 0.92rem;
    line-height: 1.6;
}

/* ── Lower Dark Cards ── */
.card {
    background: linear-gradient(160deg, #181C19 0%, #111412 100%);
    border: 1px solid var(--border-subtle);
    border-radius: 22px;
    padding: 22px 24px;
    height: 100%;
    transition: transform .25s ease, border-color .25s ease, box-shadow .25s ease, background .25s ease;
}

.card:hover {
    transform: translateY(-4px);
    background: linear-gradient(160deg, #202622 0%, #151916 100%);
    border-color: rgba(198, 255, 0, 0.36);
    box-shadow: 0 16px 36px rgba(0, 0, 0, 0.42);
}

.card h4 {
    margin: 8px 0 6px;
    color: var(--text-main);
    font-size: 1.04rem;
}

.num {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.85rem;
    font-weight: 700;
    color: var(--accent-lime);
    line-height: 1.1;
}

/* ── Feature Cards ── */
.feature-card {
    position: relative;
    background: linear-gradient(160deg, #181C19 0%, #111412 100%);
    border: 1px solid var(--border-subtle);
    border-radius: 24px;
    padding: 30px 28px;
    text-align: left;
    transition: transform .28s ease, border-color .28s ease, box-shadow .28s ease, background .28s ease;
}

.feature-card:hover {
    transform: translateY(-5px);
    background: linear-gradient(160deg, #202622 0%, #161A17 100%);
    border-color: rgba(198, 255, 0, 0.48);
    box-shadow: 0 20px 44px rgba(0, 0, 0, 0.48);
}

.feature-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 14px;
}

.feature-icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 54px;
    height: 54px;
    border-radius: 16px;
    background: rgba(198, 255, 0, 0.10);
    border: 1px solid rgba(198, 255, 0, 0.25);
    font-size: 1.75rem;
}

.feature-title {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 1.24rem;
    color: var(--text-main);
    margin: 6px 0 8px;
}

.feature-desc {
    color: var(--text-secondary);
    font-size: 0.92rem;
    line-height: 1.6;
}

/* ── Filter Strip (Screenshot-inspired dark horizontal bar) ── */
.filter-strip {
    background: #111412;
    border: 1px solid rgba(157, 184, 154, 0.14);
    border-radius: 20px;
    padding: 16px 20px 10px;
    margin: 12px 0 18px;
}

/* ── Exercise Cards ── */
.ex-card {
    border: 1px solid rgba(157, 184, 154, 0.16);
    border-radius: 22px;
    padding: 22px 24px;
    margin: 14px 0 8px;
    background: linear-gradient(160deg, #181C19 0%, #111412 100%);
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.26);
    transition: transform .22s ease, border-color .22s ease, background .22s ease;
}

.ex-card:hover {
    transform: translateY(-2px);
    background: linear-gradient(160deg, #202622 0%, #151916 100%);
    border-color: rgba(198, 255, 0, 0.42);
}

.ex-top {
    display: flex;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    align-items: center;
}

.ex-name {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    color: var(--text-main);
    font-size: 1.1rem;
}

.ex-emoji {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 38px;
    height: 38px;
    border-radius: 12px;
    background: #202622;
    border: 1px solid rgba(157, 184, 154, 0.2);
    font-size: 1.25rem;
    margin-right: 10px;
    vertical-align: middle;
}

.ex-condition {
    color: var(--accent-sage);
    font-size: 0.78rem;
    font-weight: 600;
    padding: 5px 12px;
    border-radius: 999px;
    background: rgba(157, 184, 154, 0.10);
    border: 1px solid rgba(157, 184, 154, 0.2);
}

.ex-desc {
    color: var(--text-secondary);
    font-size: 0.92rem;
    margin-top: 10px;
    line-height: 1.58;
}

.badge-row {
    display: flex;
    flex-wrap: wrap;
    gap: 7px;
    margin-top: 12px;
}

.badge {
    display: inline-block;
    padding: 4px 11px;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 600;
    border: 1px solid rgba(157, 184, 154, 0.18);
    background: #202622;
    color: #D5DDD5;
}

.badge-guideline {
    background: rgba(198, 255, 0, 0.12);
    color: #D9FF4D;
    border-color: rgba(198, 255, 0, 0.35);
}

.badge-research {
    background: rgba(157, 184, 154, 0.16);
    color: #C7DEC4;
    border-color: rgba(157, 184, 154, 0.36);
}

.badge-general {
    background: rgba(161, 170, 162, 0.12);
    color: #D1D7D2;
    border-color: rgba(161, 170, 162, 0.28);
}

.badge-emerging {
    background: rgba(251, 191, 36, 0.13);
    color: #FDE68A;
    border-color: rgba(251, 191, 36, 0.34);
}

.badge-mp {
    background: rgba(198, 255, 0, 0.15);
    color: #C6FF00;
    border-color: rgba(198, 255, 0, 0.45);
}

.badge-conflict {
    background: rgba(239, 68, 68, 0.16);
    color: #FCA5A5;
    border-color: rgba(239, 68, 68, 0.45);
}

/* ── Posture & Circular Ring Gauge ── */
.ok { color: #C6FF00; font-weight: 700; }
.adj { color: #fbbf24; font-weight: 700; }

.score-ring-wrap {
    display: flex;
    align-items: center;
    gap: 20px;
    flex-wrap: wrap;
}

.score-ring {
    position: relative;
    width: 108px;
    height: 108px;
    flex-shrink: 0;
}

.score-ring svg {
    transform: rotate(-90deg);
    width: 108px;
    height: 108px;
}

.score-ring-val {
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 1.55rem;
    color: var(--text-main);
    line-height: 1;
}

.score-ring-sub {
    font-size: 0.64rem;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-top: 3px;
}

.score {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.8rem;
    font-weight: 700;
    color: var(--accent-lime);
    line-height: 1;
}

.bar {
    height: 8px;
    border-radius: 99px;
    background: rgba(161, 170, 162, 0.18);
    overflow: hidden;
    margin: 12px 0;
}

.bar i {
    display: block;
    height: 100%;
    border-radius: 99px;
    background: linear-gradient(90deg, #9DB89A, #C6FF00);
    transition: width .5s ease;
}

/* ── Pose Info Card ── */
.pose-info {
    background: linear-gradient(160deg, #181C19 0%, #111412 100%);
    border: 1px solid rgba(157, 184, 154, 0.22);
    border-radius: 22px;
    padding: 24px 26px;
}

.pose-name {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 1.35rem;
    color: var(--text-main);
}

.pose-sanskrit {
    color: var(--accent-lime);
    font-size: 0.84rem;
    font-weight: 600;
    margin-bottom: 10px;
}

/* ── Status Indicator ── */
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 7px 14px;
    border-radius: 999px;
    background: #181C19;
    border: 1px solid rgba(157, 184, 154, 0.2);
    font-size: 0.85rem;
    font-weight: 600;
}

.status-dot {
    display: inline-block;
    width: 9px;
    height: 9px;
    border-radius: 50%;
    margin-right: 6px;
}

.status-active {
    background: #C6FF00;
    box-shadow: 0 0 10px rgba(198, 255, 0, 0.65);
    animation: pulse 2s infinite;
}

.status-inactive { background: #ef4444; }
.status-waiting { background: #fbbf24; }

/* ── About Page ── */
.team-card {
    background: linear-gradient(160deg, #181C19 0%, #111412 100%);
    border: 1px solid var(--border-subtle);
    border-radius: 20px;
    padding: 20px;
    text-align: center;
    transition: transform .25s ease, border-color .25s ease, background .25s ease;
}

.team-card:hover {
    transform: translateY(-4px);
    background: #202622;
    border-color: rgba(198, 255, 0, 0.35);
}

/* ── Buttons (Pill CTA in Neon Lime) ── */
div.stButton > button, .stDownloadButton button {
    border-radius: 999px !important;
    border: 1px solid rgba(198, 255, 0, 0.65) !important;
    background: #C6FF00 !important;
    color: #080A09 !important;
    font-weight: 700 !important;
    padding: 0.55rem 1.25rem !important;
    transition: transform .2s ease, box-shadow .2s ease, background .2s ease !important;
}

div.stButton > button:hover, .stDownloadButton button:hover {
    transform: translateY(-2px);
    background: #D4FF38 !important;
    box-shadow: 0 8px 26px rgba(198, 255, 0, 0.24) !important;
    border-color: #C6FF00 !important;
    color: #080A09 !important;
}

/* ── Streamlit Native Inputs & Expanders Override ── */
[data-baseweb="select"] > div,
[data-baseweb="input"] > div {
    background-color: #181C19 !important;
    border-color: rgba(157, 184, 154, 0.22) !important;
    border-radius: 14px !important;
    color: var(--text-main) !important;
}

[data-baseweb="select"] > div:focus-within,
[data-baseweb="input"] > div:focus-within {
    border-color: rgba(198, 255, 0, 0.55) !important;
    box-shadow: 0 0 0 1px rgba(198, 255, 0, 0.25) !important;
}

[data-baseweb="tag"] {
    background-color: #202622 !important;
    border: 1px solid rgba(198, 255, 0, 0.35) !important;
    border-radius: 999px !important;
    color: var(--text-main) !important;
}

[data-testid="stExpander"] {
    background: #111412 !important;
    border: 1px solid rgba(157, 184, 154, 0.16) !important;
    border-radius: 18px !important;
    overflow: hidden;
}

[data-testid="stExpander"] summary {
    font-weight: 600 !important;
    color: var(--text-main) !important;
}

[data-testid="stExpander"] summary:hover {
    color: #C6FF00 !important;
}

/* ── Source Tag ── */
.source-link {
    display: inline-block;
    padding: 5px 12px;
    border-radius: 999px;
    background: rgba(157, 184, 154, 0.12);
    color: #C6FF00;
    font-size: 0.78rem;
    font-weight: 600;
    margin: 4px 6px 4px 0;
    text-decoration: none;
    border: 1px solid rgba(198, 255, 0, 0.25);
    transition: .2s;
}

.source-link:hover {
    background: rgba(198, 255, 0, 0.18);
    color: #F5F7F3;
}

/* ── Animations ── */
@keyframes rise {
    from { opacity: 0; transform: translateY(14px); }
    to { opacity: 1; transform: none; }
}

@keyframes reveal {
    from { opacity: 0; transform: translateY(32px) scale(.98); }
    to { opacity: 1; transform: none; }
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.45; }
}

@supports (animation-timeline: view()) {
    .reveal {
        animation: reveal linear both;
        animation-timeline: view();
        animation-range: entry 0% entry 45%;
    }
}

@media (prefers-reduced-motion: reduce) {
    .brand, .reveal, .hero { animation: none !important; }
    .card, .ex-card, .feature-card, .glass-panel { transition: none; }
}
</style>
"""


def inject_styles(st):
    """Inject the shared CSS styles into the Streamlit page."""
    st.markdown(MAIN_CSS, unsafe_allow_html=True)


def section_header(st, anchor, title, subtitle=""):
    """Render a section header with anchor."""
    st.markdown(
        f'<div class="sec reveal" id="{anchor}">'
        f'<h2>{title}</h2>'
        f'<div class="muted">{subtitle}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
