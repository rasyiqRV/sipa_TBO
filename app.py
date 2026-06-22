import streamlit as st
from datetime import datetime
from engine import SIPABotEngine
import base64
import os


def _img_uri(path: str):
    """Return a base64 data URI for a local image, or None if missing."""
    try:
        with open(path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        ext = os.path.splitext(path)[1].lstrip(".").lower()
        mime = "image/svg+xml" if ext == "svg" else f"image/{'jpeg' if ext in ('jpg', 'jpeg') else ext}"
        return f"data:{mime};base64,{data}"
    except Exception:
        return None

st.set_page_config(
    page_title="SIPA BOT",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Fraunces:opsz,wght@9..144,500;9..144,600&display=swap');

:root {
    --bg: #f4f7fb;
    --surface: #ffffff;
    --ink: #14253c;
    --muted: #5e6e85;
    --soft: #8595ac;
    --line: #e6ecf4;
    --primary: #1b5e9c;
    --primary-deep: #123f6b;
    --accent: #2f80ed;
    --tint: #eef4fc;
}

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg);
    color: var(--ink);
    font-family: 'Inter', sans-serif;
    overflow-x: hidden;
}

#MainMenu, footer { visibility: hidden; }
[data-testid="stHeader"] { background-color: transparent !important; }
[data-testid="stHeaderActionElements"] { display: none !important; }
[data-testid="stDecoration"] { display: none; }
section[data-testid="stSidebar"] > div:first-child { padding-top: 1rem; }

::-webkit-scrollbar { width: 8px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #cdd8e6; border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: #b4c2d6; }

/* ---------- HERO ---------- */
.hero-section {
    background: linear-gradient(160deg, #ffffff 0%, #eef4fc 100%);
    border-radius: 28px;
    padding: 4.5rem 3rem 4rem;
    text-align: center;
    position: relative;
    overflow: hidden;
    border: 1px solid var(--line);
    box-shadow: 0 24px 60px -28px rgba(18,63,107,0.25);
    margin-bottom: 2.5rem;
}
.hero-section::before {
    content: '';
    position: absolute;
    width: 520px; height: 520px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(47,128,237,0.10) 0%, transparent 70%);
    top: -240px; left: 50%; transform: translateX(-50%);
    pointer-events: none;
}
.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    background: var(--tint);
    border: 1px solid rgba(47,128,237,0.22);
    color: var(--primary);
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    padding: 0.45rem 1.1rem;
    border-radius: 100px;
    margin-bottom: 1.75rem;
}
.hero-badge::before { content: ''; width: 7px; height: 7px; border-radius: 50%; background: var(--accent); }
.hero-title {
    font-family: 'Fraunces', serif;
    font-size: clamp(2.5rem, 6vw, 4.25rem);
    font-weight: 600;
    line-height: 1.08;
    letter-spacing: -0.02em;
    color: var(--ink);
    margin-bottom: 0.6rem;
}
.hero-title span { color: var(--primary); }
.hero-subtitle-tag {
    font-size: 0.92rem;
    color: var(--primary);
    font-weight: 600;
    letter-spacing: 0.04em;
    margin-bottom: 1.25rem;
}
.hero-desc {
    font-size: 1.08rem;
    line-height: 1.75;
    color: var(--muted);
    max-width: 2000px;
    margin: 0 3rem 2.5rem;
}

