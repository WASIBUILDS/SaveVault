
import streamlit as st
import streamlit.components.v1 as components
import textwrap
import time
import html
from pathlib import Path

from Core.backup import create_backup as create_real_backup
from Core.restore import restore_backup
from Core.manager import format_backup_size
from Core.metadata import get_all_backups as load_backup_records


st.set_page_config(
    page_title="SV // OBSIDIAN VAULT",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ================= SESSION STATE =================

if "sv_entered" not in st.session_state:
    st.session_state.sv_entered = False

if "sv_show_opening" not in st.session_state:
    st.session_state.sv_show_opening = False

if "sv_page_navigation" not in st.session_state:
    st.session_state.sv_page_navigation = "01  /  THE VAULT"

if "sv_requested_page" not in st.session_state:
    st.session_state.sv_requested_page = None


# ================= DESIGN =================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');

:root {
    --bg: #090b0d;
    --surface: #111519;
    --surface2: #191f23;
    --line: #30383b;
    --amber: #d18a43;
    --text: #e8e5dd;
    --muted: #8b9291;
}

.stApp {
    background: var(--bg);
    color: var(--text);
    font-family: Inter, sans-serif;
}

[data-testid="stSidebar"] { display: none; }

.main .block-container {
    max-width: 1500px;
    padding: 1.8rem 3rem 4rem 3rem;
}

header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }

.brand {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 35px;
    font-weight: 800;
    letter-spacing: 3px;
    color: var(--text);
}

.brand span { color: var(--amber); }

.brand-sub {
    color: var(--muted);
    font-size: 9px;
    letter-spacing: 4px;
}

.topbar {
    border-bottom: 1px solid var(--line);
    padding-bottom: 20px;
    margin-bottom: 25px;
}

.status {
    color: var(--amber);
    font-size: 10px;
    letter-spacing: 2px;
    font-weight: 700;
    text-align: right;
    padding-top: 15px;
}