/* ---------- STATS ---------- */
.stats-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1.25rem; margin: 2.25rem 0 0; }
.stat-card {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 1.6rem 1rem;
    text-align: center;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.stat-card:hover { transform: translateY(-4px); box-shadow: 0 18px 40px -24px rgba(18,63,107,0.35); }
.stat-number { font-family: 'Fraunces', serif; font-size: 2.1rem; font-weight: 600; color: var(--primary); line-height: 1; margin-bottom: 0.45rem; }
.stat-label { font-size: 0.74rem; color: var(--soft); font-weight: 600; text-transform: uppercase; letter-spacing: 0.08em; }

/* ---------- SECTION ---------- */
.section-title { font-family: 'Fraunces', serif; font-size: 2rem; font-weight: 600; color: var(--ink); text-align: center; margin-bottom: 0.4rem; }
.section-title span { color: var(--primary); }
.section-sub { text-align: center; color: var(--soft); font-size: 0.98rem; margin-bottom: 2.25rem; }

/* ---------- FEATURES ---------- */
/* ---------- FEATURES ---------- */
.features-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.35rem; margin-bottom: 1rem; }
.feature-card {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 2rem 1.6rem;
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
}
.feature-card:hover { transform: translateY(-6px); border-color: rgba(47,128,237,0.35); box-shadow: 0 24px 50px -28px rgba(18,63,107,0.4); }
.feature-ico {
    width: 54px; height: 54px; border-radius: 15px;
    background: linear-gradient(150deg, var(--tint), #ffffff);
    border: 1px solid var(--line);
    color: var(--primary);
    display: flex; align-items: center; justify-content: center;
    margin-bottom: 1.25rem;
    transition: background 0.22s ease, color 0.22s ease, border-color 0.22s ease;
}
.feature-card:hover .feature-ico { background: linear-gradient(150deg, var(--primary), var(--primary-deep)); color: #ffffff; border-color: transparent; }
.feature-ico svg { width: 26px; height: 26px; }
.feature-title { font-size: 1.06rem; font-weight: 700; color: var(--ink); margin-bottom: 0.55rem; }
.feature-desc { font-size: 0.88rem; color: var(--muted); line-height: 1.6; }

/* ---------- SIDEBAR ---------- */
[data-testid="stSidebar"] {
    background: var(--surface);
    border-right: 1px solid var(--line);
}
.sidebar-logo { padding: 0.75rem 0.5rem 0.5rem; display: flex; align-items: center; gap: 0.75rem; }
.sidebar-mark {
    width: 42px; height: 42px; flex-shrink: 0;
    border-radius: 12px;
    background: linear-gradient(145deg, var(--primary), var(--primary-deep));
    color: #fff; font-weight: 800; font-size: 0.95rem;
    display: flex; align-items: center; justify-content: center;
    letter-spacing: 0.02em;
}
.sidebar-logo h2 { font-family: 'Fraunces', serif; color: var(--ink); font-size: 1.25rem; font-weight: 600; line-height: 1; }
.sidebar-logo p { color: var(--soft); font-size: 0.72rem; margin-top: 0.25rem; }
.sidebar-divider { height: 1px; background: var(--line); margin: 1rem 0; }
.sidebar-section-title { font-size: 0.68rem; font-weight: 700; color: var(--soft); text-transform: uppercase; letter-spacing: 0.12em; margin: 1rem 0 0.6rem; padding: 0 0.35rem; }
.sidebar-item { background: var(--tint); border: 1px solid var(--line); border-radius: 10px; padding: 0.6rem 0.85rem; margin-bottom: 0.45rem; font-size: 0.82rem; color: var(--muted); }
.sidebar-item strong { color: var(--ink); font-weight: 600; }
.state-badge { display: inline-block; background: #fff; border: 1px solid rgba(47,128,237,0.3); color: var(--primary); font-size: 0.72rem; font-weight: 600; padding: 0.18rem 0.55rem; border-radius: 6px; font-family: 'SF Mono', monospace; margin-top: 0.35rem; }

/* ---------- LAYOUT ---------- */
.stChatMessage { max-width: 850px; margin: auto; }
.block-container { max-width: 1040px !important; padding-top: 2rem; padding-bottom: 150px; }

/* ---------- CHAT BUBBLES ---------- */
[data-testid="stChatMessage"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 1rem 1.15rem;
    box-shadow: 0 8px 24px -20px rgba(18,63,107,0.35);
}
[data-testid="stChatMessage"] p { color: var(--ink); }

/* ---------- CHAT INPUT ---------- */
[data-testid="stChatInput"] { max-width: 850px !important; margin: 0 auto !important; padding-bottom: 2px !important; }
[data-testid="stChatInput"] > div { border-radius: 16px !important; border: 1px solid var(--line) !important; background: var(--surface) !important; box-shadow: 0 12px 32px -16px rgba(18,63,107,0.35) !important; }
[data-testid="stChatInput"] textarea { color: var(--ink) !important; }
[data-testid="stChatInput"]::after { content: "SIPA BOT memproses bahasa menggunakan FSM & Regex. Harap periksa kembali keakuratan informasi."; display: block; text-align: center; color: var(--soft); font-size: 0.72rem; margin-top: 8px; margin-bottom: 4px; font-weight: 500; letter-spacing: 0.02em; }
div[data-testid="stChatInputContainer"] { background: transparent !important; }

/* ---------- BUTTONS ---------- */
.stButton > button { background: var(--primary) !important; color: #ffffff !important; border: none !important; border-radius: 11px !important; font-weight: 600 !important; font-size: 0.86rem !important; padding: 0.6rem 1.4rem !important; transition: all 0.2s ease !important; font-family: 'Inter', sans-serif !important; box-shadow: 0 10px 24px -12px rgba(27,94,156,0.6) !important; }
.stButton > button:hover { background: var(--primary-deep) !important; transform: translateY(-2px) !important; box-shadow: 0 14px 30px -12px rgba(18,63,107,0.6) !important; }

/* ===================== LANDING ENHANCEMENTS ===================== */

/* ---------- Animations ---------- */
@keyframes fadeUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: none; } }
@keyframes floatY { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-22px); } }
@keyframes floatY2 { 0%,100% { transform: translateY(0); } 50% { transform: translateY(18px); } }
@keyframes pulseDot { 0% { box-shadow: 0 0 0 0 rgba(47,128,237,0.45); } 70% { box-shadow: 0 0 0 8px rgba(47,128,237,0); } 100% { box-shadow: 0 0 0 0 rgba(47,128,237,0); } }
@keyframes shimmer { 0% { background-position: 0% 50%; } 100% { background-position: 200% 50%; } }