.sv-mark {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 42px;
    height: 42px;
    margin-right: 10px;
    border: 1px solid #9b693b;
    background: linear-gradient(145deg,#29231d,#111519);
    color: var(--amber) !important;
    font-family: 'Barlow Condensed',sans-serif;
    font-size: 25px;
    vertical-align: middle;
    box-shadow: 0 0 22px rgba(209,138,67,.12);
}

.kicker {
    color: var(--amber);
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 4px;
    margin-bottom: 10px;
}

.heading {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 49px;
    font-weight: 800;
    letter-spacing: 1px;
    text-transform: uppercase;
    line-height: 1;
    color: var(--text);
}

.description {
    color: var(--muted);
    font-size: 13px;
    line-height: 1.8;
    max-width: 650px;
    margin-top: 12px;
}

.hero {
    background:
        radial-gradient(circle at 78% 48%, rgba(209,138,67,.13), transparent 31%),
        linear-gradient(100deg,#090b0d 0%,#0d1113 55%,#1e1914 100%);
    border: 1px solid #4b4033;
    min-height: 340px;
    padding: 42px;
    position: relative;
    overflow: hidden;
}

.hero-label {
    color: var(--amber);
    letter-spacing: 4px;
    font-size: 10px;
    font-weight: 700;
}

.hero-title {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 58px;
    font-weight: 800;
    line-height: 1;
    margin-top: 24px;
    max-width: 550px;
}

.hero-text {
    color: #aeb0ab;
    font-size: 13px;
    line-height: 1.8;
    max-width: 450px;
    margin-top: 15px;
}

.hero-showcase {
    position: absolute;
    right: 5%;
    top: 50%;
    transform: translateY(-50%);
    width: 34%;
    min-width: 260px;
    height: 235px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.archive-core {
    position: relative;
    width: 190px;
    height: 190px;
    border: 1px solid rgba(209,138,67,.6);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: radial-gradient(circle,rgba(209,138,67,.17),rgba(18,19,18,.94) 62%);
    box-shadow: 0 0 45px rgba(209,138,67,.15), inset 0 0 35px rgba(209,138,67,.10);
    animation: core-pulse 4s ease-in-out infinite;
}

.archive-core:before,
.archive-core:after {
    content: "";
    position: absolute;
    inset: -14px;
    border: 1px solid rgba(209,138,67,.28);
    border-radius: 50%;
}

.archive-core:after {
    inset: -29px;
    border-color: rgba(209,138,67,.13);
}

.core-symbol {
    color: #e2aa70;
    font-family: 'Barlow Condensed',sans-serif;
    font-size: 68px;
    font-weight: 800;
    text-shadow: 0 0 25px rgba(209,138,67,.45);
}

.core-caption {
    position: absolute;
    bottom: 5px;
    color: #b59a7e;
    font-size: 9px;
    letter-spacing: 3px;
    text-align: center;
    width: 100%;
}

@keyframes core-pulse {
    0%,100% { transform: scale(.98); filter: brightness(.9); }
    50% { transform: scale(1.03); filter: brightness(1.2); }
}

.archive-strip {
    display: grid;
    grid-template-columns: repeat(3,1fr);
    gap: 10px;
    margin-top: 16px;
}

.archive-chip {
    border: 1px solid #353a37;
    background: linear-gradient(145deg,#171c1c,#101415);
    padding: 13px 15px;
    min-height: 68px;
}

.archive-chip b {
    display: block;
    color: #e2c19e;
    font-size: 11px;
    letter-spacing: 1px;
}

.archive-chip span {
    color: #888f8c;
    font-size: 9px;
    letter-spacing: 1.5px;
}

.section {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 26px;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-top: 35px;
    margin-bottom: 5px;
}

.section-note {
    color: var(--muted);
    font-size: 11px;
    margin-bottom: 17px;
}

.panel {
    background: var(--surface);
    border: 1px solid var(--line);
    padding: 22px;
}

.panel-label {
    color: var(--muted);
    font-size: 10px;
    letter-spacing: 2px;
}

.panel-value {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 31px;
    font-weight: 700;
    margin-top: 8px;
}

.empty {
    background: var(--surface);
    border: 1px dashed #424a4b;
    padding: 45px 20px;
    text-align: center;
}

.empty h3 {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 25px;
    text-transform: uppercase;
}

.empty p {
    font-size: 12px;
    color: var(--muted);
}

.archive-row {
    display: flex;
    justify-content: space-between;
    padding: 17px 12px;
    border-bottom: 1px solid var(--line);
    color: var(--text);
    font-size: 12px;
    gap: 15px;
    flex-wrap: wrap;
}

.archive-row span { color: var(--muted); }

div[role="radiogroup"] { gap: 8px; }

div[role="radiogroup"] label {
    background: #111519;
    border: 1px solid #30383b;
    border-radius: 3px;
    padding: 8px 14px;
    color: #aab0ad;
}

div[role="radiogroup"] label:has(input:checked) {
    background: #29231d;
    border-color: var(--amber);
    color: #f0c18e;
}

div[role="radiogroup"] label p {
    font-size: 12px;
    font-weight: 600;
}

div[data-testid="stButton"] button {
    background: #29231d;
    color: #f0c18e;
    border: 1px solid #80552f;
    border-radius: 2px;
    font-weight: 700;
    letter-spacing: 2px;
    transition: all .25s ease;
}

div[data-testid="stButton"] button:hover {
    background: #493321;
    color: white;
    border-color: var(--amber);
}

.stTextInput input,
.stSelectbox div[data-baseweb="select"] {
    background: var(--surface);
    border-color: var(--line);
}

/* INTRO */

.sv-intro-screen {
    position: fixed;
    inset: 0;
    z-index: 999999;
    width: 100vw;
    height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    background:
        radial-gradient(ellipse at center,rgba(209,138,67,.12),transparent 43%),
        #090b0d;
}

.sv-intro-content {
    position: relative;
    inset: auto;
    transform: none;
    width: min(90vw,600px);
    margin: 0 auto;
    padding: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
}

.sv-intro-logo {
    display: block;
    width: 100%;
    margin: 0;
    padding: 0;
    font-family: 'Barlow Condensed',sans-serif;
    font-size: 100px;
    font-weight: 800;
    letter-spacing: 18px;
    line-height: 1;
    color: var(--amber);
    text-align: center;
    text-shadow: 0 0 35px rgba(209,138,67,.35);
    animation: logo-reveal 1s ease .2s both;
}

@keyframes logo-reveal {
    0% { opacity: 0; transform: scale(.75); filter: blur(8px); }
    100% { opacity: 1; transform: scale(1); filter: blur(0); }
}

.sv-intro-sub {
    width: 100%;
    color: #92928b;
    font-size: 10px;
    letter-spacing: 6px;
    margin-top: 14px;
    text-align: center;
    animation: fade-in .8s ease 1s both;
}

.sv-intro-hint {
    width: 100%;
    color: #737b78;
    font-size: 9px;
    letter-spacing: 4px;
    margin-top: 18px;
    text-align: center;
    animation: fade-in .8s ease 1.4s both;
}

@keyframes fade-in { to { opacity: 1; } }

/* INTRO BUTTON */

.st-key-sv_intro_controls {
    position: fixed !important;
    top: 0 !important;
    left: 0 !important;
    right: 0 !important;
    width: 100vw !important;
    height: 100vh !important;
    z-index: 1000001 !important;
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: flex-end !important;
    box-sizing: border-box !important;
    padding: 0 0 18vh 0 !important;
    margin: 0 !important;
    pointer-events: none !important;
}

.st-key-sv_intro_controls > div,
.st-key-sv_intro_controls div[data-testid="stVerticalBlock"] {
    width: 100% !important;
    align-items: center !important;
}

.st-key-sv_intro_controls div[data-testid="stButton"] {
    width: 260px !important;
    max-width: 85vw !important;
    margin: 0 auto !important;
    pointer-events: auto !important;
}

.st-key-sv_intro_controls div[data-testid="stButton"] > button {
    display: block !important;
    width: 100% !important;
    margin: 0 auto !important;
}

.st-key-sv_intro_controls button {
    width: 100% !important;
    height: 50px !important;
    background: #211c17 !important;
    border: 1px solid #a16c3c !important;
    color: #e8b982 !important;
    letter-spacing: 3px !important;
    border-radius: 2px !important;
}

/* MOBILE */

@media(max-width:800px) {
    .hero-showcase { opacity: .22; right: -8%; }
    .hero-title { font-size: 43px; }
    .archive-strip { grid-template-columns: 1fr; }
    .sv-intro-logo { font-size: 82px; }
}
</style>
""", unsafe_allow_html=True)


# ================= INTRO SCREEN =================

if not st.session_state.sv_entered:

    intro_html = textwrap.dedent("""
        <div class="sv-intro-screen">
            <div class="sv-intro-content">
                <div class="sv-intro-logo">SV</div>
                <div class="sv-intro-sub">OBSIDIAN SAVE ARCHIVE</div>
                <div class="sv-intro-hint">
                    SECURE STORAGE SYSTEM // READY
                </div>
            </div>
        </div>
    """)

    st.markdown(intro_html, unsafe_allow_html=True)

    with st.container(key="sv_intro_controls"):
        if st.button("ACTIVATE THE VAULT  →", key="sv_enter_button"):
            st.session_state.sv_entered = True
            st.session_state.sv_show_opening = True
            st.rerun()

    st.stop()


# ================= VAULT ANIMATION =================

if st.session_state.sv_show_opening:

    vault_animation = """
    <!DOCTYPE html>
    <html>
    <head>
    <style>
    * { box-sizing: border-box; }

    html, body {
        margin: 0;
        width: 100%;
        height: 100%;
        overflow: hidden;
        background: #090b0d;
    }

    .screen {
        width: 100%;
        height: 100vh;
        display: flex;
        align-items: center;
        justify-content: center;
        background:
            radial-gradient(ellipse at center,rgba(209,138,67,.16),transparent 48%),
            #090b0d;
    }

    .vault {
        position: relative;
        width: 360px;
        height: 360px;
        display: flex;
        align-items: center;
        justify-content: center;
        perspective: 1400px;
    }

    .circle {
        position: absolute;
        width: 20px;
        height: 20px;
        border: 5px solid #b17c48;
        border-radius: 50%;
        opacity: 0;
        box-shadow:
            0 0 0 5px #171b19,
            0 0 0 7px #725336,
            0 0 35px rgba(209,138,67,.4);
        animation: circle-build 1s cubic-bezier(.16,1,.3,1) .15s forwards;
    }

    @keyframes circle-build {
        0% { width:20px; height:20px; opacity:0; }
        30% { opacity:1; }
        100% { width:310px; height:310px; opacity:1; }
    }

    .frame {
        position: absolute;
        width: 270px;
        height: 270px;
        border-radius: 50%;
        border: 8px solid #25241f;
        outline: 3px solid #765638;
        outline-offset: 5px;
        background: radial-gradient(circle,#24241f 0%,#171a17 65%,#0c0e0d 100%);
        box-shadow:
            0 0 0 15px #171b19,
            0 0 0 17px #493d30,
            0 0 75px rgba(209,138,67,.2),
            inset 0 0 40px #050605;
        opacity: 0;
        transform: scale(.15);
        animation: frame-build .75s cubic-bezier(.16,1,.3,1) 1s forwards;
    }

    @keyframes frame-build {
        to { opacity:1; transform:scale(1); }
    }

    .door {
        position: absolute;
        width: 270px;
        height: 270px;
        border-radius: 50%;
        border: 3px solid #b17c48;
        background: radial-gradient(circle at 50% 40%,#39352d 0%,#282720 45%,#171a17 80%);
        box-shadow:
            inset 0 0 35px #090a08,
            inset 0 0 0 8px rgba(209,138,67,.08),
            0 0 30px rgba(209,138,67,.15);
        transform-origin: left center;
        transform-style: preserve-3d;
        opacity: 0;
        animation:
            door-in .65s ease 1.55s forwards,
            door-open 1.2s cubic-bezier(.7,0,.2,1) 3.35s forwards;
        backface-visibility: hidden;
    }

    @keyframes door-in {
        from { opacity:0; transform:scale(.75); }
        to { opacity:1; transform:scale(1); }
    }

    .ring {
        position: absolute;
        border-radius: 50%;
        border: 2px solid rgba(209,138,67,.7);
        opacity: 0;
    }

    .r1 {
        inset: 23px;
        animation: detail-in .5s ease 1.85s forwards;
    }

    .r2 {
        inset: 43px;
        border-style: dashed;
        animation:
            detail-in .5s ease 2.05s forwards,
            spin 18s linear 2.55s infinite;
    }

    .r3 {
        inset: 65px;
        border-color: rgba(209,138,67,.35);
        animation: detail-in .5s ease 2.2s forwards;
    }

    @keyframes detail-in {
        from { opacity:0; transform:scale(.6); }
        to { opacity:1; transform:scale(1); }
    }

    @keyframes spin { to { transform:rotate(360deg); } }

    .spoke {
        position: absolute;
        width: 9px;
        height: 36px;
        left: calc(50% - 4.5px);
        top: 24px;
        border-radius: 3px;
        background: linear-gradient(90deg,#805d39,#d1a06a,#805d39);
        box-shadow: 0 0 9px rgba(209,138,67,.3);
        opacity: 0;
        transform-origin: 50% 111px;
        animation: spoke-in .4s ease forwards;
    }

    .s1 { animation-delay:2.2s; }
    .s2 { animation-delay:2.35s; transform:rotate(45deg); }
    .s3 { animation-delay:2.5s; transform:rotate(90deg); }
    .s4 { animation-delay:2.65s; transform:rotate(135deg); }

    @keyframes spoke-in {
        from { opacity:0; scale:.2; }
        to { opacity:1; scale:1; }
    }

    .hub {
        position: absolute;
        width: 75px;
        height: 75px;
        left: 50%;
        top: 50%;
        transform: translate(-50%,-50%) scale(.2);
        border: 4px solid #bd8a53;
        border-radius: 50%;
        background: radial-gradient(circle,#735335 0%,#382b1e 55%,#201d18 75%);
        box-shadow:
            0 0 25px rgba(209,138,67,.4),
            inset 0 0 15px rgba(209,138,67,.2);
        opacity: 0;
        animation: hub-in .55s cubic-bezier(.16,1,.3,1) 2.75s forwards;
    }

    .hub:after {
        content: "⬡";
        position: absolute;
        inset: 0;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #edbd86;
        font-size: 35px;
    }

    @keyframes hub-in {
        to {
            opacity:1;
            transform:translate(-50%,-50%) scale(1);
        }
    }

    .bolt {
        position: absolute;
        width: 13px;
        height: 13px;
        border-radius: 50%;
        background: radial-gradient(circle at 35% 30%,#e2bd8e,#765334 65%,#35291d);
        box-shadow: 0 0 8px rgba(209,138,67,.3);
        opacity: 0;
        animation: bolt-in .35s ease 2.8s forwards;
    }

    .b1 { top:18px; left:calc(50% - 6px); }
    .b2 { bottom:18px; left:calc(50% - 6px); }
    .b3 { left:18px; top:calc(50% - 6px); }
    .b4 { right:18px; top:calc(50% - 6px); }

    @keyframes bolt-in { to { opacity:1; } }

    @keyframes door-open {
        0% {
            transform: perspective(1200px) rotateY(0deg);
            opacity: 1;
        }
        100% {
            transform: perspective(1200px) rotateY(-110deg);
            opacity: .05;
        }
    }

    @media(max-width:500px) {
        .vault { transform:scale(.78); }
    }
    </style>
    </head>
    <body>
        <div class="screen">
            <div class="vault">
                <div class="circle"></div>
                <div class="frame"></div>
                <div class="door">
                    <div class="ring r1"></div>
                    <div class="ring r2"></div>
                    <div class="ring r3"></div>

                    <div class="spoke s1"></div>
                    <div class="spoke s2"></div>
                    <div class="spoke s3"></div>
                    <div class="spoke s4"></div>

                    <div class="hub"></div>

                    <div class="bolt b1"></div>
                    <div class="bolt b2"></div>
                    <div class="bolt b3"></div>
                    <div class="bolt b4"></div>
                </div>
            </div>
        </div>
    </body>
    </html>
    """

    components.html(vault_animation, height=650, scrolling=False)

    time.sleep(4.8)

    st.session_state.sv_show_opening = False
    st.rerun()


# ================= HEADER =================

left, right = st.columns([1, 1])

with left:
    st.markdown("""
    <div class="brand"><span class="sv-mark">SV</span></div>
    <div class="brand-sub">OBSIDIAN SAVE ARCHIVE</div>
    """, unsafe_allow_html=True)

with right:
    st.markdown("""
    <div class="status">◉ LOCAL VAULT / STANDBY</div>
    """, unsafe_allow_html=True)

st.markdown('<div class="topbar"></div>', unsafe_allow_html=True)


# ================= NAVIGATION =================

pages = [
    "01  /  THE VAULT",
    "02  /  GAME COLLECTION",
    "03  /  BACKUP REGISTRY",
    "04  /  RESTORE POINTS",
    "05  /  CLOUD STORAGE"
]


def navigate_to_page(target_page):
    # Store the request separately.
    # Never directly modify the radio widget's key here.
    st.session_state["sv_requested_page"] = target_page


# Apply pending navigation BEFORE the radio widget is created.
if st.session_state["sv_requested_page"] is not None:

    st.session_state["sv_page_navigation"] = (
        st.session_state["sv_requested_page"]
    )

    st.session_state["sv_requested_page"] = None


page = st.radio(
    "SYSTEM NAVIGATION",
    pages,
    horizontal=True,
    label_visibility="collapsed",
    key="sv_page_navigation"
)

st.markdown("---")


# ================= THE VAULT =================

if page == pages[0]:

    records = load_backup_records()

    registered_games = len({
        str(record.get("game_name", "")).strip().lower()
        for record in records
        if str(record.get("game_name", "")).strip()
    })

    backup_count = len(records)

    st.markdown(
        '<div class="kicker">SYSTEM OVERVIEW / 001</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="hero">
        <div class="hero-label">OBSIDIAN PROTOCOL / ACTIVE</div>
        <div class="hero-title">YOUR WORLD.<br>SEALED IN TIME.</div>
        <div class="hero-text">
            A dedicated preservation system for your game saves.
            Secure your progress, manage your archive, and restore
            your adventures when you need them.
        </div>
        <div class="hero-showcase">
            <div class="archive-core">
                <div class="core-symbol">⬡</div>
                <div class="core-caption">SV // ARCHIVE CORE</div>
            </div>
        </div>
    </div>

    <div class="archive-strip">
      <div class="archive-chip">
        <b>01 / PRESERVE</b>
        <span>PROTECT YOUR SAVE DATA</span>
      </div>
      <div class="archive-chip">
        <b>02 / ORGANIZE</b>
        <span>ONE ARCHIVE. EVERY GAME.</span>
      </div>
      <div class="archive-chip">
        <b>03 / RESTORE</b>
        <span>RETURN TO YOUR PROGRESS</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # VAULT STATUS

    st.markdown(
        '<div class="section">Vault Status</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-note">LIVE LOCAL ARCHIVE INFORMATION</div>',
        unsafe_allow_html=True
    )

    a, b, c = st.columns(3)

    for col, label, value in [
        (a, "REGISTERED GAMES", registered_games),
        (b, "BACKUP RECORDS", backup_count),
        (c, "CLOUD CONNECTION", "Offline")
    ]:
        with col:
            st.markdown(f"""
            <div class="panel">
                <div class="panel-label">{label}</div>
                <div class="panel-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    # QUICK ACCESS

    st.markdown(
        '<div class="section">Quick Access</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-note">DIRECT ACCESS TO VAULT OPERATIONS</div>',
        unsafe_allow_html=True
    )

    q1, q2, q3, q4 = st.columns(4)

    with q1:
        if st.button("GAME COLLECTION", use_container_width=True):
            navigate_to_page(pages[1])
            st.rerun()

    with q2:
        if st.button("CREATE BACKUP", use_container_width=True):
            navigate_to_page(pages[2])
            st.rerun()

    with q3:
        if st.button("RESTORE POINTS", use_container_width=True):
            navigate_to_page(pages[3])
            st.rerun()

    with q4:
        if st.button("CLOUD STORAGE", use_container_width=True):
            navigate_to_page(pages[4])
            st.rerun()

    # LATEST OPERATIONS

    st.markdown(
        '<div class="section">Latest Operations</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-note">RECENT BACKUP ACTIVITY</div>',
        unsafe_allow_html=True
    )

    if not records:

        st.markdown("""
        <div class="archive-row">
            <strong>NO RECENT OPERATIONS</strong>
            <span>Waiting for first backup</span>
        </div>
        """, unsafe_allow_html=True)

    else:

        for record in reversed(records[-5:]):

            game_name = html.escape(
                str(record.get("game_name", "Unnamed Backup"))
            )

            backup_id = html.escape(
                str(record.get("backup_id", "UNKNOWN"))
            )

            timestamp = html.escape(
                str(record.get("timestamp", "Unknown"))
            )

            snapshot_location = record.get("snapshot_location", "")
            backup_location = record.get("backup_location", "")

            location = snapshot_location or backup_location

            exists = (
                Path(location).is_dir()
                if location
                else False
            )

            operation_status = (
                "SNAPSHOT AVAILABLE"
                if exists
                else "FILES UNAVAILABLE"
            )

            st.markdown(f"""
            <div class="archive-row">
                <strong>{game_name}</strong>
                <span>{timestamp} / {backup_id} / {operation_status}</span>
            </div>
            """, unsafe_allow_html=True)


# ================= GAME COLLECTION =================

elif page == pages[1]:

    st.markdown(
        '<div class="kicker">CATALOGUE / 002</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="heading">Game Collection</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="description">Every title in your archive, organized in one place.</div>',
        unsafe_allow_html=True
    )

    search = st.text_input(
        "SEARCH COLLECTION",
        placeholder="Search game titles..."
    )

    st.markdown("""
    <div class="empty">
        <h3>NO TITLES REGISTERED</h3>
        <p>Your game collection will appear here.</p>
    </div>
    """, unsafe_allow_html=True)


# ================= BACKUP REGISTRY =================

elif page == pages[2]:

    st.markdown(
        '<div class="kicker">LOCAL OPERATIONS / 003</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="heading">Backup Registry</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="description">Create real copies of folders on a destination drive you choose.</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="panel">
        <div class="panel-label">NEW OPERATION</div>
        <div class="panel-value">Create Real Backup</div>
        <p style="color:#8b9291;font-size:12px;">
            Select a source folder and a live destination folder.
            Files are placed directly in the destination while timestamped snapshots are retained for recovery.
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("sv_create_backup_form", clear_on_submit=False):

        game_name = st.text_input(
            "BACKUP NAME / GAME TITLE",
            value="PlayerTest",
            help="Example: PlayerTest or EldenRing"
        )

        source_directory = st.text_input(
            "SOURCE FOLDER",
            value=r"C:\SV_Test",
            help=r"Example: C:\SV_Test"
        )

        destination_directory = st.text_input(
            "LIVE BACKUP DESTINATION FOLDER",
            value=r"D:\GameSaves",
            help=r"Example: D:\GameSaves. Files are placed directly inside this folder."
        )

        st.caption(
            "Files are placed directly in the destination. Timestamped snapshots "
            "are stored privately by SaveVault for restore history."
        )

        confirm_replace = st.checkbox(
            "I understand that existing destination contents will be replaced.",
            value=False
        )

        create_clicked = st.form_submit_button(
            "CREATE BACKUP",
            use_container_width=True
        )

    if create_clicked:

        if not confirm_replace:

            st.error(
                "Confirm destination replacement before creating this backup."
            )

        else:

            try:

                new_record = create_real_backup(
                    game_name,
                    source_directory,
                    destination_directory
                )

                st.success(
                    "Backup created. Destination now contains the source files directly."
                )

                st.code(
                    new_record["backup_location"],
                    language="text"
                )

                st.info(
                    "A timestamped snapshot was also saved inside SaveVault, "
                    "so older restore points remain available."
                )

                st.rerun()

            except Exception as error:

                st.error(f"Backup failed: {error}")

    st.markdown(
        '<div class="section">Backup Records</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-note">ACTUAL BACKUP LOCATIONS AND FILES</div>',
        unsafe_allow_html=True
    )

    records = load_backup_records()

    if not records:

        st.markdown("""
        <div class="empty">
            <h3>NO BACKUPS CREATED</h3>
            <p>Create your first real backup using the form above.</p>
        </div>
        """, unsafe_allow_html=True)

    else:

        for record in reversed(records):

            backup_location = record.get("backup_location", "")
            snapshot_location = record.get("snapshot_location", "")

            exists = (
                Path(snapshot_location or backup_location).is_dir()
                if (snapshot_location or backup_location)
                else False
            )

            status_text = (
                "SNAPSHOT AVAILABLE"
                if exists
                else "BACKUP FILES MISSING"
            )

            status_color = (
                "#8fc49a"
                if exists
                else "#d18a43"
            )

            size_text = (
                format_backup_size(snapshot_location or backup_location)
                if exists
                else "Unavailable"
            )

            game_name = html.escape(
                str(record.get("game_name", "Unnamed Backup"))
            )

            backup_id = html.escape(
                str(record.get("backup_id", "UNKNOWN"))
            )

            timestamp = html.escape(
                str(record.get("timestamp", "Unknown"))
            )

            original_directory = html.escape(
                str(record.get("original_directory", "Unknown"))
            )

            backup_location_safe = html.escape(
                str(backup_location)
            )

            snapshot_location_safe = html.escape(
                str(snapshot_location or "Legacy record")
            )

            st.markdown(f"""
            <div class="panel" style="margin-bottom:12px;">
                <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;">
                    <div>
                        <div class="panel-label">BACKUP / {backup_id}</div>
                        <div class="panel-value">{game_name}</div>
                    </div>
                    <div style="color:{status_color};font-size:10px;letter-spacing:2px;padding-top:12px;">
                        {status_text}
                    </div>
                </div>
                <div style="color:#8b9291;font-size:11px;line-height:1.8;margin-top:12px;">
                    <b>CREATED:</b> {timestamp}<br>
                    <b>SIZE:</b> {html.escape(str(size_text))}<br>
                    <b>SOURCE:</b> {original_directory}<br>
                    <b>LIVE DESTINATION:</b> {backup_location_safe}<br>
                    <b>RESTORE SNAPSHOT:</b> {snapshot_location_safe}
                </div>
            </div>
            """, unsafe_allow_html=True)


# ================= RESTORE POINTS =================

elif page == pages[3]:

    st.markdown(
        '<div class="kicker">RECOVERY OPERATIONS / 004</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="heading">Restore Points</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="description">Your saved backup copies will be listed here.</div>',
        unsafe_allow_html=True
    )

    records = load_backup_records()

    if not records:

        st.info(
            "No backup records exist yet. Create a backup first."
        )

    else:

        available = [
            record for record in records
            if Path(
                record.get("snapshot_location")
                or record.get("backup_location", "")
            ).is_dir()
        ]

        if not available:

            st.warning(
                "No usable snapshots found. Older records may use the previous backup layout."
            )

        else:

            labels = {
                f'{r.get("game_name", "Backup")} | {r.get("timestamp", "Unknown")} | ID {r.get("backup_id", "?")}': r
                for r in reversed(available)
            }

            selected_label = st.selectbox(
                "SELECT RESTORE POINT",
                list(labels.keys())
            )

            selected_record = labels[selected_label]

            default_destination = selected_record.get(
                "live_destination",
                selected_record.get("original_directory", "")
            )

            with st.form("sv_restore_form"):

                restore_destination = st.text_input(
                    "RESTORE INTO THIS FOLDER",
                    value=default_destination,
                    help="This folder's contents will be replaced by the selected snapshot."
                )

                confirm_restore = st.checkbox(
                    "I understand that existing destination contents will be replaced.",
                    value=False
                )

                restore_clicked = st.form_submit_button(
                    "RESTORE SELECTED BACKUP",
                    use_container_width=True
                )

            if restore_clicked:

                if not confirm_restore:

                    st.error(
                        "Confirm destination replacement before restoring."
                    )

                else:

                    try:

                        result = restore_backup(
                            selected_record["backup_id"],
                            restore_destination
                        )

                        st.success(
                            "Restore completed. The destination now contains the selected backup files."
                        )

                        st.code(
                            result["restored_to"],
                            language="text"
                        )

                        if result["safety_snapshot"]:

                            st.caption(
                                "The destination's previous contents were preserved in a safety snapshot."
                            )

                            st.code(
                                result["safety_snapshot"],
                                language="text"
                            )

                    except Exception as error:

                        st.error(f"Restore failed: {error}")

            st.markdown(
                '<div class="section">Available Restore Points</div>',
                unsafe_allow_html=True
            )

            for record in reversed(available):

                snapshot_path = (
                    record.get("snapshot_location")
                    or record.get("backup_location", "")
                )

                game_name = html.escape(
                    str(record.get("game_name", "Unnamed Backup"))
                )

                backup_id = html.escape(
                    str(record.get("backup_id", "UNKNOWN"))
                )

                timestamp = html.escape(
                    str(record.get("timestamp", "Unknown"))
                )

                restore_target = html.escape(
                    str(
                        record.get(
                            "live_destination",
                            record.get("original_directory", "Unknown")
                        )
                    )
                )

                snapshot_path_safe = html.escape(
                    str(snapshot_path)
                )

                st.markdown(f"""
                <div class="panel" style="margin-bottom:12px;">
                    <div class="panel-label">BACKUP / {backup_id}</div>
                    <div class="panel-value">{game_name}</div>
                    <div style="color:#8b9291;font-size:11px;line-height:1.8;margin-top:10px;">
                        <b>CREATED:</b> {timestamp}<br>
                        <b>RESTORE TARGET:</b> {restore_target}<br>
                        <b>SNAPSHOT:</b> {snapshot_path_safe}
                    </div>
                </div>
                """, unsafe_allow_html=True)


# ================= CLOUD STORAGE =================

elif page == pages[4]:

    st.markdown(
        '<div class="kicker">REMOTE ARCHIVE / 005</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="heading">Cloud Storage</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="description">An additional home for your game progress.</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="panel">
        <div class="panel-label">REMOTE PROVIDER</div>
        <div class="panel-value">Google Drive</div>
        <p style="color:#8b9291;font-size:12px;">
            Cloud backup and recovery will be enabled after account integration.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.warning(
        "Cloud connection is not configured."
    )


# ================= FOOTER =================

st.markdown("---")

st.markdown(
    '<p style="color:#69716f;text-align:center;font-size:10px;'
    'letter-spacing:3px;">SAVEVAULT / OBSIDIAN SAVE ARCHIVE</p>',
    unsafe_allow_html=True
)