.anim { opacity: 0; animation: fadeUp 0.7s cubic-bezier(0.2,0.7,0.2,1) forwards; }
.d1 { animation-delay: 0.05s; } .d2 { animation-delay: 0.15s; } .d3 { animation-delay: 0.28s; }
.d4 { animation-delay: 0.42s; } .d5 { animation-delay: 0.56s; } .d6 { animation-delay: 0.7s; }

/* ---------- Hero upgrades ---------- */
.hero-section { padding: 5rem 3rem 4.25rem; }
.hero-orb { position: absolute; border-radius: 50%; filter: blur(8px); pointer-events: none; z-index: 0; opacity: 0.8; }
.hero-orb.a { width: 150px; height: 150px; background: radial-gradient(circle, rgba(47,128,237,0.16), transparent 70%); top: 14%; left: 7%; animation: floatY 7s ease-in-out infinite; }
.hero-orb.b { width: 150px; height: 150px; background: radial-gradient(circle, rgba(47,128,237,0.16), transparent 70%); top: 14%; right: 7%; animation: floatY2 7s ease-in-out infinite; }
.hero-section > *:not(.hero-orb) { position: relative; z-index: 1; }
.hero-badge::before { animation: pulseDot 2.2s ease-out infinite; }
.hero-title { font-size: clamp(2.6rem, 6.5vw, 4.75rem); margin-bottom: 0.7rem; }
.hero-title span {
    background: linear-gradient(100deg, var(--primary) 0%, var(--accent) 50%, var(--primary) 100%);
    background-size: 200% auto;
    -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent; color: transparent;
    animation: shimmer 4.5s linear infinite;
}
.trust-row { display: flex; flex-wrap: wrap; justify-content: center; gap: 0.6rem; margin-top: 0.25rem; }
.trust-pill { display: inline-flex; align-items: center; gap: 0.5rem; background: var(--surface); border: 1px solid var(--line); color: var(--muted); font-size: 0.8rem; font-weight: 500; padding: 0.45rem 0.95rem; border-radius: 100px; box-shadow: 0 6px 16px -12px rgba(18,63,107,0.4); }
.trust-pill::before { content: ''; width: 6px; height: 6px; border-radius: 50%; background: var(--accent); }

/* ---------- Section eyebrow ---------- */
.section-eyebrow { display: block; text-align: center; color: var(--accent); font-size: 0.74rem; font-weight: 700; letter-spacing: 0.18em; text-transform: uppercase; margin: 0.5rem 0; }

/* ---------- Feature card entrance ---------- */
.feature-card { opacity: 0; animation: fadeUp 0.6s ease forwards; }
.features-grid .feature-card:nth-child(1) { animation-delay: 0.05s; }
.features-grid .feature-card:nth-child(2) { animation-delay: 0.13s; }
.features-grid .feature-card:nth-child(3) { animation-delay: 0.21s; }
.features-grid .feature-card:nth-child(4) { animation-delay: 0.29s; }
.features-grid .feature-card:nth-child(5) { animation-delay: 0.37s; }
.features-grid .feature-card:nth-child(6) { animation-delay: 0.45s; }

/* ---------- How it works ---------- */
.steps-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1.15rem; margin-bottom: 1rem; }
.step-card { position: relative; background: var(--surface); border: 1px solid var(--line); border-radius: 18px; padding: 1.8rem 1.4rem; opacity: 0; animation: fadeUp 0.6s ease forwards; transition: transform 0.25s ease, box-shadow 0.25s ease; }
.steps-grid .step-card:nth-child(1) { animation-delay: 0.05s; }
.steps-grid .step-card:nth-child(2) { animation-delay: 0.16s; }
.steps-grid .step-card:nth-child(3) { animation-delay: 0.27s; }
.steps-grid .step-card:nth-child(4) { animation-delay: 0.38s; }
.step-card:hover { transform: translateY(-5px); box-shadow: 0 24px 50px -28px rgba(18,63,107,0.4); }
.step-num { width: 42px; height: 42px; border-radius: 13px; display: flex; align-items: center; justify-content: center; font-family: 'Fraunces', serif; font-weight: 600; font-size: 1.15rem; color: #fff; background: linear-gradient(145deg, var(--primary), var(--primary-deep)); margin-bottom: 1.1rem; box-shadow: 0 10px 22px -10px rgba(27,94,156,0.7); }
.step-title { font-size: 1.02rem; font-weight: 700; color: var(--ink); margin-bottom: 0.5rem; }
.step-desc { font-size: 0.86rem; color: var(--muted); line-height: 1.6; }

/* ---------- CTA band ---------- */
.cta-band { position: relative; overflow: hidden; background: linear-gradient(135deg, var(--primary-deep) 0%, var(--primary) 100%); border-radius: 24px; padding: 3.25rem 2.5rem; text-align: center; margin: 1.5rem 0 2.5rem; box-shadow: 0 32px 64px -32px rgba(18,63,107,0.65); }
.cta-band::before { content: ''; position: absolute; width: 400px; height: 400px; border-radius: 50%; background: radial-gradient(circle, rgba(255,255,255,0.13), transparent 70%); top: -190px; right: -70px; }
.cta-band::after { content: ''; position: absolute; width: 280px; height: 280px; border-radius: 50%; background: radial-gradient(circle, rgba(47,128,237,0.25), transparent 70%); bottom: -160px; left: -50px; }
.cta-inner { position: relative; z-index: 1; }
.cta-title { font-family: 'Fraunces', serif; font-size: clamp(1.6rem, 3vw, 2.1rem); font-weight: 600; color: #fff; margin-bottom: 0.7rem; }
.cta-desc { color: rgba(255,255,255,0.85); font-size: 1.02rem; max-width: 1000px; margin: 0 0 0 auto; text-align: right; line-height: 1.65; }


/* ---------- Footer ---------- */
.landing-footer { text-align: center; color: var(--soft); font-size: 0.8rem; line-height: 1.7; padding: 1.75rem 0 0.5rem; border-top: 1px solid var(--line); margin-top: 0.5rem; }
.landing-footer strong { color: var(--muted); font-weight: 600; }

/* ---------- WELCOME SPLASH ---------- */
.welcome-splash {
    position: relative;
    min-height: 100vh;
    width: 100vw;
    margin-left: calc(50% - 50vw);
    margin-right: calc(50% - 50vw);
    margin-top: -2rem;
    margin-bottom: 2.5rem;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    background: radial-gradient(ellipse at 50% 40%, #ffffff 0%, #f3f7fc 100%);
    overflow: hidden;
}
.batik-top {
    position: absolute; top: 0; left: 0; width: 100%;
    height: clamp(120px, 22vh, 240px);
    line-height: 0; z-index: 0; overflow: hidden;
    background-repeat: repeat-x;
    background-position: 0 top;
    background-size: auto 100%;
    animation: bgDrift 30s linear infinite;
}
.batik-wave { width: 200%; height: 100%; animation: waveDrift 24s linear infinite; }
.batik-wave svg { width: 100%; height: 100%; display: block; }
@keyframes waveDrift { from { transform: translateX(0); } to { transform: translateX(-50%); } }
@keyframes bgDrift { from { background-position-x: 0; } to { background-position-x: -1024px; } }

.splash-particles { position: absolute; inset: 0; z-index: 1; pointer-events: none; overflow: hidden; }
.particle { position: absolute; border-radius: 50%; bottom: 14%; opacity: 0; }
@keyframes floatP {
    0% { transform: translateY(40px) scale(0.7); opacity: 0; }
    15% { opacity: 0.85; }
    85% { opacity: 0.5; }
    100% { transform: translateY(-190px) scale(1.15); opacity: 0; }
}

.welcome-center { position: relative; z-index: 2; padding: 0 1rem; }
.welcome-center::before {
    content: ''; position: absolute; inset: -30% -15%; z-index: -1;
    background: radial-gradient(ellipse at center, rgba(47,128,237,0.14), transparent 62%);
    animation: glowPulse 5.5s ease-in-out infinite;
}
@keyframes glowPulse { 0%,100% { opacity: 0.45; transform: scale(1); } 50% { opacity: 0.9; transform: scale(1.08); } }

.welcome-pre { font-weight: 800; letter-spacing: 0.34em; font-size: clamp(1rem, 2.6vw, 1.7rem); color: var(--primary); margin-bottom: 0.1rem; animation: prePulse 4.5s ease-in-out infinite; }
@keyframes prePulse { 0%,100% { opacity: 0.8; letter-spacing: 0.34em; } 50% { opacity: 1; letter-spacing: 0.42em; } }

.welcome-main {
    font-weight: 900; font-size: clamp(4.5rem, 17vw, 11rem); line-height: 0.88; letter-spacing: 0.01em;
    background: linear-gradient(100deg, #16335a 0%, #1b5e9c 28%, #e3c277 50%, #1b5e9c 72%, #16335a 100%);
    background-size: 220% auto;
    -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent; color: transparent;
    animation: shineText 6s linear infinite, breathe 6.5s ease-in-out infinite;
}
@keyframes shineText { to { background-position: 220% center; } }
@keyframes breathe { 0%,100% { transform: scale(1); } 50% { transform: scale(1.025); } }

.welcome-sub { font-weight: 700; font-size: clamp(0.95rem, 2.1vw, 1.45rem); color: var(--primary); margin-top: 0.5rem; }

.gunungan { position: absolute; bottom: 0; width: clamp(130px, 17vw, 260px); z-index: 1; transform-origin: bottom center; }
.gunungan svg, .gunungan img { width: 100%; height: auto; display: block; }
.gunungan-left { left: 2rem; animation: swayL 6s ease-in-out infinite, goldGlow 4.5s ease-in-out infinite; }
.gunungan-right { right: 2rem; animation: swayR 6s ease-in-out infinite, goldGlow 4.5s ease-in-out infinite; }
@keyframes swayL { 0%,100% { transform: rotate(-2.4deg); } 50% { transform: rotate(2.4deg); } }
@keyframes swayR { 0%,100% { transform: scaleX(-1) rotate(-2.4deg); } 50% { transform: scaleX(-1) rotate(2.4deg); } }
@keyframes goldGlow { 0%,100% { filter: drop-shadow(0 8px 16px rgba(181,138,53,0.22)); } 50% { filter: drop-shadow(0 10px 28px rgba(227,194,119,0.55)); } }

@media (prefers-reduced-motion: reduce) {
    .batik-top, .batik-wave, .gunungan-left, .gunungan-right, .welcome-main, .welcome-pre,
    .welcome-center::before, .particle, .scroll-cue { animation: none !important; }
}
.scroll-cue { position: absolute; bottom: 1.4rem; left: 50%; transform: translateX(-50%); z-index: 2; display: flex; flex-direction: column; align-items: center; gap: 0.3rem; color: var(--soft); font-size: 0.72rem; font-weight: 700; letter-spacing: 0.14em; text-transform: uppercase; animation: bobble 1.8s ease-in-out infinite; }
.scroll-cue svg { width: 22px; height: 22px; }
@keyframes bobble { 0%,100% { transform: translate(-50%, 0); } 50% { transform: translate(-50%, 9px); } }

/* ---------- SCROLL-DRIVEN REVEAL (progressive enhancement) ---------- */
@keyframes revealUp { from { opacity: 0; transform: translateY(70px); } to { opacity: 1; transform: none; } }
@keyframes splashOut { to { opacity: 0; transform: translateY(-70px) scale(0.985); } }

@supports (animation-timeline: view()) {
    .reveal {
        opacity: 0;
        animation: revealUp 0.9s cubic-bezier(0.2,0.7,0.2,1) both;
        animation-timeline: view();
        animation-range: entry 0% entry 55%;
    }
}
@supports (animation-timeline: scroll()) {
    .welcome-splash {
        animation: splashOut linear both;
        animation-timeline: scroll(nearest);
        animation-range: 0 85vh;
    }
}

/* ---------- Responsive ---------- */
@media (max-width: 900px) {
    .stats-grid { grid-template-columns: repeat(2, 1fr); }
    .features-grid { grid-template-columns: 1fr; }
    .steps-grid { grid-template-columns: repeat(2, 1fr); }
}
</style>
""", unsafe_allow_html=True)


def init_session():
    if "page" not in st.session_state:
        st.session_state.page = "landing"
    if "bot" not in st.session_state:
        st.session_state.bot = SIPABotEngine()
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session_start" not in st.session_state:
        st.session_state.session_start = datetime.now().strftime("%d %b %Y, %H:%M")


init_session()

with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <div class="sidebar-mark">SIPA</div>
        <div>
            <h2>SIPA BOT</h2>
            <p>Sistem Informasi Pelayanan Administrasi</p>
        </div>
    </div>
    <div class="sidebar-divider"></div>
    """, unsafe_allow_html=True)

    if st.session_state.page == "chat":
        state_name = st.session_state.bot.fsm.get_state_name()
        st.markdown(f"""
        
        """, unsafe_allow_html=True)

        total_msg = len(st.session_state.messages)
        user_msg = sum(1 for m in st.session_state.messages if m["role"] == "user")
        st.markdown(f"""
        <div class="sidebar-section-title">Sesi Ini</div>
        <div class="sidebar-item">Mulai: <strong>{st.session_state.session_start}</strong></div>
        <div class="sidebar-item">Total pesan: <strong>{total_msg}</strong></div>
        <div class="sidebar-item">Pesan Anda: <strong>{user_msg}</strong></div>
        """, unsafe_allow_html=True)
        st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="sidebar-section-title">Layanan Tersedia</div>
    <div class="sidebar-item">KTP / e-KTP</div>
    <div class="sidebar-item">Kartu Keluarga (KK)</div>
    <div class="sidebar-item">Akta Kelahiran</div>
    <div class="sidebar-item">Surat Pindah</div>
    <div class="sidebar-item">Pengaduan Masyarakat</div>
    <div class="sidebar-item">Cek Status Layanan</div>
    <div class="sidebar-item">FAQ & Informasi</div>
    <div class="sidebar-divider"></div>
    """, unsafe_allow_html=True)

    if st.session_state.page == "chat":
        if st.button("Kembali ke Beranda", use_container_width=True):
            st.session_state.page = "landing"
            st.rerun()
        if st.button("Reset Percakapan", use_container_width=True):
            st.session_state.bot = SIPABotEngine()
            st.session_state.messages = []
            st.session_state.session_start = datetime.now().strftime("%d %b %Y, %H:%M")
            st.rerun()
    else:
        if st.button("Mulai Chat Sekarang", use_container_width=True):
            st.session_state.page = "chat"
            st.rerun()

    st.markdown("""
    <div style="text-align:center; margin-top:2rem; color:#4a6080; font-size:0.72rem;">
        SIPA BOT v1.0<br>Powered by FSM + Regex
    </div>
    """, unsafe_allow_html=True)


def render_landing():
    awan = _img_uri("assets/awan.png")
    wayang = _img_uri("assets/wayang.png")

    if awan:
        batik_top = f'<div class="batik-top" style="background-image:url({awan});"></div>'
    else:
        b1 = "q -60,78 -120,0 " * 24
        b2 = "q -60,72 -120,0 " * 24
        b3 = "q -60,64 -120,0 " * 24
        batik_top = (
            '<div class="batik-top"><div class="batik-wave">'
            '<svg viewBox="0 0 2880 230" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">'
            f'<path fill="#a9c8ec" d="M2880,0 L2880,90 {b1}L0,0 Z"/>'
            f'<path fill="#2f6fb0" d="M2880,0 L2880,125 {b2}L0,0 Z"/>'
            f'<path fill="#16335a" d="M2880,0 L2880,158 {b3}L0,0 Z"/>'
            '</svg></div></div>'
        )

    if wayang:
        gun_left = f'<div class="gunungan gunungan-left"><img src="{wayang}" alt=""/></div>'
        gun_right = f'<div class="gunungan gunungan-right"><img src="{wayang}" alt=""/></div>'
    else:
        _gun = (
            '<svg viewBox="0 0 200 340" fill="none" xmlns="http://www.w3.org/2000/svg">'
            '<defs><linearGradient id="gld" x1="0" y1="0" x2="0.3" y2="1">'
            '<stop offset="0" stop-color="#f0d99a"/><stop offset="0.5" stop-color="#d4a949"/><stop offset="1" stop-color="#a9781f"/>'
            '</linearGradient></defs>'
            '<path d="M100,6 C112,46 132,74 146,108 C160,144 164,196 150,246 C142,284 122,314 100,326 C78,314 58,284 50,246 C36,196 40,144 54,108 C68,74 88,46 100,6 Z" fill="url(#gld)"/>'
            '<g stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" opacity="0.9" fill="none">'
            '<path d="M100,40 L100,300"/>'
            '<circle cx="100" cy="96" r="8"/>'
            '<path d="M100,128 C76,128 74,158 96,160"/>'
            '<path d="M100,128 C124,128 126,158 104,160"/>'
            '<path d="M100,176 C72,176 70,206 94,208"/>'
            '<path d="M100,176 C128,176 130,206 106,208"/>'
            '<path d="M72,236 C86,252 114,252 128,236"/>'
            '<path d="M66,266 L134,266"/><path d="M72,284 L128,284"/>'
            '<circle cx="84" cy="120" r="3"/><circle cx="116" cy="120" r="3"/>'
            '</g></svg>'
        )
        gun_left = f'<div class="gunungan gunungan-left">{_gun}</div>'
        gun_right = f'<div class="gunungan gunungan-right">{_gun}</div>'

    _pdata = [
        (8, 6, "#e3c277", 11, 0), (19, 9, "#2f80ed", 14, 2.2), (32, 5, "#e3c277", 9, 1),
        (49, 7, "#1b5e9c", 13, 3.6), (66, 6, "#e3c277", 12, 2.4),
        (80, 9, "#2f80ed", 15, 1.4), (92, 5, "#e3c277", 10, 3),
    ]
    particles = "".join(
        f'<span class="particle" style="left:{l}%;width:{s}px;height:{s}px;background:{c};'
        f'animation:floatP {d}s ease-in infinite;animation-delay:{dl}s;"></span>'
        for (l, s, c, d, dl) in _pdata
    )

    st.markdown(f"""
    <div class="welcome-splash">
        {batik_top}
        <div class="splash-particles">{particles}</div>
        <div class="welcome-center">
            <div class="welcome-pre">WELCOME TO</div>
            <div class="welcome-main">SIPA</div>
            <div class="welcome-sub">Sistem Informasi Pelayanan Administrasi</div>
        </div>
        {gun_left}
        {gun_right}
        <div class="scroll-cue">
            <span>Gulir ke bawah</span>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 12 15 18 9"/></svg>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="hero-section reveal">
        <div class="hero-orb a"></div>
        <div class="hero-orb b"></div>
        <div class="hero-badge anim d1">Layanan Publik Digital</div>
        <h1 class="hero-title anim d2">SIPA <span>BOT</span></h1>
        <p class="hero-subtitle-tag anim d2">Sistem Informasi Pelayanan Administrasi</p>
        <p class="hero-desc anim d3">
            Asisten digital untuk masyarakat dalam mengurus dokumen kependudukan, mengajukan layanan administrasi, menyampaikan pengaduan, dan memantau status layanan — cepat, mudah, dan tanpa antre.
        </p>
        <div class="trust-row anim d4">
            <span class="trust-pill">Tanpa antre</span>
            <span class="trust-pill">100% Gratis</span>
            <span class="trust-pill">Layanan 24/7</span>
            <span class="trust-pill">Data terlindungi</span>
        </div>
        <div class="stats-grid anim d5">
            <div class="stat-card"><div class="stat-number">7+</div><div class="stat-label">Jenis Layanan</div></div>
            <div class="stat-card"><div class="stat-number">40</div><div class="stat-label">State FSM</div></div>
            <div class="stat-card"><div class="stat-number">4</div><div class="stat-label">Pola Regex</div></div>
            <div class="stat-card"><div class="stat-number">24/7</div><div class="stat-label">Siap Melayani</div></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_l, col_c, col_r = st.columns([2, 1.5, 2])
    with col_c:
        if st.button("Mulai Percakapan", use_container_width=True):
            st.session_state.page = "chat"
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="reveal">
    <span class="section-eyebrow">Cara Pakai</span>
    <h2 class="section-title">Empat Langkah <span>Sederhana</span></h2>
    <p class="section-sub">Mengurus administrasi kependudukan kini semudah mengobrol</p>
    <div class="steps-grid">
        <div class="step-card"><div class="step-num">1</div><div class="step-title">Mulai Percakapan</div><div class="step-desc">Klik tombol mulai, lalu sampaikan kebutuhan Anda dengan bahasa sehari-hari.</div></div>
        <div class="step-card"><div class="step-num">2</div><div class="step-title">Pilih Layanan</div><div class="step-desc">Bot mengenali maksud Anda secara otomatis dan mengarahkan ke layanan yang tepat.</div></div>
        <div class="step-card"><div class="step-num">3</div><div class="step-title">Isi Data</div><div class="step-desc">Lengkapi data yang diminta. Setiap masukan divalidasi agar akurat dan rapi.</div></div>
        <div class="step-card"><div class="step-num">4</div><div class="step-title">Terima Nomor Tiket</div><div class="step-desc">Dapatkan nomor tiket untuk memantau status pengajuan kapan saja.</div></div>
    </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="reveal">
    <span class="section-eyebrow">Layanan Kami</span>
    <h2 class="section-title">Fitur <span>Layanan</span></h2>
    <p class="section-sub">Semua kebutuhan administrasi kependudukan dalam satu platform</p>
    <div class="features-grid">
        <div class="feature-card">
            <div class="feature-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="5" width="20" height="14" rx="2"/><circle cx="8" cy="11" r="2"/><path d="M5 16c.4-1.4 1.6-2.2 3-2.2s2.6.8 3 2.2"/><line x1="14" y1="10" x2="19" y2="10"/><line x1="14" y1="14" x2="18" y2="14"/></svg></div>
            <div class="feature-title">Informasi & Pengajuan KTP</div>
            <div class="feature-desc">Dapatkan info syarat, prosedur, dan ajukan permohonan KTP/e-KTP secara digital.</div>
        </div>
        <div class="feature-card">
            <div class="feature-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8" r="3"/><path d="M3 19.5c0-3 2.7-4.8 6-4.8s6 1.8 6 4.8"/><path d="M16.5 5.2a2.8 2.8 0 0 1 0 5.6"/><path d="M18.5 14.6c2 .6 3.2 2.1 3.2 4.1"/></svg></div>
            <div class="feature-title">Kartu Keluarga (KK)</div>
            <div class="feature-desc">Informasi lengkap dan simulasi pengajuan Kartu Keluarga baru atau perubahan data.</div>
        </div>
        <div class="feature-card">
            <div class="feature-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3h8l5 5v9.5a1.5 1.5 0 0 1-1.5 1.5H6a1.5 1.5 0 0 1-1.5-1.5V4.5A1.5 1.5 0 0 1 6 3z"/><path d="M14 3v5h5"/><circle cx="11.5" cy="12.5" r="2.2"/><path d="M10 14.4l-1 4 2.5-1.4L14 18.4l-1-4"/></svg></div>
            <div class="feature-title">Akta Kelahiran</div>
            <div class="feature-desc">Panduan dan pengajuan akta kelahiran untuk anak baru lahir hingga dewasa.</div>
        </div>
        <div class="feature-card">
            <div class="feature-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s-6-5.3-6-10a6 6 0 0 1 12 0c0 4.7-6 10-6 10z"/><circle cx="12" cy="11" r="2.3"/></svg></div>
            <div class="feature-title">Surat Pindah Domisili</div>
            <div class="feature-desc">Proses pengajuan surat pindah antar kelurahan, kecamatan, atau kota/kabupaten.</div>
        </div>
        <div class="feature-card">
            <div class="feature-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 10v4a1 1 0 0 0 1 1h2l8 4V5L7 9H5a1 1 0 0 0-1 1z"/><path d="M18 9.2a3.2 3.2 0 0 1 0 5.6"/></svg></div>
            <div class="feature-title">Pengaduan Masyarakat</div>
            <div class="feature-desc">Laporkan jalan rusak, lampu mati, sampah menumpuk, drainase, atau masalah pelayanan.</div>
        </div>
        <div class="feature-card">
            <div class="feature-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><line x1="16.5" y1="16.5" x2="21" y2="21"/></svg></div>
            <div class="feature-title">Pantau Status Layanan</div>
            <div class="feature-desc">Cek status pengajuan dan laporan pengaduan secara real-time dengan nomor tiket.</div>
        </div>
    </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="cta-band reveal">
        <div class="cta-inner">
            <h2 class="cta-title">Siap mengurus administrasi Anda?</h2>
            <p class="cta-desc"></p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_l2, col_c2, col_r2 = st.columns([2, 1.5, 2])
    with col_c2:
        if st.button("Coba Sekarang", use_container_width=True, key="cta_start"):
            st.session_state.page = "chat"
            st.rerun()

    st.markdown("""
    <div class="landing-footer">
        <strong>SIPA BOT</strong> — Sistem Informasi Pelayanan Administrasi<br>
        Dibangun dengan Finite State Machine &amp; Regular Expression · v1.0
    </div>
    """, unsafe_allow_html=True)


def add_message(role: str, content: str):
    st.session_state.messages.append({
        "role": role,
        "content": content,
        "time": datetime.now().strftime("%H:%M"),
    })


def render_chat():
    if not st.session_state.messages:
        welcome = st.session_state.bot.process("halo")
        add_message("bot", welcome)

    for msg in st.session_state.messages:
        role = "assistant" if msg["role"] == "bot" else "user"
        with st.chat_message(role):
            st.markdown(msg["content"])

    quick_prompt = None
    if len(st.session_state.messages) == 1:
        _, col_center, _ = st.columns([1, 8, 1]) 
        
        with col_center:
            st.markdown("<div style='text-align: center; color: #7a90b0; font-size: 0.95rem; margin: 3rem 0 1.5rem;'><strong>Saran Topik Pembicaraan</strong></div>", unsafe_allow_html=True)
            
            c1, c2, c3 = st.columns(3)
            if c1.button("Syarat KTP Baru", use_container_width=True):
                quick_prompt = "Apa saja syarat membuat KTP baru?"
            if c2.button("Akta Kelahiran", use_container_width=True):
                quick_prompt = "Syarat membuat akta kelahiran"
            if c3.button("Buat Pengaduan", use_container_width=True):
                quick_prompt = "Saya ingin mengajukan pengaduan"

    prompt = st.chat_input("Ketik pesan Anda...")
    final_prompt = prompt or quick_prompt

    if final_prompt:
        add_message("user", final_prompt)
        response = st.session_state.bot.process(final_prompt)
        add_message("bot", response)
        st.rerun()


if st.session_state.page == "landing":
    render_landing()
else:
    render_chat()
