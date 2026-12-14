import streamlit as st
import streamlit.components.v1 as components
import html, sqlite3, json, calendar, re, uuid, hashlib, shutil, urllib.request, os
from datetime import datetime, date, timedelta, timezone
from zoneinfo import ZoneInfo
from pathlib import Path

st.set_page_config(
    page_title="Crypto AI Risk Manager | Institutional Risk & Journal Terminal",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================
# PER-DEVICE IDENTITY  (every phone / browser gets its own private data)
# =========================================================
def _resolve_device_id():
    """Each browser gets a random private ID stored in a cookie. All trades, journal,
    settings and checklist are saved under that ID, so two phones never see each other's data."""
    existing = st.session_state.get("device_id")
    if existing:
        return existing
    found = None
    cookies_ok = hasattr(st, "context") and hasattr(st.context, "cookies")
    try:
        if cookies_ok:
            found = st.context.cookies.get("bb_device_id")
        else:  # very old Streamlit: fall back to a URL parameter
            found = st.query_params.get("dev")
    except Exception:
        found = None
    clean = re.sub(r"[^a-f0-9]", "", str(found or "").lower())
    if not (16 <= len(clean) <= 64):
        clean = uuid.uuid4().hex
        if not cookies_ok:
            try:
                st.query_params["dev"] = clean
            except Exception:
                pass
    st.session_state["device_id"] = clean
    return clean


DEVICE_ID = _resolve_device_id()

# Save the ID in this browser so the same phone always comes back to its own data
components.html(
    f"""
    <script>
    (function() {{
        try {{
            const id = {json.dumps(DEVICE_ID)};
            const pd = window.parent.document;
            if (!/(^|; )bb_device_id=/.test(pd.cookie)) {{
                const secure = (window.parent.location.protocol === 'https:') ? '; Secure' : '';
                pd.cookie = 'bb_device_id=' + id + '; max-age=315360000; path=/; SameSite=Lax' + secure;
            }}
        }} catch (e) {{}}
    }})();
    </script>
    """,
    height=0,
    width=0
)

# Interactive Futuristic Cursor Spotlight
components.html(
    """
    <script>
    (function() {
        try {
            const pDoc = window.parent.document;
            let aura = pDoc.getElementById('bb-cursor-aura');
            if (!aura) {
                aura = pDoc.createElement('div');
                aura.id = 'bb-cursor-aura';
                Object.assign(aura.style, {
                    position: 'fixed',
                    width: '440px',
                    height: '440px',
                    borderRadius: '50%',
                    pointerEvents: 'none',
                    zIndex: '999999',
                    transform: 'translate(-50%, -50%)',
                    background: 'radial-gradient(circle, rgba(59,130,246,0.15) 0%, rgba(139,92,246,0.11) 36%, transparent 72%)',
                    mixBlendMode: 'screen',
                    transition: 'left 0.05s ease-out, top 0.05s ease-out',
                    left: '-500px',
                    top: '-500px'
                });
                pDoc.body.appendChild(aura);
            }
            if (!pDoc.body.dataset.bbCursorBound) {
                pDoc.body.dataset.bbCursorBound = '1';
                pDoc.addEventListener('mousemove', function(e) {
                    aura.style.left = e.clientX + 'px';
                    aura.style.top = e.clientY + 'px';
                }, { passive: true });
            }
        } catch (err) {}
    })();
    </script>
    """,
    height=0,
    width=0
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

:root {
    --bg: #05070D;
    --silver: #CBD5E1;
    --gray: #94A3B8;
    --white: #F8FAFC;
}

/* No typing cursor / text-selection caret on normal page text (inputs still work) */
html, body, .stApp { caret-color: transparent; }
.stApp *:not(input):not(textarea):not([contenteditable="true"]):not(code):not(pre) {
    -webkit-user-select: none;
    user-select: none;
    caret-color: transparent;
}
input, textarea, [contenteditable="true"] { -webkit-user-select: text; user-select: text; caret-color: auto; }
code, pre, [data-testid="stCodeBlock"] * { -webkit-user-select: text; user-select: text; }

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: var(--white);
}

[data-testid="stSidebar"], [data-testid="collapsedControl"], section[data-testid="stSidebar"] {
    display: none !important;
    width: 0 !important;
}

.stApp {
    background:
        radial-gradient(ellipse at 85% 4%, rgba(124, 58, 237, 0.20), transparent 36%),
        radial-gradient(ellipse at 14% 10%, rgba(37, 99, 235, 0.18), transparent 38%),
        linear-gradient(150deg, #04060B 0%, #090D16 55%, #060911 100%);
    background-attachment: fixed;
    color: var(--white);
}

[data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background: transparent !important;
}

[data-testid="stHeader"] {
    background: rgba(5, 7, 13, 0.85);
    backdrop-filter: blur(16px);
    border-bottom: 1px solid rgba(148, 163, 184, 0.14);
    height: 2.9rem;
}

.block-container {
    max-width: 1620px;
    padding-top: 3.8rem !important;
    padding-bottom: 3.5rem;
}

h1, h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #F8FAFC !important;
    letter-spacing: -0.03em;
    font-weight: 700 !important;
}

p, [data-testid="stCaptionContainer"] {
    color: var(--silver);
}

.bb-nav-dock {
    background: linear-gradient(135deg, rgba(16, 22, 36, 0.96), rgba(9, 13, 22, 0.99));
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-radius: 15px;
    padding: 8px 12px;
    margin-bottom: 14px;
    box-shadow: 0 18px 42px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.08);
}

.bb-brand-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 10px;
    border-radius: 10px;
    background: linear-gradient(135deg, rgba(37, 99, 235, 0.18), rgba(124, 58, 237, 0.22));
    border: 1px solid rgba(147, 197, 253, 0.34);
}
.bb-brand-icon {
    width: 20px;
    height: 20px;
    border-radius: 6px;
    background: linear-gradient(135deg, #2563EB, #7C3AED);
    color: #FFFFFF;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.74rem;
    font-weight: 900;
}
.bb-brand-text {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 800;
    font-size: 0.88rem;
    background: linear-gradient(90deg, #FFFFFF 0%, #93C5FD 55%, #C4B5FD 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: 0.02em;
    white-space: nowrap;
}

.bb-hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(125deg, rgba(18, 25, 42, 0.97), rgba(10, 14, 24, 0.99) 58%, rgba(24, 20, 48, 0.97));
    border: 1px solid rgba(139, 92, 246, 0.36);
    border-radius: 20px;
    padding: 1.4rem 1.85rem;
    margin-bottom: 1.15rem;
    box-shadow: 0 22px 56px rgba(0, 0, 0, 0.58), inset 0 1px 0 rgba(255, 255, 255, 0.10);
}
.bb-hero:after {
    content: "";
    position: absolute;
    left: 0; top: 0; bottom: 0; width: 4px;
    background: linear-gradient(180deg, #3B82F6, #8B5CF6, #F8FAFC);
}
.bb-eyebrow, .bb-kicker {
    background: linear-gradient(90deg, #93C5FD, #C4B5FD, #F8FAFC);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 0.72rem;
    font-weight: 900;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    margin-bottom: 0.36rem;
    display: inline-block;
}
.bb-hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(1.8rem, 2.9vw, 2.55rem);
    font-weight: 800;
    letter-spacing: -0.04em;
    line-height: 1.12;
    background: linear-gradient(95deg, #FFFFFF 0%, #E0E7FF 45%, #A5B4FC 78%, #C4B5FD 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.bb-hero-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(16, 185, 129, 0.16);
    border: 1px solid rgba(52, 211, 153, 0.44);
    color: #34D399;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.70rem;
    font-weight: 800;
    padding: 3px 10px;
    border-radius: 99px;
    margin-left: 12px;
    vertical-align: middle;
    -webkit-text-fill-color: #34D399;
}
.bb-hero-copy {
    color: #CBD5E1;
    margin-top: 0.4rem;
    font-size: 0.92rem;
    max-width: 880px;
}

.bb-hud-card, .bb-kpi-card {
    position: relative;
    overflow: hidden;
    background: linear-gradient(160deg, rgba(20, 27, 44, 0.95), rgba(10, 14, 23, 0.99));
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-radius: 16px;
    padding: 1.15rem 1.3rem;
    min-height: 122px;
    box-shadow: 0 16px 36px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.09);
    transition: border-color 0.2s ease, transform 0.2s ease, box-shadow 0.2s ease;
}
.bb-hud-card:hover, .bb-kpi-card:hover {
    border-color: rgba(96, 165, 250, 0.65);
    box-shadow: 0 20px 44px rgba(37, 99, 235, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.14);
    transform: translateY(-2px);
}
.bb-hud-card { display: flex; flex-direction: column; justify-content: space-between; }
.bb-kpi-card { display: flex; align-items: flex-start; gap: 13px; min-height: 136px; }
.bb-hud-card:before, .bb-kpi-card:before {
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, #2563EB, #7C3AED, rgba(248, 250, 252, 0.35));
}
.bb-hud-lbl, .bb-kpi-title {
    color: #94A3B8;
    font-size: 0.70rem;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    display: flex;
    align-items: center;
    justify-content: space-between;
}
.bb-hud-val, .bb-kpi-val {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(1.35rem, 1.9vw, 1.8rem);
    font-weight: 800;
    line-height: 1.18;
    font-variant-numeric: tabular-nums;
    margin: 0.32rem 0 0.25rem;
}
.bb-hud-sub, .bb-kpi-sub { color: #CBD5E1; font-size: 0.76rem; font-weight: 600; }
.bb-kpi-icon {
    width: 40px; height: 40px;
    border-radius: 10px;
    background: linear-gradient(145deg, rgba(37, 99, 235, 0.22), rgba(124, 58, 237, 0.24));
    border: 1px solid rgba(147, 197, 253, 0.38);
    color: #93C5FD;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.05rem; font-weight: 800; flex-shrink: 0;
}

.bb-win-bar, .bb-prog-track {
    width: 100%; height: 7px;
    background: #06080E;
    border-radius: 99px; overflow: hidden;
    margin: 7px 0 9px;
    border: 1px solid rgba(148, 163, 184, 0.22);
}
.bb-win-fill, .bb-prog-fill-blue {
    height: 100%;
    background: linear-gradient(90deg, #2563EB, #7C3AED, #C4B5FD);
    border-radius: 99px;
}
.bb-prog-fill-green {
    height: 100%;
    background: linear-gradient(90deg, #059669, #34D399);
    border-radius: 99px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(160deg, rgba(16, 22, 36, 0.96), rgba(9, 13, 22, 0.99)) !important;
    border: 1px solid rgba(148, 163, 184, 0.24) !important;
    border-radius: 18px !important;
    padding: 0.85rem 1.05rem !important;
    box-shadow: 0 18px 42px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
    transition: border-color 0.22s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(96, 165, 250, 0.42) !important;
}

.bb-panel-label { color: #F8FAFC; font-size: 1.12rem; font-weight: 800; font-family: 'Space Grotesk', sans-serif; }
.bb-perf-big { font-family: 'Space Grotesk', sans-serif; font-size: clamp(1.75rem, 2.4vw, 2.25rem); font-weight: 800; font-variant-numeric: tabular-nums; margin: 0.1rem 0 0.5rem; }

.bb-mini-strip {
    display: grid;
    grid-template-columns: repeat(8, minmax(102px, 1fr));
    gap: 9px; margin-top: 14px; padding-top: 14px;
    border-top: 1px solid rgba(148, 163, 184, 0.18);
    overflow-x: auto;
}
.bb-mini-box, .bb-sub-box {
    background: rgba(7, 10, 17, 0.92);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 12px;
    padding: 12px 14px;
    font-variant-numeric: tabular-nums;
}
.bb-mini-lbl { color: #94A3B8; font-size: 0.66rem; font-weight: 800; letter-spacing: 0.09em; text-transform: uppercase; margin-bottom: 5px; }
.bb-mini-val { font-family: 'Space Grotesk', sans-serif; font-size: 1.05rem; font-weight: 800; }

.bb-stats-top3 {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin-bottom: 14px;
}
.bb-stats-matrix {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0 28px;
    background: rgba(6, 9, 16, 0.85);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 14px;
    padding: 8px 18px;
}
.bb-stat-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 9px 4px;
    border-bottom: 1px solid rgba(148, 163, 184, 0.10);
    font-size: 0.85rem;
}
.bb-stat-row:last-child { border-bottom: none; }
.bb-stat-k { color: #94A3B8; font-weight: 500; }
.bb-stat-v { font-family: 'Space Grotesk', sans-serif; font-weight: 800; font-size: 0.92rem; }

.bb-hist-card {
    background: linear-gradient(155deg, rgba(13, 18, 30, 0.96), rgba(7, 10, 17, 0.99));
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 14px;
    padding: 13px 16px;
    margin-bottom: 10px;
    box-shadow: 0 10px 26px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.06);
}

.bb-ecal-row {
    position: relative;
    display: grid;
    grid-template-columns: 104px 82px 104px 1.9fr 104px 92px 92px;
    align-items: center;
    gap: 10px;
    background: linear-gradient(145deg, rgba(12, 16, 27, 0.95), rgba(8, 11, 19, 0.99));
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 13px;
    padding: 13px 16px;
    margin-bottom: 6px;
    transition: all 0.2s ease;
}
.bb-ecal-row:hover {
    border-color: rgba(96, 165, 250, 0.55);
    background: linear-gradient(145deg, rgba(20, 27, 45, 0.98), rgba(11, 15, 26, 0.99));
    box-shadow: 0 8px 24px rgba(59, 130, 246, 0.14);
}
.bb-ecal-row.active {
    border: 1px solid #60A5FA;
    background: linear-gradient(145deg, rgba(25, 34, 58, 0.98), rgba(14, 19, 34, 0.99));
    box-shadow: 0 0 22px rgba(59, 130, 246, 0.25), inset 3px 0 0 #60A5FA;
}
.bb-ecal-next-tag {
    position: absolute;
    top: -8px;
    right: 16px;
    background: linear-gradient(90deg, #2563EB, #7C3AED);
    color: #FFFFFF;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.60rem;
    font-weight: 800;
    letter-spacing: 0.10em;
    padding: 2px 8px;
    border-radius: 5px;
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.45);
}
.bb-curr-pill {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: rgba(18, 24, 38, 0.95);
    border: 1px solid rgba(148, 163, 184, 0.28);
    border-radius: 8px;
    padding: 4px 11px;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.78rem;
    font-weight: 800;
    letter-spacing: 0.05em;
    color: #F8FAFC;
    min-width: 56px;
}
.bb-ai-ready-pill {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    background: rgba(16, 185, 129, 0.14);
    border: 1px solid rgba(52, 211, 153, 0.45);
    color: #34D399;
    font-size: 0.67rem;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 6px;
    margin-left: 8px;
}
.bb-released-pill {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    background: rgba(59, 130, 246, 0.16);
    border: 1px solid rgba(96, 165, 250, 0.45);
    color: #93C5FD;
    font-size: 0.66rem;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 6px;
    margin-left: 8px;
}
.bb-smc-badge {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    background: rgba(139, 92, 246, 0.18);
    border: 1px solid rgba(167, 139, 250, 0.48);
    color: #C4B5FD;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    font-weight: 800;
    padding: 2px 7px;
    border-radius: 6px;
    margin-left: 6px;
}
.bb-inline-report {
    background: linear-gradient(155deg, rgba(16, 22, 38, 0.98), rgba(8, 11, 20, 0.99));
    border: 1px solid rgba(96, 165, 250, 0.55);
    border-left: 4px solid #60A5FA;
    border-radius: 14px;
    padding: 16px 18px;
    margin: 2px 0 14px 0;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.50);
}
.bb-smc-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin-bottom: 12px;
}
.bb-smc-box {
    background: rgba(5, 8, 15, 0.94);
    border: 1px solid rgba(139, 92, 246, 0.35);
    border-radius: 11px;
    padding: 11px 13px;
}
.bb-smc-lbl {
    color: #94A3B8;
    font-size: 0.64rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 4px;
}
.bb-smc-val {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.88rem;
    font-weight: 800;
    line-height: 1.32;
}

.bb-ov-card {
    background: linear-gradient(155deg, rgba(15, 20, 34, 0.97), rgba(8, 11, 19, 0.99));
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-radius: 16px;
    padding: 20px 22px;
    min-height: 215px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    margin-bottom: 10px;
    box-shadow: 0 14px 34px rgba(0, 0, 0, 0.40);
}
.bb-ov-tag-row {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 12px;
}
.bb-ov-tag {
    font-size: 0.70rem;
    font-weight: 700;
    color: #93C5FD;
    background: rgba(59, 130, 246, 0.15);
    border: 1px solid rgba(96, 165, 250, 0.34);
    padding: 2px 8px;
    border-radius: 6px;
}

.bb-cal-grid { display: grid; grid-template-columns: repeat(8, minmax(82px, 1fr)); gap: 8px; overflow-x: auto; padding-top: 6px; padding-bottom: 6px; }
.bb-cal-head { text-align: center; color: #94A3B8; font-size: 0.74rem; font-weight: 800; padding: 4px; }
.bb-cal-cell { background: rgba(9, 13, 21, 0.92); border: 1px solid rgba(148, 163, 184, 0.18); border-radius: 11px; padding: 8px 10px; min-height: 68px; display: flex; flex-direction: column; justify-content: space-between; }
.bb-cal-cell.empty { background: rgba(9, 13, 21, 0.35); border-color: rgba(148, 163, 184, 0.08); }
.bb-cal-cell.win { background: linear-gradient(145deg, rgba(16, 185, 129, 0.18), rgba(10, 15, 24, 0.96)); border-color: rgba(52, 211, 153, 0.48); }
.bb-cal-cell.loss { background: linear-gradient(145deg, rgba(139, 92, 246, 0.20), rgba(244, 63, 94, 0.15), rgba(11, 15, 24, 0.96)); border-color: rgba(167, 139, 250, 0.48); }
.bb-cal-cell.selected { box-shadow: 0 0 0 2px #60A5FA, 0 0 18px rgba(96, 165, 250, 0.35); }
.bb-cal-cell.weekly { background: linear-gradient(145deg, rgba(26, 36, 58, 0.94), rgba(14, 19, 31, 0.97)); border-color: rgba(96, 165, 250, 0.40); }
.bb-cal-day { color: #94A3B8; font-size: 0.74rem; font-weight: 700; }
.bb-cal-pnl { font-family: 'Space Grotesk', sans-serif; font-size: 0.86rem; font-weight: 800; }
.bb-cal-sub { color: #94A3B8; font-size: 0.65rem; font-weight: 600; }

.bb-live-pill {
    display: inline-flex; align-items: center; gap: 6px;
    background: linear-gradient(90deg, rgba(59, 130, 246, 0.20), rgba(139, 92, 246, 0.22));
    border: 1px solid rgba(96, 165, 250, 0.50);
    color: #93C5FD; font-size: 0.68rem; font-weight: 800; letter-spacing: 0.10em;
    padding: 3px 11px; border-radius: 99px;
}
.bb-impact-high { display: inline-flex; align-items: center; gap: 5px; background: rgba(244, 63, 94, 0.16); border: 1px solid rgba(251, 113, 133, 0.48); color: #FB7185; font-size: 0.68rem; font-weight: 800; padding: 3px 9px; border-radius: 7px; letter-spacing: 0.06em; }
.bb-impact-med { display: inline-flex; align-items: center; gap: 5px; background: rgba(245, 158, 11, 0.16); border: 1px solid rgba(251, 191, 36, 0.48); color: #FBBF24; font-size: 0.68rem; font-weight: 800; padding: 3px 9px; border-radius: 7px; letter-spacing: 0.06em; }
.bb-impact-low { display: inline-flex; align-items: center; gap: 5px; background: rgba(16, 185, 129, 0.16); border: 1px solid rgba(52, 211, 153, 0.48); color: #34D399; font-size: 0.68rem; font-weight: 800; padding: 3px 9px; border-radius: 7px; letter-spacing: 0.06em; }
.bb-dir-long { display: inline-block; background: rgba(16, 185, 129, 0.16); border: 1px solid rgba(52, 211, 153, 0.48); color: #34D399; font-size: 0.74rem; font-weight: 800; padding: 3px 10px; border-radius: 7px; }
.bb-dir-short { display: inline-block; background: rgba(139, 92, 246, 0.18); border: 1px solid rgba(167, 139, 250, 0.52); color: #C4B5FD; font-size: 0.74rem; font-weight: 800; padding: 3px 10px; border-radius: 7px; }

.bb-ai-pillar {
    background: linear-gradient(160deg, rgba(13, 18, 30, 0.96), rgba(7, 10, 17, 0.99));
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 14px;
    padding: 15px 17px;
    height: 100%;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.06);
}
.bb-ai-pillar-head {
    display: flex;
    align-items: center;
    gap: 9px;
    padding-bottom: 10px;
    margin-bottom: 10px;
    border-bottom: 1px solid rgba(148, 163, 184, 0.14);
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.88rem;
    font-weight: 800;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}
.bb-ai-item {
    color: #CBD5E1;
    font-size: 0.85rem;
    line-height: 1.58;
    padding: 6px 0;
    border-bottom: 1px dashed rgba(148, 163, 184, 0.10);
}
.bb-ai-item:last-child { border-bottom: none; padding-bottom: 0; }

label, [data-testid="stWidgetLabel"] { color: #E2E8F0 !important; font-weight: 600 !important; }
div[data-testid="stTextInput"] input, div[data-testid="stNumberInput"] input, div[data-testid="stDateInput"] input, div[data-testid="stTextArea"] textarea {
    background: #070A11 !important; color: #F8FAFC !important; -webkit-text-fill-color: #F8FAFC !important;
    border: 1px solid rgba(148, 163, 184, 0.28) !important; border-radius: 10px !important;
}
div[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background: #0A0E18 !important; color: #F8FAFC !important;
    border: 1px solid rgba(148, 163, 184, 0.30) !important; border-radius: 10px !important;
}
div[data-testid="stSelectbox"] [data-baseweb="select"] * { color: #F8FAFC !important; }
[data-baseweb="popover"] > div, [data-baseweb="menu"], ul[role="listbox"] {
    background: #0E1320 !important; border: 1px solid rgba(139, 92, 246, 0.42) !important; border-radius: 11px !important;
}
li[role="option"], [role="option"] { background: #0E1320 !important; color: #F8FAFC !important; }
li[role="option"]:hover, [role="option"][aria-selected="true"] {
    background: linear-gradient(90deg, rgba(59, 130, 246, 0.32), rgba(139, 92, 246, 0.32)) !important;
    color: #FFFFFF !important;
}

.stButton > button, .stFormSubmitButton > button {
    background: linear-gradient(115deg, #2563EB 0%, #4F46E5 52%, #7C3AED 100%) !important;
    color: #FFFFFF !important; -webkit-text-fill-color: #FFFFFF !important;
    border: 1px solid rgba(196, 181, 253, 0.50) !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    font-size: 0.78rem !important;
    min-height: 2.38rem !important;
    padding: 0.32rem 0.52rem !important;
    box-shadow: 0 6px 18px rgba(59, 130, 246, 0.24), inset 0 1px 0 rgba(255, 255, 255, 0.20);
    transition: all 0.16s ease;
    white-space: nowrap !important;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    background: linear-gradient(115deg, #3B82F6 0%, #6366F1 52%, #8B5CF6 100%) !important;
    border-color: #F8FAFC !important;
    transform: translateY(-1px);
    box-shadow: 0 8px 22px rgba(139, 92, 246, 0.38);
}
button[kind="secondary"] {
    background: rgba(14, 20, 33, 0.94) !important;
    color: #CBD5E1 !important; -webkit-text-fill-color: #CBD5E1 !important;
    border: 1px solid rgba(148, 163, 184, 0.24) !important;
    box-shadow: none !important;
}
button[kind="secondary"]:hover {
    background: rgba(28, 39, 64, 0.98) !important;
    color: #FFFFFF !important; -webkit-text-fill-color: #FFFFFF !important;
    border-color: #60A5FA !important;
}
div[data-testid="stForm"] {
    background: linear-gradient(155deg, rgba(18, 24, 38, 0.96), rgba(10, 14, 23, 0.99)) !important;
    border: 1px solid rgba(148, 163, 184, 0.26) !important;
    border-radius: 16px !important; padding: 1.15rem 1.25rem;
}
div[data-testid="stExpander"] {
    background: linear-gradient(155deg, rgba(16, 22, 36, 0.96), rgba(10, 14, 23, 0.99)) !important;
    border: 1px solid rgba(139, 92, 246, 0.34) !important;
    border-radius: 14px !important;
    box-shadow: 0 10px 26px rgba(0, 0, 0, 0.36);
}
.stProgress > div > div > div > div { background: linear-gradient(90deg, #3B82F6, #8B5CF6, #C4B5FD); }
.bb-footer { color: #94A3B8; font-size: 0.75rem; border-top: 1px solid rgba(148, 163, 184, 0.20); padding-top: 1rem; margin-top: 2.2rem; }
</style>
""", unsafe_allow_html=True)

CRYPTO_ASSETS = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT", "ADAUSDT", "DOGEUSDT",
    "AVAXUSDT", "LINKUSDT", "TRXUSDT", "DOTUSDT", "LTCUSDT", "TONUSDT",
    "XAUUSD", "EURUSD", "GBPUSD", "AUDCAD.x", "NAS100", "US30", "Other / Custom"
]
TRADING_SESSIONS = ["Asian", "London", "New York"]


def _cc():
    """Currency code of the active account (INR, AED, USD ...). Used in every money label."""
    return st.session_state.get("account_currency", "USD")

DATA_DIR = Path(__file__).with_name("data")
LEGACY_DB_PATH = Path(__file__).with_name("crypto_risk_ai.db")   # old single shared database
SHARED_DB_PATH = DATA_DIR / "shared_market.db"                   # live news cache (same for everyone)

WORLD_TIMEZONES = [
    {"label": "India (New Delhi / Mumbai)", "code": "IST", "tz": "Asia/Kolkata", "keywords": "india ist delhi mumbai bangalore kolkata jaipur"},
    {"label": "UAE (Dubai / Abu Dhabi)", "code": "GST", "tz": "Asia/Dubai", "keywords": "uae dubai abu dhabi gulf gst"},
    {"label": "USA - New York (EST/EDT)", "code": "NY", "tz": "America/New_York", "keywords": "usa united states new york est edt wall street"},
    {"label": "USA - Chicago (CST/CDT)", "code": "CHI", "tz": "America/Chicago", "keywords": "usa chicago central cst"},
    {"label": "USA - Los Angeles (PST/PDT)", "code": "LA", "tz": "America/Los_Angeles", "keywords": "usa california los angeles pst"},
    {"label": "United Kingdom (London)", "code": "LON", "tz": "Europe/London", "keywords": "uk united kingdom london gmt bst britain"},
    {"label": "Europe (Frankfurt / Paris / CET)", "code": "CET", "tz": "Europe/Berlin", "keywords": "europe germany frankfurt paris cet euro"},
    {"label": "Japan (Tokyo)", "code": "JST", "tz": "Asia/Tokyo", "keywords": "japan tokyo jst asia"},
    {"label": "Singapore (SGT)", "code": "SGT", "tz": "Asia/Singapore", "keywords": "singapore sgt asia"},
    {"label": "Australia (Sydney)", "code": "AEST", "tz": "Australia/Sydney", "keywords": "australia sydney aest"},
    {"label": "Saudi Arabia (Riyadh)", "code": "AST", "tz": "Asia/Riyadh", "keywords": "saudi arabia riyadh ast"},
    {"label": "UTC / GMT Global", "code": "UTC", "tz": "UTC", "keywords": "utc gmt global world"}
]


# ---------------------------------------------------------
# WORLD CLOCK: every country + its major time zones (exact time + DST from the IANA database)
# The first 12 entries above keep their position, so a saved timezone choice never changes.
# ---------------------------------------------------------
_TZ_COUNTRIES = {
    "Afghanistan": ["Asia/Kabul"], "Albania": ["Europe/Tirane"], "Algeria": ["Africa/Algiers"], "Angola": ["Africa/Luanda"],
    "Argentina": ["America/Argentina/Buenos_Aires"], "Armenia": ["Asia/Yerevan"],
    "Australia": ["Australia/Sydney", "Australia/Melbourne", "Australia/Brisbane", "Australia/Adelaide", "Australia/Darwin", "Australia/Perth", "Australia/Hobart"],
    "Austria": ["Europe/Vienna"], "Azerbaijan": ["Asia/Baku"], "Bahamas": ["America/Nassau"], "Bahrain": ["Asia/Bahrain"],
    "Bangladesh": ["Asia/Dhaka"], "Barbados": ["America/Barbados"], "Belarus": ["Europe/Minsk"], "Belgium": ["Europe/Brussels"],
    "Belize": ["America/Belize"], "Bhutan": ["Asia/Thimphu"], "Bolivia": ["America/La_Paz"], "Bosnia and Herzegovina": ["Europe/Sarajevo"],
    "Botswana": ["Africa/Gaborone"],
    "Brazil": ["America/Sao_Paulo", "America/Manaus", "America/Fortaleza", "America/Recife", "America/Bahia", "America/Belem", "America/Cuiaba", "America/Campo_Grande", "America/Porto_Velho", "America/Rio_Branco", "America/Noronha"],
    "Brunei": ["Asia/Brunei"], "Bulgaria": ["Europe/Sofia"], "Cambodia": ["Asia/Phnom_Penh"], "Cameroon": ["Africa/Douala"],
    "Canada": ["America/Toronto", "America/Vancouver", "America/Edmonton", "America/Winnipeg", "America/Regina", "America/Halifax", "America/St_Johns"],
    "Cape Verde": ["Atlantic/Cape_Verde"], "Chile": ["America/Santiago"], "China": ["Asia/Shanghai", "Asia/Urumqi"],
    "Colombia": ["America/Bogota"], "Congo (DR)": ["Africa/Kinshasa"], "Costa Rica": ["America/Costa_Rica"], "Croatia": ["Europe/Zagreb"],
    "Cuba": ["America/Havana"], "Cyprus": ["Asia/Nicosia"], "Czech Republic": ["Europe/Prague"], "Denmark": ["Europe/Copenhagen"],
    "Dominican Republic": ["America/Santo_Domingo"], "Ecuador": ["America/Guayaquil", "Pacific/Galapagos"], "Egypt": ["Africa/Cairo"],
    "El Salvador": ["America/El_Salvador"], "Estonia": ["Europe/Tallinn"], "Ethiopia": ["Africa/Addis_Ababa"], "Fiji": ["Pacific/Fiji"],
    "Finland": ["Europe/Helsinki"], "France": ["Europe/Paris"], "French Polynesia": ["Pacific/Tahiti"], "Gambia": ["Africa/Banjul"],
    "Georgia": ["Asia/Tbilisi"], "Germany": ["Europe/Berlin"], "Ghana": ["Africa/Accra"], "Greece": ["Europe/Athens"],
    "Greenland": ["America/Nuuk"], "Guam": ["Pacific/Guam"], "Guatemala": ["America/Guatemala"], "Guyana": ["America/Guyana"],
    "Haiti": ["America/Port-au-Prince"], "Honduras": ["America/Tegucigalpa"], "Hong Kong": ["Asia/Hong_Kong"], "Hungary": ["Europe/Budapest"],
    "Iceland": ["Atlantic/Reykjavik"], "Indonesia": ["Asia/Jakarta", "Asia/Makassar", "Asia/Jayapura"], "Iran": ["Asia/Tehran"],
    "Iraq": ["Asia/Baghdad"], "Ireland": ["Europe/Dublin"], "Israel": ["Asia/Jerusalem"], "Italy": ["Europe/Rome"],
    "Ivory Coast": ["Africa/Abidjan"], "Jamaica": ["America/Jamaica"], "Jordan": ["Asia/Amman"],
    "Kazakhstan": ["Asia/Almaty", "Asia/Aqtobe"], "Kenya": ["Africa/Nairobi"], "Kuwait": ["Asia/Kuwait"], "Kyrgyzstan": ["Asia/Bishkek"],
    "Laos": ["Asia/Vientiane"], "Latvia": ["Europe/Riga"], "Lebanon": ["Asia/Beirut"], "Libya": ["Africa/Tripoli"],
    "Lithuania": ["Europe/Vilnius"], "Luxembourg": ["Europe/Luxembourg"], "Macau": ["Asia/Macau"], "Madagascar": ["Indian/Antananarivo"],
    "Malaysia": ["Asia/Kuala_Lumpur"], "Maldives": ["Indian/Maldives"], "Malta": ["Europe/Malta"], "Mauritius": ["Indian/Mauritius"],
    "Mexico": ["America/Mexico_City", "America/Cancun", "America/Monterrey", "America/Tijuana", "America/Chihuahua", "America/Mazatlan"],
    "Moldova": ["Europe/Chisinau"], "Mongolia": ["Asia/Ulaanbaatar"], "Morocco": ["Africa/Casablanca"], "Mozambique": ["Africa/Maputo"],
    "Myanmar": ["Asia/Yangon"], "Namibia": ["Africa/Windhoek"], "Nepal": ["Asia/Kathmandu"], "Netherlands": ["Europe/Amsterdam"],
    "New Caledonia": ["Pacific/Noumea"], "New Zealand": ["Pacific/Auckland"], "Nicaragua": ["America/Managua"], "Nigeria": ["Africa/Lagos"],
    "North Korea": ["Asia/Pyongyang"], "North Macedonia": ["Europe/Skopje"], "Norway": ["Europe/Oslo"], "Oman": ["Asia/Muscat"],
    "Pakistan": ["Asia/Karachi"], "Palestine": ["Asia/Gaza"], "Panama": ["America/Panama"], "Papua New Guinea": ["Pacific/Port_Moresby"],
    "Paraguay": ["America/Asuncion"], "Peru": ["America/Lima"], "Philippines": ["Asia/Manila"], "Poland": ["Europe/Warsaw"],
    "Portugal": ["Europe/Lisbon", "Atlantic/Azores"], "Puerto Rico": ["America/Puerto_Rico"], "Qatar": ["Asia/Qatar"], "Romania": ["Europe/Bucharest"],
    "Russia": ["Europe/Moscow", "Europe/Kaliningrad", "Asia/Yekaterinburg", "Asia/Novosibirsk", "Asia/Krasnoyarsk", "Asia/Irkutsk", "Asia/Yakutsk", "Asia/Vladivostok", "Asia/Kamchatka"],
    "Rwanda": ["Africa/Kigali"], "Samoa": ["Pacific/Apia"], "Senegal": ["Africa/Dakar"], "Serbia": ["Europe/Belgrade"], "Seychelles": ["Indian/Mahe"],
    "Slovakia": ["Europe/Bratislava"], "Slovenia": ["Europe/Ljubljana"], "Somalia": ["Africa/Mogadishu"], "South Africa": ["Africa/Johannesburg"],
    "South Korea": ["Asia/Seoul"], "Spain": ["Europe/Madrid", "Atlantic/Canary"], "Sri Lanka": ["Asia/Colombo"], "Sudan": ["Africa/Khartoum"],
    "Suriname": ["America/Paramaribo"], "Sweden": ["Europe/Stockholm"], "Switzerland": ["Europe/Zurich"], "Syria": ["Asia/Damascus"],
    "Taiwan": ["Asia/Taipei"], "Tajikistan": ["Asia/Dushanbe"], "Tanzania": ["Africa/Dar_es_Salaam"], "Thailand": ["Asia/Bangkok"],
    "Tonga": ["Pacific/Tongatapu"], "Trinidad and Tobago": ["America/Port_of_Spain"], "Tunisia": ["Africa/Tunis"], "Turkey": ["Europe/Istanbul"],
    "Turkmenistan": ["Asia/Ashgabat"], "Uganda": ["Africa/Kampala"], "Ukraine": ["Europe/Kyiv"],
    "United Kingdom": ["Europe/London"],
    "United States": ["America/New_York", "America/Chicago", "America/Denver", "America/Phoenix", "America/Los_Angeles", "America/Anchorage", "Pacific/Honolulu", "America/Detroit"],
    "Uruguay": ["America/Montevideo"], "Uzbekistan": ["Asia/Tashkent"], "Venezuela": ["America/Caracas"], "Vietnam": ["Asia/Ho_Chi_Minh"],
    "Yemen": ["Asia/Aden"], "Zambia": ["Africa/Lusaka"], "Zimbabwe": ["Africa/Harare"],
    "India": ["Asia/Kolkata"], "United Arab Emirates": ["Asia/Dubai"], "Japan": ["Asia/Tokyo"], "Singapore": ["Asia/Singapore"],
    "Saudi Arabia": ["Asia/Riyadh"],
}
_TZ_CITY_NAME = {
    "Asia/Shanghai": "Beijing / Shanghai", "Asia/Ho_Chi_Minh": "Ho Chi Minh City", "America/Sao_Paulo": "São Paulo",
    "America/Argentina/Buenos_Aires": "Buenos Aires", "America/St_Johns": "St. John's", "America/Port-au-Prince": "Port-au-Prince",
    "America/Port_of_Spain": "Port of Spain", "Asia/Kolkata": "New Delhi / Mumbai", "Asia/Dubai": "Dubai / Abu Dhabi",
    "Asia/Dhaka": "Dhaka", "Asia/Urumqi": "Ürümqi", "Africa/Abidjan": "Abidjan", "Europe/Kyiv": "Kyiv", "Asia/Yangon": "Yangon",
    "Pacific/Tahiti": "Tahiti", "America/Nuuk": "Nuuk", "Asia/Kathmandu": "Kathmandu", "Pacific/Honolulu": "Honolulu",
    "America/Mexico_City": "Mexico City", "America/Sao_Paulo ": "São Paulo", "Atlantic/Canary": "Canary Islands",
    "Atlantic/Azores": "Azores", "Pacific/Galapagos": "Galápagos", "America/Noronha": "Fernando de Noronha",
}


_TZ_ALIASES = {"United States": "usa us america", "United Kingdom": "uk britain england scotland", "United Arab Emirates": "uae emirates dubai",
               "Czech Republic": "czechia", "South Korea": "korea", "North Korea": "korea", "Ivory Coast": "cote d'ivoire", "Myanmar": "burma",
               "Netherlands": "holland", "Congo (DR)": "congo drc", "Turkey": "turkiye"}


def _tz_offset_str(tz):
    try:
        off = datetime.now(ZoneInfo(tz)).utcoffset()
        mins = int(off.total_seconds() // 60)
        sign = "+" if mins >= 0 else "-"
        mins = abs(mins)
        return f"UTC{sign}{mins // 60:02d}:{mins % 60:02d}"
    except Exception:
        return "UTC"


def _tz_code_now(item):
    """Short zone code (IST, BRT, CET...). Original entries keep their fixed code; new ones are read live (DST-correct)."""
    if item.get("code"):
        return item["code"]
    try:
        n = datetime.now(ZoneInfo(item["tz"])).tzname() or ""
        return n if (n.isalpha() and len(n) <= 5) else _tz_offset_str(item["tz"])
    except Exception:
        return "UTC"


def _build_extra_timezones(existing):
    have = {e["tz"] for e in existing}
    out = []
    for country in sorted(_TZ_COUNTRIES):
        for tz in _TZ_COUNTRIES[country]:
            if tz in have:
                continue
            try:
                ZoneInfo(tz)
            except Exception:
                continue  # this computer's timezone database does not know it
            city = _TZ_CITY_NAME.get(tz) or tz.split("/")[-1].replace("_", " ")
            ascii_city = city.replace("ã", "a").replace("ü", "u").replace("á", "a").replace("Ü", "U")
            out.append({
                "label": f"{country} · {city}", "code": None, "tz": tz,
                "keywords": f"{country} {city} {ascii_city} {tz.split('/')[-1].replace('_', ' ')} {_TZ_ALIASES.get(country, '')}".lower()
            })
    return out


WORLD_TIMEZONES += _build_extra_timezones(WORLD_TIMEZONES)


def get_active_now(tz_name="Asia/Kolkata"):
    try:
        return datetime.now(ZoneInfo(tz_name))
    except Exception:
        return datetime.now(timezone(timedelta(hours=5, minutes=30)))


def parse_utc_dt(utc_dt_str):
    return datetime.strptime(utc_dt_str, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)


def convert_utc_str_to_tz(utc_dt_str, tz_name):
    try:
        return parse_utc_dt(utc_dt_str).astimezone(ZoneInfo(tz_name))
    except Exception:
        return get_active_now(tz_name)


def format_live_countdown(dt_utc, now_utc):
    diff_sec = int((dt_utc - now_utc).total_seconds())
    if diff_sec <= 0:
        mins_ago = abs(diff_sec) // 60
        if mins_ago < 60:
            return f"Released {mins_ago}m ago", True
        hrs_ago = mins_ago // 60
        return f"Released {hrs_ago}h ago", True
    hrs = diff_sec // 3600
    mins = (diff_sec % 3600) // 60
    if hrs >= 24:
        days = hrs // 24
        rem_h = hrs % 24
        return f"in {days}d {rem_h}h", False
    if hrs > 0:
        return f"in {hrs}h {mins}m", False
    return f"in {max(mins, 1)}m", False


def crypto_asset_selector(label, key_prefix, default="BTCUSDT", on_change_cb=None):
    choice_key = f"{key_prefix}_asset_choice"
    custom_key = f"{key_prefix}_custom_symbol"
    if choice_key not in st.session_state:
        st.session_state[choice_key] = default if default in CRYPTO_ASSETS else "BTCUSDT"
    sel = st.selectbox(label, CRYPTO_ASSETS, key=choice_key, on_change=on_change_cb)
    if sel == "Other / Custom":
        if custom_key not in st.session_state:
            st.session_state[custom_key] = ""
        return st.text_input("Custom Symbol (e.g. NEARUSDT / AUDCAD.x)", key=custom_key, placeholder="NEARUSDT", on_change=on_change_cb).strip()
    return sel


def alert(level, message, title=None):
    accent, bg, dtitle = {
        "success": ("#34D399", "rgba(16,185,129,0.15)", "OPTIMAL PROTOCOL"),
        "warning": ("#FBBF24", "rgba(245,158,11,0.15)", "ELEVATED EXPOSURE"),
        "danger": ("#FB7185", "rgba(244,63,94,0.16)", "CRITICAL RISK BREACH"),
        "info": ("#60A5FA", "rgba(59,130,246,0.15)", "SYSTEM TELEMETRY")
    }.get(level, ("#94A3B8", "rgba(148,163,184,0.12)", "NOTICE"))
    st.markdown(f'<div style="display:flex;gap:14px;align-items:flex-start;padding:14px 17px;margin:10px 0;background:linear-gradient(115deg,{bg},rgba(10,14,24,0.97) 55%);border:1px solid rgba(148,163,184,0.25);border-left:4px solid {accent};border-radius:13px;"><div style="width:24px;height:24px;border-radius:7px;border:1px solid {accent};color:{accent};display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:900;flex-shrink:0;">◆</div><div><div style="color:{accent};font-size:0.68rem;font-weight:900;letter-spacing:0.14em;text-transform:uppercase;margin-bottom:2px;">{html.escape(title or dtitle)}</div><div style="color:#E2E8F0;font-size:0.89rem;line-height:1.45;">{html.escape(str(message)).replace(chr(10), "<br>")}</div></div></div>', unsafe_allow_html=True)


def hud_card(label, value, subtitle="", value_color="#F8FAFC", tag="", val_id=""):
    th = f'<span style="color:#93C5FD;background:rgba(59,130,246,0.18);border:1px solid rgba(96,165,250,0.38);padding:2px 7px;border-radius:6px;font-size:0.62rem;">{html.escape(tag)}</span>' if tag else ""
    id_attr = f' id="{html.escape(val_id)}"' if val_id else ""
    st.markdown(f'<div class="bb-hud-card"><div class="bb-hud-lbl"><span>{html.escape(label)}</span>{th}</div><div class="bb-hud-val"{id_attr} style="color:{value_color};">{html.escape(str(value))}</div><div class="bb-hud-sub">{html.escape(str(subtitle))}</div></div>', unsafe_allow_html=True)


def render_performance_svg(points, mode="Equity"):
    if not points:
        return '<div style="padding:44px 20px;text-align:center;color:#94A3B8;border:1px dashed rgba(148,163,184,0.28);border-radius:12px;background:rgba(7,10,17,0.8);">No completed trades in this timeframe yet. Add your trades manually in <strong style="color:#E2E8F0;">Trade</strong>.</div>'

    w, h, pl, pr, pt, pb = 1040, 265, 22, 84, 24, 34
    if len(points) == 1:
        points = [("Start", 0.0, ""), points[0]]

    vals = [p[1] for p in points]
    if mode == "Drawdown":
        max_v = 100.0
        min_v = min(vals + [-100.0]) * 1.12
    else:
        max_v = max(vals + [100.0]) * 1.12
        min_v = min(vals + [0.0])
        if min_v >= 0:
            min_v = -max(max_v * 0.12, 50.0)
        else:
            min_v = min_v * 1.15

    span = max(max_v - min_v, 1.0)
    pw, ph = w - pl - pr, h - pt - pb

    def y_of(v):
        return pt + ((max_v - v) / span) * ph

    coords = []
    for i, item in enumerate(points):
        lbl = item[0]
        v = item[1]
        dt_short = item[2] if len(item) > 2 else ""
        x = pl + (i / max(len(points) - 1, 1)) * pw
        y = y_of(v)
        coords.append((x, y, lbl, v, dt_short))

    zero_y = y_of(0.0)
    lpts = " ".join(f"{x:.1f},{y:.1f}" for x, y, _, _, _ in coords)
    apts = f"{coords[0][0]:.1f},{zero_y:.1f} {lpts} {coords[-1][0]:.1f},{zero_y:.1f}"

    if mode == "Drawdown":
        grad_def = '<linearGradient id="tfxDdFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#EF4444" stop-opacity="0.26"/><stop offset="100%" stop-color="#EF4444" stop-opacity="0.02"/></linearGradient>'
        stroke_col = "#EF4444"
        fill_url = "url(#tfxDdFill)"
    else:
        grad_def = '<linearGradient id="tfxEqFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#2563EB" stop-opacity="0.32"/><stop offset="100%" stop-color="#1D4ED8" stop-opacity="0.02"/></linearGradient>'
        stroke_col = "#2563EB"
        fill_url = "url(#tfxEqFill)"

    grid_parts = []
    steps = 5
    for s in range(steps + 1):
        val_tick = max_v - (s / steps) * span
        gy = pt + (s / steps) * ph
        grid_parts.append(
            f'<line x1="{pl}" y1="{gy:.1f}" x2="{w - pr}" y2="{gy:.1f}" stroke="rgba(148,163,184,0.11)" stroke-width="1"/>'
            f'<text x="{w - pr + 12}" y="{gy + 4:.1f}" fill="#64748B" font-size="11" font-family="Inter, Space Grotesk" font-weight="600">{val_tick:,.2f}</text>'
        )

    zero_line = (
        f'<line x1="{pl}" y1="{zero_y:.1f}" x2="{w - pr}" y2="{zero_y:.1f}" stroke="rgba(148,163,184,0.34)" stroke-width="1.2" stroke-dasharray="4,4"/>'
        f'<text x="{w - pr + 12}" y="{zero_y + 4:.1f}" fill="#94A3B8" font-size="11" font-family="Inter, Space Grotesk" font-weight="700">0.00</text>'
    )

    x_labels = []
    n_pts = len(coords)
    tick_count = min(8, n_pts)
    chosen_indices = sorted({round(i * (n_pts - 1) / (tick_count - 1)) for i in range(tick_count)}) if tick_count >= 2 else [0]
    for idx in chosen_indices:
        cx, _, _, _, d_txt = coords[idx]
        if d_txt:
            x_labels.append(f'<text x="{cx:.1f}" y="{h - 8}" text-anchor="middle" fill="#64748B" font-size="11" font-family="Inter, sans-serif" font-weight="600">{html.escape(d_txt)}</text>')

    dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.2" fill="{stroke_col}" stroke="#0A0E18" stroke-width="1.8">'
        f'<title>{html.escape(str(lbl))}: {v:+,.2f} {_cc()}</title></circle>'
        for x, y, lbl, v, _ in coords
    )

    return (
        f'<svg viewBox="0 0 {w} {h}" style="width:100%;height:auto;display:block;overflow:visible;">'
        f'<defs>{grad_def}</defs>'
        f'{"".join(grid_parts)}{zero_line}'
        f'<polygon points="{apts}" fill="{fill_url}"/>'
        f'<polyline fill="none" stroke="{stroke_col}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round" points="{lpts}"/>'
        f'{dots}{"".join(x_labels)}</svg>'
    )


def infer_session(tr):
    exp = str(tr.get("session") or "").strip()
    if exp in TRADING_SESSIONS:
        return exp
    tl = str(tr.get("tags") or "").lower()
    return "Asian" if "asian" in tl else ("New York" if ("new york" in tl or "ny" in tl) else "London")


def _claim_legacy_db_if_any(target_path):
    """The very first device to open the updated app inherits your old data once.
    Every other device starts clean with its own private database."""
    marker = DATA_DIR / ".legacy_claimed"
    if LEGACY_DB_PATH.exists() and not marker.exists():
        try:
            shutil.copyfile(LEGACY_DB_PATH, target_path)
            marker.write_text(DEVICE_ID)
            c = sqlite3.connect(target_path)
            try:
                c.execute("DELETE FROM economic_events_live WHERE source != 'Live User/Feed Sync'")
                c.commit()
            except Exception:
                pass
            c.close()
        except Exception:
            pass


def _acct_db_path(did, acct_id):
    """Account 1 ('main') keeps the original file name, so nothing already saved is lost.
    Every extra account gets its own separate database file."""
    if acct_id in (None, "", "main"):
        return DATA_DIR / f"device_{did}.db"
    safe = re.sub(r"[^a-f0-9]", "", str(acct_id))
    return DATA_DIR / f"device_{did}__{safe}.db"


def get_db(shared=False, account=None):
    DATA_DIR.mkdir(exist_ok=True)
    if shared:
        path = SHARED_DB_PATH
    else:
        did = st.session_state.get("device_id") or _resolve_device_id()
        acct = account or st.session_state.get("account_id") or "main"
        path = _acct_db_path(did, acct)
        if not path.exists() and acct == "main":
            _claim_legacy_db_if_any(path)
    conn = sqlite3.connect(path, check_same_thread=False, timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


def _cols(conn, tbl):
    return {r["name"] for r in conn.execute(f"PRAGMA table_info({tbl})").fetchall()}


def _add_col(conn, tbl, col, kind):
    if col not in _cols(conn, tbl):
        conn.execute(f"ALTER TABLE {tbl} ADD COLUMN {col} {kind}")


def init_database(account=None):
    with get_db(account=account) as conn:
        cols_settings = _cols(conn, "app_settings")
        if cols_settings and "key" not in cols_settings:
            conn.execute("DROP TABLE app_settings")
        conn.execute("CREATE TABLE IF NOT EXISTS app_settings (key TEXT PRIMARY KEY, value TEXT)")

        conn.execute("CREATE TABLE IF NOT EXISTS positions (id INTEGER PRIMARY KEY AUTOINCREMENT, asset TEXT, direction TEXT, entry_price REAL, stop_loss REAL, quantity REAL, leverage INTEGER, created_at TEXT)")
        for c, k in (("asset","TEXT"),("direction","TEXT"),("entry","REAL"),("stop","REAL"),("entry_price","REAL"),("stop_loss","REAL"),("quantity","REAL"),("leverage","INTEGER"),("created_at","TEXT")):
            _add_col(conn, "positions", c, k)
        conn.execute("UPDATE positions SET entry_price=COALESCE(entry_price,entry), stop_loss=COALESCE(stop_loss,stop)")

        conn.execute("CREATE TABLE IF NOT EXISTS trade_journal (id INTEGER PRIMARY KEY AUTOINCREMENT, trade_date TEXT, close_date TEXT, asset TEXT, direction TEXT, session TEXT DEFAULT 'London', entry_price REAL, exit_price REAL, quantity REAL, fees REAL DEFAULT 0, notes TEXT DEFAULT '', pre_trade_analysis TEXT DEFAULT '', post_trade_review TEXT DEFAULT '', emotions TEXT DEFAULT '', lessons_learned TEXT DEFAULT '', rr_target REAL DEFAULT 2.0, rating REAL DEFAULT 8.0, tags TEXT DEFAULT '', checklist_json TEXT DEFAULT '', created_at TEXT, screenshot BLOB, screenshot_mime TEXT, screenshot_name TEXT, exact_pnl REAL)")
        for c, k in (("trade_date","TEXT"),("close_date","TEXT"),("asset","TEXT"),("direction","TEXT"),("session","TEXT DEFAULT 'London'"),("entry","REAL"),("exit","REAL"),("entry_price","REAL"),("exit_price","REAL"),("quantity","REAL"),("fees","REAL DEFAULT 0"),("notes","TEXT DEFAULT ''"),("pre_trade_analysis","TEXT DEFAULT ''"),("post_trade_review","TEXT DEFAULT ''"),("emotions","TEXT DEFAULT ''"),("lessons_learned","TEXT DEFAULT ''"),("rr_target","REAL DEFAULT 2.0"),("rating","REAL DEFAULT 8.0"),("tags","TEXT DEFAULT ''"),("checklist_json","TEXT DEFAULT ''"),("created_at","TEXT"),("screenshot","BLOB"),("screenshot_mime","TEXT"),("screenshot_name","TEXT"),("exact_pnl","REAL")):
            _add_col(conn, "trade_journal", c, k)
        conn.execute("UPDATE trade_journal SET close_date=COALESCE(close_date, trade_date) WHERE close_date IS NULL")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS economic_events_live (
                event_key TEXT PRIMARY KEY,
                utc_dt TEXT NOT NULL,
                currency TEXT NOT NULL,
                impact TEXT NOT NULL,
                title TEXT NOT NULL,
                period TEXT NOT NULL,
                actual TEXT DEFAULT '—',
                forecast TEXT DEFAULT '—',
                previous TEXT DEFAULT '—',
                crypto_beta TEXT DEFAULT 'HIGH',
                source TEXT DEFAULT 'Macro Telemetry DB'
            )
        """)


def load_persisted_settings(account=None):
    with get_db(account=account) as conn:
        rows = conn.execute("SELECT key, value FROM app_settings").fetchall()
    return {r["key"]: r["value"] for r in rows}


def save_persisted_settings(settings_dict, account=None):
    with get_db(account=account) as conn:
        for k, v in settings_dict.items():
            conn.execute("INSERT OR REPLACE INTO app_settings (key, value) VALUES (?, ?)", (str(k), str(v)))


def persist_all_state_now():
    payload = {
        "account_capital": float(st.session_state.get("account_capital", 200000.0)),
        "account_risk_percent": float(st.session_state.get("account_risk_percent", 1.0)),
        "global_daily_dd_limit": float(st.session_state.get("global_daily_dd_limit", 5.0)),
        "global_max_dd_limit": float(st.session_state.get("global_max_dd_limit", 10.0)),
        "account_currency": str(st.session_state.get("account_currency", "USD")),
        "max_trades_per_day": int(st.session_state.get("max_trades_per_day", 5)),
        "loss_streak_break": int(st.session_state.get("loss_streak_break", 3)),
        "min_rr": float(st.session_state.get("min_rr", 2.0)),
        "active_tz_idx": int(st.session_state.get("active_tz_idx", 0)),
        "workspace_page": str(st.session_state.get("workspace_page", "Dashboard")),
        # Risk Calculator Instant & 1s Auto-Saved Values
        "rc_calc_asset_choice": str(st.session_state.get("rc_calc_asset_choice", "BTCUSDT")),
        "rc_calc_custom_symbol": str(st.session_state.get("rc_calc_custom_symbol", "")),
        "rc_dir": str(st.session_state.get("rc_dir", "Long")),
        "rc_entry": float(st.session_state.get("rc_entry", 65000.0)),
        "rc_stop": float(st.session_state.get("rc_stop", 64000.0)),
        "rc_tp": float(st.session_state.get("rc_tp", 67500.0)),
        "rc_leverage": int(st.session_state.get("rc_leverage", 10)),
        "rc_commission": float(st.session_state.get("rc_commission", 5.0)),
        "rc_use_live_eq": "1" if st.session_state.get("rc_use_live_eq", True) else "0",
        # Drawdown alert settings
        "dd_alert_enabled": "1" if st.session_state.get("dd_alert_enabled", True) else "0",
        "dd_alert_sound": "1" if st.session_state.get("dd_alert_sound", True) else "0",
        "dd_alert_threshold": float(st.session_state.get("dd_alert_threshold", 80.0))
    }
    save_persisted_settings(payload)
    st.session_state.last_db_sync_ts = datetime.now(timezone.utc).strftime("%H:%M:%S")


def _make_stable_event_key(curr, d_str, hhmm, title):
    slug = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    return f"live_{curr.lower()}_{d_str}_{hhmm.replace(':', '')}_{slug}"


FEED_URLS = [
    "https://nfs.faireconomy.media/ff_calendar_thisweek.json",
    "https://nfs.faireconomy.media/ff_calendar_nextweek.json",
]
FEED_SOURCE = "Live Market Feed (ForexFactory)"
CUSTOM_SOURCE = "Live User/Feed Sync"
FEED_REFRESH_SECONDS = 600     # real news is re-downloaded every 10 minutes
FEED_RETRY_SECONDS = 120       # if a download fails, try again after 2 minutes
IMPACT_MAP = {"high": "HIGH", "medium": "MED", "low": "LOW"}


def init_shared_db():
    with get_db(shared=True) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS economic_events_live (
                event_key TEXT PRIMARY KEY,
                utc_dt TEXT NOT NULL,
                currency TEXT NOT NULL,
                impact TEXT NOT NULL,
                title TEXT NOT NULL,
                period TEXT NOT NULL,
                actual TEXT DEFAULT '—',
                forecast TEXT DEFAULT '—',
                previous TEXT DEFAULT '—',
                crypto_beta TEXT DEFAULT 'HIGH',
                source TEXT DEFAULT 'Live Market Feed'
            )
        """)
        conn.execute("CREATE TABLE IF NOT EXISTS feed_meta (key TEXT PRIMARY KEY, value TEXT)")


def _meta_get(conn, key, default=""):
    row = conn.execute("SELECT value FROM feed_meta WHERE key=?", (key,)).fetchone()
    return row["value"] if row else default


def _meta_set(conn, key, value):
    conn.execute("INSERT OR REPLACE INTO feed_meta (key, value) VALUES (?, ?)", (key, str(value)))


def _fetch_feed_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (CryptoRiskAI economic calendar)", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=8) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _parse_feed_items(items):
    out = []
    for it in items or []:
        try:
            imp = IMPACT_MAP.get(str(it.get("impact", "")).strip().lower())
            if not imp:          # skips bank holidays / non-market entries
                continue
            raw_dt = str(it.get("date", "")).strip().replace("Z", "+00:00")
            dt = datetime.fromisoformat(raw_dt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            dt_utc = dt.astimezone(timezone.utc)
            title = str(it.get("title", "")).strip()
            curr = str(it.get("country", "")).strip().upper() or "USD"
            if not title:
                continue
            out.append({
                "utc_dt": dt_utc.strftime("%Y-%m-%d %H:%M"),
                "currency": curr,
                "impact": imp,
                "title": title,
                "forecast": str(it.get("forecast") or "").strip() or "—",
                "previous": str(it.get("previous") or "").strip() or "—",
                "actual": str(it.get("actual") or "").strip() or "—",
            })
        except Exception:
            continue
    return out


def refresh_live_calendar(force=False):
    """Downloads the real economic calendar. Safe to call often: it only goes online when the cached copy is old."""
    now = datetime.now(timezone.utc)
    with get_db(shared=True) as conn:
        last_ok = _meta_get(conn, "last_success_ts", "")
        last_try = _meta_get(conn, "last_attempt_ts", "")

    def _age(ts):
        try:
            return (now - datetime.fromisoformat(ts)).total_seconds()
        except Exception:
            return 10**9

    if not force:
        if _age(last_ok) < FEED_REFRESH_SECONDS:
            return True
        if _age(last_try) < FEED_RETRY_SECONDS:
            return False

    with get_db(shared=True) as conn:
        _meta_set(conn, "last_attempt_ts", now.isoformat())

    events, errors = [], []
    for url in FEED_URLS:
        try:
            events.extend(_parse_feed_items(_fetch_feed_json(url)))
        except Exception as exc:
            errors.append(f"{url.rsplit('/', 1)[-1]}: {type(exc).__name__}")

    with get_db(shared=True) as conn:
        if events:
            conn.execute("DELETE FROM economic_events_live WHERE source = ?", (FEED_SOURCE,))
            for ev in events:
                d_str, hhmm = ev["utc_dt"].split(" ")
                ekey = _make_stable_event_key(ev["currency"], d_str, hhmm, ev["title"])
                conn.execute(
                    "INSERT OR REPLACE INTO economic_events_live (event_key, utc_dt, currency, impact, title, period, actual, forecast, previous, crypto_beta, source) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (ekey, ev["utc_dt"], ev["currency"], ev["impact"], ev["title"], "Current", ev["actual"], ev["forecast"], ev["previous"], ev["impact"], FEED_SOURCE)
                )
            _meta_set(conn, "last_success_ts", now.isoformat())
            _meta_set(conn, "last_error", "; ".join(errors))
            return True
        _meta_set(conn, "last_error", "; ".join(errors) or "Feed returned no events")
        return False


def get_calendar_status():
    with get_db(shared=True) as conn:
        ok = _meta_get(conn, "last_success_ts", "")
        err = _meta_get(conn, "last_error", "")
        cnt = conn.execute("SELECT COUNT(*) AS c FROM economic_events_live WHERE source = ?", (FEED_SOURCE,)).fetchone()["c"]
    updated = None
    try:
        updated = datetime.fromisoformat(ok)
    except Exception:
        pass
    return {"updated": updated, "error": err, "feed_count": cnt}


def load_live_economic_events():
    refresh_live_calendar()
    with get_db(shared=True) as conn:
        feed_rows = [dict(r) for r in conn.execute("SELECT * FROM economic_events_live ORDER BY utc_dt ASC, title ASC").fetchall()]
    with get_db() as conn:   # your own manually added / corrected events (private to this device)
        custom_rows = [dict(r) for r in conn.execute("SELECT * FROM economic_events_live WHERE source = ? ORDER BY utc_dt ASC", (CUSTOM_SOURCE,)).fetchall()]
    merged = {}
    for d in feed_rows + custom_rows:       # custom rows come last, so they override the feed
        merged[(d["utc_dt"], d["currency"], d["title"].strip().lower())] = d
    return sorted(merged.values(), key=lambda d: (d["utc_dt"], d["title"]))


def upsert_custom_economic_event(utc_dt_str, currency, impact, title, period, actual, forecast, previous):
    slug = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    ekey = f"custom_{currency.lower()}_{utc_dt_str.replace(' ', '_').replace(':', '')}_{slug}"
    with get_db() as conn:
        conn.execute("""
            INSERT OR REPLACE INTO economic_events_live (event_key, utc_dt, currency, impact, title, period, actual, forecast, previous, crypto_beta, source)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (ekey, utc_dt_str, currency, impact, title, period, actual or "—", forecast or "—", previous or "—", "HIGH", CUSTOM_SOURCE))


def load_positions(tz_name="Asia/Kolkata", tz_code="IST"):
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM positions ORDER BY id").fetchall()
    out = []
    for r in rows:
        d = dict(r)
        ep = d.get("entry_price") if d.get("entry_price") is not None else d.get("entry")
        sp = d.get("stop_loss") if d.get("stop_loss") is not None else d.get("stop")
        if None not in (d.get("asset"), d.get("direction"), ep, sp, d.get("quantity"), d.get("leverage")):
            out.append({
                "db_id": d["id"],
                "Asset": d["asset"],
                "Direction": d["direction"],
                "Entry Price": float(ep),
                "Stop Loss": float(sp),
                "Quantity": float(d["quantity"]),
                "Leverage": int(d["leverage"]),
                "Created At": d.get("created_at") or get_active_now(tz_name).strftime(f"%Y-%m-%d %I:%M %p {tz_code}")
            })
    return out


def save_position(pos, tz_name="Asia/Kolkata", tz_code="IST"):
    vals = {
        "asset": pos["Asset"],
        "direction": pos["Direction"],
        "entry": pos["Entry Price"],
        "entry_price": pos["Entry Price"],
        "stop": pos["Stop Loss"],
        "stop_loss": pos["Stop Loss"],
        "quantity": pos["Quantity"],
        "leverage": pos["Leverage"],
        "created_at": get_active_now(tz_name).strftime(f"%Y-%m-%d %I:%M %p {tz_code}")
    }
    with get_db() as conn:
        cs = [k for k in vals if k in _cols(conn, "positions")]
        conn.execute(f"INSERT INTO positions ({','.join(cs)}) VALUES ({','.join('?' for _ in cs)})", tuple(vals[k] for k in cs))


def delete_position(pid):
    with get_db() as conn:
        conn.execute("DELETE FROM positions WHERE id=?", (int(pid),))


def load_journal():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM trade_journal ORDER BY trade_date DESC, id DESC").fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["entry_price"] = d.get("entry_price") if d.get("entry_price") is not None else d.get("entry")
        d["exit_price"] = d.get("exit_price") if d.get("exit_price") is not None else d.get("exit")
        d["fees"], d["notes"] = float(d.get("fees") or 0.0), d.get("notes") or ""
        if not d.get("pre_trade_analysis") and d["notes"]:
            d["pre_trade_analysis"] = d["notes"]
        d["rr_target"], d["rating"], d["session"] = float(d.get("rr_target") or 2.0), float(d.get("rating") or 8.0), d.get("session") or infer_session(d)
        if None not in (d.get("trade_date"), d.get("asset"), d.get("direction"), d.get("entry_price"), d.get("exit_price"), d.get("quantity")):
            out.append(d)
    return out


def save_journal_trade(tr, tz_name="Asia/Kolkata"):
    vals = {
        "trade_date": tr["trade_date"],
        "close_date": tr.get("close_date") or tr["trade_date"],
        "asset": tr["asset"],
        "direction": tr["direction"],
        "session": tr.get("session") or "London",
        "entry": tr["entry_price"],
        "entry_price": tr["entry_price"],
        "exit": tr["exit_price"],
        "exit_price": tr["exit_price"],
        "quantity": tr["quantity"],
        "fees": tr["fees"],
        "notes": tr.get("notes", ""),
        "pre_trade_analysis": tr.get("pre_trade_analysis", ""),
        "post_trade_review": tr.get("post_trade_review", ""),
        "emotions": tr.get("emotions", ""),
        "lessons_learned": tr.get("lessons_learned", ""),
        "rr_target": float(tr.get("rr_target", 2.0)),
        "rating": float(tr.get("rating", 8.0)),
        "tags": tr.get("tags", ""),
        "checklist_json": tr.get("checklist_json", ""),
        "created_at": get_active_now(tz_name).isoformat(timespec="minutes"),
        "screenshot": tr.get("screenshot"),
        "screenshot_mime": tr.get("screenshot_mime"),
        "screenshot_name": tr.get("screenshot_name"),
        "exact_pnl": tr.get("exact_pnl")
    }
    with get_db() as conn:
        cs = [k for k in vals if k in _cols(conn, "trade_journal")]
        conn.execute(f"INSERT INTO trade_journal ({','.join(cs)}) VALUES ({','.join('?' for _ in cs)})", tuple(vals[k] for k in cs))


def update_journal_entry(tid, upd):
    with get_db() as conn:
        v = {k: val for k, val in upd.items() if k in _cols(conn, "trade_journal")}
        if v:
            conn.execute(f"UPDATE trade_journal SET {', '.join(f'{k}=?' for k in v)} WHERE id=?", tuple(list(v.values()) + [int(tid)]))


def delete_journal_trade(tid):
    with get_db() as conn:
        conn.execute("DELETE FROM trade_journal WHERE id=?", (int(tid),))


# =========================================================
# MULTIPLE TRADING ACCOUNTS  (each account has its own trades, balance, limits & checklist)
# =========================================================
def load_accounts():
    with get_db(account="main") as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS app_settings (key TEXT PRIMARY KEY, value TEXT)")
        row = conn.execute("SELECT value FROM app_settings WHERE key='accounts_json'").fetchone()
    try:
        accts = json.loads(row["value"]) if row else []
        accts = [a for a in accts if isinstance(a, dict) and a.get("id")]
    except Exception:
        accts = []
    if not any(a["id"] == "main" for a in accts):
        accts.insert(0, {"id": "main", "name": "Account 1"})
    return accts


def save_accounts(accts):
    with get_db(account="main") as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS app_settings (key TEXT PRIMARY KEY, value TEXT)")
        conn.execute("INSERT OR REPLACE INTO app_settings (key, value) VALUES ('accounts_json', ?)", (json.dumps(accts),))


def _set_active_account_setting(aid):
    with get_db(account="main") as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS app_settings (key TEXT PRIMARY KEY, value TEXT)")
        conn.execute("INSERT OR REPLACE INTO app_settings (key, value) VALUES ('active_account', ?)", (aid,))


def _resolve_active_account():
    if "account_id" not in st.session_state:
        ids = {a["id"] for a in load_accounts()}
        with get_db(account="main") as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS app_settings (key TEXT PRIMARY KEY, value TEXT)")
            row = conn.execute("SELECT value FROM app_settings WHERE key='active_account'").fetchone()
        aid = row["value"] if row and row["value"] in ids else "main"
        st.session_state["account_id"] = aid
    return st.session_state["account_id"]


def switch_account(aid):
    """Saves the current account, then loads the chosen one with all of ITS data."""
    persist_all_state_now()
    page_now = st.session_state.get("workspace_page", "Dashboard")
    _set_active_account_setting(aid)
    for k in list(st.session_state.keys()):
        if k != "device_id":
            del st.session_state[k]
    st.session_state["account_id"] = aid
    st.session_state["nav_target"] = page_now


def create_account(name, balance, extra=None):
    accts = load_accounts()
    aid = uuid.uuid4().hex[:8]
    accts.append({"id": aid, "name": name})
    save_accounts(accts)
    init_database(account=aid)
    _payload = {"account_capital": float(balance), "active_tz_idx": int(st.session_state.get("active_tz_idx", 0))}
    if extra:
        _payload.update(extra)
    save_persisted_settings(_payload, account=aid)
    return aid


def delete_account(aid):
    if aid == "main":
        return
    save_accounts([a for a in load_accounts() if a["id"] != aid])
    try:
        os.remove(_acct_db_path(st.session_state.get("device_id"), aid))
    except Exception:
        pass


def rename_account(aid, new_name):
    accts = load_accounts()
    for a in accts:
        if a["id"] == aid:
            a["name"] = new_name
    save_accounts(accts)


# =========================================================
# ACCOUNTS & GUARDRAILS · helpers
# =========================================================
_CUR_DATA = [
    ("USD", "$", "US Dollar", "United States"), ("EUR", "€", "Euro", "Eurozone: Germany, France, Italy, Spain"),
    ("GBP", "£", "Pound Sterling", "United Kingdom"), ("INR", "₹", "Indian Rupee", "India"),
    ("AUD", "A$", "Australian Dollar", "Australia"), ("CAD", "C$", "Canadian Dollar", "Canada"),
    ("CHF", "CHF ", "Swiss Franc", "Switzerland"), ("JPY", "¥", "Japanese Yen", "Japan"),
    ("CNY", "¥", "Chinese Yuan", "China"), ("HKD", "HK$", "Hong Kong Dollar", "Hong Kong"),
    ("SGD", "S$", "Singapore Dollar", "Singapore"), ("NZD", "NZ$", "New Zealand Dollar", "New Zealand"),
    ("AED", "AED ", "UAE Dirham", "United Arab Emirates, Dubai"), ("SAR", "SAR ", "Saudi Riyal", "Saudi Arabia"),
    ("QAR", "QAR ", "Qatari Riyal", "Qatar"), ("KWD", "KWD ", "Kuwaiti Dinar", "Kuwait"),
    ("BHD", "BHD ", "Bahraini Dinar", "Bahrain"), ("OMR", "OMR ", "Omani Rial", "Oman"),
    ("ILS", "₪", "Israeli Shekel", "Israel"), ("TRY", "₺", "Turkish Lira", "Turkey"),
    ("EGP", "E£", "Egyptian Pound", "Egypt"), ("ZAR", "R", "South African Rand", "South Africa"),
    ("NGN", "₦", "Nigerian Naira", "Nigeria"), ("KES", "KSh ", "Kenyan Shilling", "Kenya"),
    ("GHS", "GH₵", "Ghanaian Cedi", "Ghana"), ("MAD", "MAD ", "Moroccan Dirham", "Morocco"),
    ("PKR", "Rs ", "Pakistani Rupee", "Pakistan"), ("BDT", "৳", "Bangladeshi Taka", "Bangladesh"),
    ("LKR", "Rs ", "Sri Lankan Rupee", "Sri Lanka"), ("NPR", "Rs ", "Nepalese Rupee", "Nepal"),
    ("AFN", "AFN ", "Afghan Afghani", "Afghanistan"), ("IDR", "Rp ", "Indonesian Rupiah", "Indonesia"),
    ("MYR", "RM", "Malaysian Ringgit", "Malaysia"), ("THB", "฿", "Thai Baht", "Thailand"),
    ("VND", "₫", "Vietnamese Dong", "Vietnam"), ("PHP", "₱", "Philippine Peso", "Philippines"),
    ("KRW", "₩", "South Korean Won", "South Korea"), ("TWD", "NT$", "New Taiwan Dollar", "Taiwan"),
    ("MMK", "K ", "Myanmar Kyat", "Myanmar"), ("KHR", "៛", "Cambodian Riel", "Cambodia"),
    ("LAK", "₭", "Lao Kip", "Laos"), ("MNT", "₮", "Mongolian Tugrik", "Mongolia"),
    ("KZT", "₸", "Kazakhstani Tenge", "Kazakhstan"), ("UZS", "UZS ", "Uzbekistani Som", "Uzbekistan"),
    ("IRR", "IRR ", "Iranian Rial", "Iran"), ("IQD", "IQD ", "Iraqi Dinar", "Iraq"),
    ("JOD", "JOD ", "Jordanian Dinar", "Jordan"), ("LBP", "L£", "Lebanese Pound", "Lebanon"),
    ("RUB", "₽", "Russian Ruble", "Russia"), ("UAH", "₴", "Ukrainian Hryvnia", "Ukraine"),
    ("PLN", "zł", "Polish Zloty", "Poland"), ("CZK", "Kč", "Czech Koruna", "Czech Republic"),
    ("HUF", "Ft", "Hungarian Forint", "Hungary"), ("RON", "lei", "Romanian Leu", "Romania"),
    ("BGN", "лв", "Bulgarian Lev", "Bulgaria"), ("RSD", "RSD ", "Serbian Dinar", "Serbia"),
    ("SEK", "kr ", "Swedish Krona", "Sweden"), ("NOK", "kr ", "Norwegian Krone", "Norway"),
    ("DKK", "kr ", "Danish Krone", "Denmark"), ("ISK", "kr ", "Icelandic Krona", "Iceland"),
    ("MXN", "MX$", "Mexican Peso", "Mexico"), ("BRL", "R$", "Brazilian Real", "Brazil"),
    ("ARS", "AR$", "Argentine Peso", "Argentina"), ("CLP", "CL$", "Chilean Peso", "Chile"),
    ("COP", "CO$", "Colombian Peso", "Colombia"), ("PEN", "S/", "Peruvian Sol", "Peru"),
    ("UYU", "$U", "Uruguayan Peso", "Uruguay"), ("VES", "Bs ", "Venezuelan Bolivar", "Venezuela"),
    ("DOP", "RD$", "Dominican Peso", "Dominican Republic"), ("JMD", "J$", "Jamaican Dollar", "Jamaica"),
    ("TTD", "TT$", "Trinidad Dollar", "Trinidad and Tobago"), ("FJD", "FJ$", "Fijian Dollar", "Fiji"),
    ("MUR", "Rs ", "Mauritian Rupee", "Mauritius"), ("TZS", "TSh ", "Tanzanian Shilling", "Tanzania"),
    ("UGX", "USh ", "Ugandan Shilling", "Uganda"), ("ETB", "Br ", "Ethiopian Birr", "Ethiopia"),
    ("DZD", "DZD ", "Algerian Dinar", "Algeria"), ("TND", "TND ", "Tunisian Dinar", "Tunisia"),
    ("XOF", "CFA ", "West African CFA Franc", "Senegal, Ivory Coast, Mali"),
]
CURRENCIES = {c: sym for c, sym, _, _ in _CUR_DATA}
CURRENCY_INFO = {c: (name, country) for c, _, name, country in _CUR_DATA}


def _cur_label(c):
    n, k = CURRENCY_INFO.get(c, (c, ""))
    return f"{c} · {n} ({k})" if k else f"{c} · {n}"


RISK_PROFILES = {
    "Conservative": {"account_risk_percent": 0.5, "global_daily_dd_limit": 2.0, "global_max_dd_limit": 5.0, "max_trades_per_day": 3, "loss_streak_break": 2, "min_rr": 2.0},
    "Moderate":     {"account_risk_percent": 1.0, "global_daily_dd_limit": 4.0, "global_max_dd_limit": 10.0, "max_trades_per_day": 5, "loss_streak_break": 3, "min_rr": 2.0},
    "Aggressive":   {"account_risk_percent": 2.0, "global_daily_dd_limit": 6.0, "global_max_dd_limit": 12.0, "max_trades_per_day": 10, "loss_streak_break": 4, "min_rr": 1.5},
}

# each guardrail: the saved session key, the quick-pick chips, and the limits for the "Custom" box
GR_SPECS = {
    "risk":   {"canon": "account_risk_percent",  "presets": [0.5, 1, 2, 3],     "kind": "pct", "cmin": 0.05, "cmax": 25.0, "cstep": 0.05},
    "daily":  {"canon": "global_daily_dd_limit", "presets": [2, 3, 4, 5, 6],   "kind": "pct", "cmin": 0.1,  "cmax": 50.0, "cstep": 0.5},
    "maxdd":  {"canon": "global_max_dd_limit",   "presets": [5, 8, 10, 12],    "kind": "pct", "cmin": 0.5,  "cmax": 90.0, "cstep": 0.5},
}
TOP_CURRENCIES = ["INR", "AED", "USD", "EUR", "GBP", "SAR", "SGD", "AUD", "CAD", "JPY"]
GR_OTHER = "🔍 Other"


def _fm(v, sym="$"):
    v = float(v)
    sym = str(sym).replace("$", "&#36;")  # a bare $ would be read as LaTeX by st.markdown
    return f"{sym}{v:,.0f}" if abs(v - round(v)) < 0.005 else f"{sym}{v:,.2f}"


def _gr_label(kind, v):
    if kind == "pct": return f"{v:g}%"
    if kind == "int": return f"{int(v)}"
    return f"1:{v:g}"


def _gr_profile(risk_pct):
    r = float(risk_pct)
    if r <= 0.5: return "Conservative"
    if r <= 1.5: return "Moderate"
    if r <= 2.5: return "Aggressive"
    return "High-risk"


def _gr_init(key):
    """Fills the draft state for one guardrail from the saved value (only if not already drafted)."""
    ss, s = st.session_state, GR_SPECS[key]
    if f"gr_{key}_sel" in ss:
        return
    cur = float(RISK_PROFILES["Moderate"][s["canon"]]) if ss.get("gr_add_mode") else float(ss.get(s["canon"]))
    hit = [p for p in s["presets"] if abs(p - cur) < 1e-9]
    lbl = _gr_label(s["kind"], hit[0]) if hit else "Custom"
    ss[f"gr_{key}_sel"] = lbl
    ss[f"gr_{key}_last"] = lbl


def _gr_value(key):
    ss, s = st.session_state, GR_SPECS[key]
    sel = ss.get(f"gr_{key}_sel") or ss.get(f"gr_{key}_last")
    for p in s["presets"]:
        if sel == _gr_label(s["kind"], p):
            return int(p) if s["kind"] == "int" else float(p)
    cus = ss.get(f"gr_{key}_cus")
    val = cus if cus is not None else ss.get(s["canon"])
    return int(val) if s["kind"] == "int" else float(val)


def _gr_pick(key, label):
    st.session_state[f"gr_{key}_sel"] = label
    st.session_state[f"gr_{key}_last"] = label


def _gr_row(key, title, desc):
    ss, s = st.session_state, GR_SPECS[key]
    opts = [_gr_label(s["kind"], p) for p in s["presets"]] + ["Custom"]
    sel = ss.get(f"gr_{key}_sel") or ss.get(f"gr_{key}_last")
    c_txt, c_chip = st.columns([1.05, 1.9], vertical_alignment="center")
    with c_chip:
        cols = st.columns(len(opts), gap="small")
        for i, o in enumerate(opts):
            with cols[i]:
                st.button(o, key=f"gr_{key}_b{i}", on_click=_gr_pick, args=(key, o),
                          type="primary" if o == sel else "secondary", use_container_width=True)
        if sel == "Custom":
            base = float(ss.get(s["canon"]))
            if s["kind"] == "int":
                st.number_input("Custom value", min_value=int(s["cmin"]), max_value=int(s["cmax"]), value=int(min(max(base, s["cmin"]), s["cmax"])),
                                step=int(s["cstep"]), key=f"gr_{key}_cus", label_visibility="collapsed")
            else:
                st.number_input("Custom value (type your own %)", min_value=float(s["cmin"]), max_value=float(s["cmax"]), value=float(min(max(base, s["cmin"]), s["cmax"])),
                                step=float(s["cstep"]), key=f"gr_{key}_cus", label_visibility="collapsed")
    shown = _gr_label(s["kind"], _gr_value(key))
    with c_txt:
        st.markdown(f'<div class="gr-row-t">{title}</div><div class="gr-row-d">{desc}</div>'
                    f'<div class="gr-sel">✓ {shown} selected</div>', unsafe_allow_html=True)
    st.markdown('<div class="gr-rule"></div>', unsafe_allow_html=True)


def _gr_cur_init():
    ss = st.session_state
    if "gr_cur_sel" in ss:
        return
    cur = "USD" if ss.get("gr_add_mode") else ss.get("account_currency", "USD")
    if cur not in CURRENCIES: cur = "USD"
    ss["gr_cur_sel"] = cur if cur in TOP_CURRENCIES else GR_OTHER
    ss["gr_cur_pending"] = cur  # starting choice inside the search box


def _gr_cur_pick(label):
    st.session_state["gr_cur_sel"] = label


def _gr_cur_value():
    ss = st.session_state
    sel = ss.get("gr_cur_sel") or "USD"
    if sel in TOP_CURRENCIES:
        return sel
    other = ss.get("gr_cur_other") or ss.get("gr_cur_pending") or "USD"
    return other if other in CURRENCIES else "USD"


def _gr_cur_picker():
    ss = st.session_state
    sel = ss.get("gr_cur_sel") or "USD"
    now = _gr_cur_value()
    st.markdown('<div class="gr-row-t" style="margin-top:.4rem;">Account currency</div>'
                '<div class="gr-row-d" style="margin-bottom:.5rem;">Every amount in the app (dashboard, trades, journal, calculator, drawdown, AI) will use this currency.</div>',
                unsafe_allow_html=True)
    opts = TOP_CURRENCIES + [GR_OTHER]
    for r in range(0, len(opts), 6):
        row = opts[r:r + 6]
        cols = st.columns(6, gap="small")
        for i, o in enumerate(row):
            with cols[i]:
                st.button(o, key=f"gr_cur_b{r + i}", on_click=_gr_cur_pick, args=(o,),
                          type="primary" if o == sel else "secondary", use_container_width=True)
    if sel == GR_OTHER:
        codes = sorted(CURRENCIES.keys(), key=lambda c: CURRENCY_INFO[c][1])
        pend = ss.get("gr_cur_pending", "USD")
        st.selectbox("Search country or currency", codes, index=codes.index(pend) if pend in codes else 0,
                     key="gr_cur_other", format_func=_cur_label,
                     help="Click and start typing a country or currency name, e.g. Pakistan, Nepal, Qatar, Yen")
        now = _gr_cur_value()
    st.markdown(f'<div class="gr-sel">✓ {html.escape(_cur_label(now))} selected</div>', unsafe_allow_html=True)


def _gr_save():
    ss = st.session_state
    for k, s in GR_SPECS.items():
        v = _gr_value(k)
        ss[s["canon"]] = int(v) if s["kind"] == "int" else float(v)
    ss["account_capital"] = float(ss.get("gr_balance", ss.get("account_capital", 10000.0)))
    ss["account_currency"] = _gr_cur_value()
    msg = "✓ Account and guardrails saved."
    nm = str(ss.get("gr_name", "")).strip()[:30]
    accts = load_accounts()
    cur_name = next((a["name"] for a in accts if a["id"] == ss.get("account_id")), "")
    if nm and nm != cur_name:
        if nm.lower() in {a["name"].lower() for a in accts if a["id"] != ss.get("account_id")}:
            msg = "!Saved, but the name was not changed: you already have an account with this name."
        else:
            rename_account(ss.get("account_id"), nm)
    persist_all_state_now()
    ss["gr_flash"] = msg


def _gr_reset():
    for k in [k for k in st.session_state.keys() if str(k).startswith("gr_") and k != "gr_flash"]:
        del st.session_state[k]


def _gr_enter_add():
    _gr_reset()
    st.session_state["gr_add_mode"] = True


def _gr_back():
    _gr_reset()
    st.session_state["workspace_page"] = st.session_state.get("acct_back_page", "Dashboard")
    persist_all_state_now()


def _gr_create():
    ss = st.session_state
    nm = str(ss.get("gr_name", "")).strip()[:30]
    accts = load_accounts()
    if not nm:
        ss["gr_flash"] = "!Please type a name for the account."
        return
    if nm.lower() in {a["name"].lower() for a in accts}:
        ss["gr_flash"] = "!You already have an account with this name."
        return
    extra = {}
    for k, sp in GR_SPECS.items():
        v = _gr_value(k)
        extra[sp["canon"]] = int(v) if sp["kind"] == "int" else float(v)
    extra["account_currency"] = _gr_cur_value()
    new_id = create_account(nm, float(ss.get("gr_balance", 10000.0)), extra)
    switch_account(new_id)
    ss["nav_target"] = "Accounts"


def _acct_snapshot(aid):
    ss = st.session_state
    if aid == ss.get("account_id"):
        return {"bal": float(ss.account_capital), "cur": ss.account_currency, "risk": float(ss.account_risk_percent),
                "daily": float(ss.global_daily_dd_limit), "maxdd": float(ss.global_max_dd_limit)}
    try:
        c = load_persisted_settings(account=aid)
    except Exception:
        c = {}
    cur = c.get("account_currency", "USD")
    return {"bal": float(c.get("account_capital", 10000.0)), "cur": cur if cur in CURRENCIES else "USD",
            "risk": float(c.get("account_risk_percent", 1.0)), "daily": float(c.get("global_daily_dd_limit", 5.0)),
            "maxdd": float(c.get("global_max_dd_limit", 10.0))}


def _gr_preview_html(name, bal, sym, cur, d):
    risk, daily, maxdd = float(d["risk"]), float(d["daily"]), float(d["maxdd"])
    mt, stk, rr = int(d["trades"]), int(d["streak"]), float(d["rr"])
    risk_amt, day_amt, dd_amt = bal * risk / 100.0, bal * daily / 100.0, bal * maxdd / 100.0
    losses_budget = int(day_amt // risk_amt) if risk_amt > 0 else 0
    profile = _gr_profile(risk)
    pcls = profile.lower().replace("-", "")
    frac = min(daily / 10.0, 1.0)
    arc = 251.3
    gcol = "#34D399" if daily <= 3 else ("#F59E0B" if daily <= 6 else "#FB7185")
    dots = "".join('<span class="gr-dot"></span>' for _ in range(min(losses_budget, 12))) or '<span class="gr-dot-none">0, one loss breaks the day</span>'
    bars = "".join('<span class="gr-seg"></span>' for _ in range(min(mt, 10)))
    be = 100.0 / (1.0 + rr)
    note = ""
    if risk * mt > daily:
        note = f'<div class="gr-note">If every trade lost, your daily limit ({daily:g}%) would hit after {max(losses_budget, 1)} trade(s), before the {mt} trade cap.</div>'
    return (
        '<div class="gr-prev">'
        f'<div class="gr-prev-top"><div><div class="gr-prev-kick">YOUR GUARDRAILS</div><div class="gr-prev-name">{html.escape(name)}</div></div>'
        f'<span class="gr-chip gr-chip-{pcls}">{profile}</span></div>'
        '<div class="gr-prev-hero">'
        f'<div class="gr-gauge"><svg viewBox="0 0 200 118" width="100%"><path d="M 20 100 A 80 80 0 0 1 180 100" fill="none" stroke="rgba(148,163,184,.16)" stroke-width="14" stroke-linecap="round"/>'
        f'<path d="M 20 100 A 80 80 0 0 1 180 100" fill="none" stroke="{gcol}" stroke-width="14" stroke-linecap="round" stroke-dasharray="{frac * arc:.1f} {arc}"/></svg>'
        f'<div class="gr-gauge-c"><b>{daily:g}%</b><span>daily limit</span></div></div>'
        '<div class="gr-prev-nums">'
        f'<div class="gr-prev-on">On a {_fm(bal, sym)} {html.escape(cur)} account</div>'
        f'<div class="gr-big">{_fm(risk_amt, sym)}</div><div class="gr-big-s">risk per trade</div>'
        f'<div class="gr-big">{_fm(day_amt, sym)}</div><div class="gr-big-s">max loss per day</div>'
        f'<div class="gr-big gr-big-dd">{_fm(dd_amt, sym)}</div><div class="gr-big-s">max drawdown</div></div></div>'
        f'<div class="gr-prev-line"><span>Loss budget</span><b>{losses_budget} losing trade{"s" if losses_budget != 1 else ""} a day</b></div><div class="gr-dots">{dots}</div>'
        f'<div class="gr-prev-line"><span>Trades per day</span><b>{mt} max</b></div><div class="gr-segs">{bars}</div>'
        f'<div class="gr-prev-line"><span>Loss streak break</span><b>after {stk} in a row</b></div>'
        f'<div class="gr-prev-line"><span>Reward to risk</span><b>1:{rr:g}</b></div>'
        f'<div class="gr-rr"><div class="gr-rr-r" style="flex:1;"></div><div class="gr-rr-g" style="flex:{rr:g};"></div></div>'
        f'<div class="gr-prev-foot">Win {be:.0f}% of trades to break even.</div>{note}'
        '</div>'
    )


GR_CSS = """
<style>
.gr-sec { display:flex; align-items:center; gap:10px; font-family:'Space Grotesk',sans-serif; font-weight:800; font-size:.8rem; letter-spacing:.14em; color:#CBD5E1; margin:.2rem 0 .6rem; }
.gr-sec-n { display:inline-flex; align-items:center; justify-content:center; min-width:24px; height:24px; border-radius:8px; background:linear-gradient(135deg,#2563EB,#7C3AED); color:#fff; font-size:.78rem; box-shadow:0 6px 16px rgba(79,70,229,.45); }
.gr-row-t { font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:1.02rem; color:#F8FAFC; }
.gr-row-d { color:#94A3B8; font-size:.8rem; margin-top:2px; }
.gr-rule { height:1px; background:linear-gradient(90deg,rgba(148,163,184,.0),rgba(148,163,184,.22),rgba(148,163,184,.0)); margin:.35rem 0 .55rem; }

/* chips (segmented control / radio) */
div[data-testid="stButtonGroup"] { gap:6px; }
div[data-testid="stButtonGroup"] button { background:rgba(15,21,35,.9) !important; border:1px solid rgba(148,163,184,.22) !important; color:#CBD5E1 !important; border-radius:10px !important; font-weight:700 !important; min-height:2.35rem; transition:all .15s ease; }
div[data-testid="stButtonGroup"] button:hover { border-color:rgba(96,165,250,.7) !important; color:#fff !important; }
div[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"],
div[data-testid="stButtonGroup"] button[kind="segmented_controlActive"] { background:linear-gradient(135deg,#2563EB,#4F46E5) !important; border-color:rgba(147,197,253,.7) !important; color:#fff !important; box-shadow:0 8px 20px rgba(37,99,235,.38); }

/* live preview card */
.gr-prev { background:linear-gradient(160deg,rgba(18,26,44,.98),rgba(8,12,22,.99)); border:1px solid rgba(148,163,184,.26); border-radius:20px; padding:22px 22px 18px; box-shadow:0 26px 60px rgba(0,0,0,.55), inset 0 1px 0 rgba(255,255,255,.08); position:relative; overflow:hidden; }
.gr-prev::before { content:""; position:absolute; inset:-40% -30% auto auto; width:260px; height:260px; background:radial-gradient(circle,rgba(99,102,241,.28),transparent 70%); pointer-events:none; }
.gr-prev-top { display:flex; justify-content:space-between; align-items:flex-start; gap:10px; }
.gr-prev-kick { color:#94A3B8; font-size:.68rem; font-weight:800; letter-spacing:.16em; }
.gr-prev-name { font-family:'Space Grotesk',sans-serif; font-size:1.35rem; font-weight:800; color:#F8FAFC; margin-top:2px; }
.gr-prev-hero { display:flex; align-items:center; gap:18px; margin:14px 0 8px; padding-bottom:16px; border-bottom:1px solid rgba(148,163,184,.16); }
.gr-gauge { position:relative; width:46%; min-width:130px; }
.gr-gauge-c { position:absolute; left:0; right:0; bottom:6%; text-align:center; line-height:1.05; }
.gr-gauge-c b { display:block; font-family:'Space Grotesk',sans-serif; font-size:1.85rem; font-weight:800; color:#F8FAFC; }
.gr-gauge-c span { color:#94A3B8; font-size:.78rem; }
.gr-prev-nums { flex:1; }
.gr-prev-on { color:#94A3B8; font-size:.78rem; margin-bottom:6px; }
.gr-big { font-family:'Space Grotesk',sans-serif; font-weight:800; font-size:1.45rem; color:#F8FAFC; line-height:1.1; }
.gr-big-dd { color:#C4B5FD; }
.gr-big-s { color:#94A3B8; font-size:.76rem; margin-bottom:7px; }
.gr-prev-line { display:flex; justify-content:space-between; align-items:center; margin:12px 0 7px; color:#94A3B8; font-size:.88rem; }
.gr-prev-line b { color:#F8FAFC; font-family:'Space Grotesk',sans-serif; }
.gr-dots { display:flex; gap:8px; flex-wrap:wrap; }
.gr-dot { width:20px; height:20px; border-radius:50%; background:#EF4444; box-shadow:0 0 14px rgba(239,68,68,.55); }
.gr-dot-none { color:#FB7185; font-size:.8rem; font-weight:700; }
.gr-segs { display:flex; gap:6px; }
.gr-seg { flex:1; height:8px; border-radius:6px; background:linear-gradient(90deg,#2563EB,#3B82F6); box-shadow:0 0 12px rgba(59,130,246,.45); }
.gr-rr { display:flex; gap:6px; }
.gr-rr-r, .gr-rr-g { height:10px; border-radius:6px; }
.gr-rr-r { background:linear-gradient(90deg,#F97316,#EF4444); }
.gr-rr-g { background:linear-gradient(90deg,#3B82F6,#2563EB); }
.gr-prev-foot { color:#94A3B8; font-size:.8rem; margin-top:9px; }
.gr-note { margin-top:12px; padding:10px 12px; border-radius:12px; background:rgba(245,158,11,.10); border:1px solid rgba(251,191,36,.35); color:#FCD34D; font-size:.78rem; line-height:1.5; }

/* chips + pills */
.gr-chip { display:inline-block; padding:4px 12px; border-radius:999px; font-size:.74rem; font-weight:800; letter-spacing:.04em; }
.gr-chip-conservative { background:rgba(16,185,129,.16); border:1px solid rgba(52,211,153,.5); color:#34D399; }
.gr-chip-moderate { background:rgba(245,158,11,.16); border:1px solid rgba(251,191,36,.5); color:#FBBF24; }
.gr-chip-aggressive { background:rgba(249,115,22,.16); border:1px solid rgba(251,146,60,.5); color:#FB923C; }
.gr-chip-highrisk { background:rgba(244,63,94,.16); border:1px solid rgba(251,113,133,.5); color:#FB7185; }
.gr-pill { display:inline-block; padding:7px 14px; border-radius:999px; font-size:.8rem; font-weight:800; }
.gr-pill-ok { background:rgba(16,185,129,.14); border:1px solid rgba(52,211,153,.45); color:#34D399; }
.gr-pill-warn { background:rgba(245,158,11,.14); border:1px solid rgba(251,191,36,.5); color:#FBBF24; }

/* live status tiles */
.gr-banner { padding:12px 16px; border-radius:14px; font-size:.9rem; margin-bottom:12px; }
.gr-banner.gr-ok { background:rgba(16,185,129,.10); border:1px solid rgba(52,211,153,.4); color:#6EE7B7; }
.gr-banner.gr-warn { background:rgba(245,158,11,.10); border:1px solid rgba(251,191,36,.45); color:#FCD34D; }
.gr-banner.gr-bad { background:rgba(244,63,94,.12); border:1px solid rgba(251,113,133,.55); color:#FDA4AF; }
.gr-tiles { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:12px; }
.gr-tile { background:linear-gradient(160deg,rgba(18,26,44,.96),rgba(9,13,22,.98)); border:1px solid rgba(148,163,184,.22); border-radius:16px; padding:14px 16px; }
.gr-tile-l { color:#94A3B8; font-size:.66rem; font-weight:800; letter-spacing:.12em; }
.gr-tile-v { font-family:'Space Grotesk',sans-serif; font-weight:800; font-size:1.55rem; color:#F8FAFC; margin:4px 0 8px; }
.gr-tile-s { color:#94A3B8; font-size:.74rem; margin-top:8px; }
.gr-bar { height:7px; border-radius:6px; background:rgba(148,163,184,.16); overflow:hidden; }
.gr-bar-f { height:100%; border-radius:6px; }
.gr-tile.gr-ok .gr-bar-f { background:linear-gradient(90deg,#10B981,#34D399); }
.gr-tile.gr-warn .gr-bar-f { background:linear-gradient(90deg,#F59E0B,#FBBF24); }
.gr-tile.gr-bad .gr-bar-f { background:linear-gradient(90deg,#F43F5E,#FB7185); }
.gr-tile.gr-bad { border-color:rgba(251,113,133,.55); }

/* account cards */
.gr-acct { background:linear-gradient(160deg,rgba(18,26,44,.96),rgba(9,13,22,.98)); border:1px solid rgba(148,163,184,.22); border-radius:18px; padding:16px 18px; min-height:176px; margin-bottom:8px; }
.gr-acct-on { border-color:rgba(96,165,250,.75); box-shadow:0 0 0 1px rgba(96,165,250,.25), 0 18px 40px rgba(37,99,235,.22); }
.gr-acct-top { display:flex; justify-content:space-between; align-items:center; gap:8px; }
.gr-acct-name { font-family:'Space Grotesk',sans-serif; font-weight:800; font-size:1.08rem; color:#F8FAFC; }
.gr-live { color:#34D399; font-size:.68rem; font-weight:800; letter-spacing:.1em; }
.gr-acct-bal { font-family:'Space Grotesk',sans-serif; font-weight:800; font-size:1.7rem; color:#F8FAFC; margin:6px 0 10px; }
.gr-acct-bal span { color:#94A3B8; font-size:.8rem; font-weight:600; }
.gr-acct-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:8px; margin-bottom:12px; }
.gr-acct-grid i { display:block; font-style:normal; color:#94A3B8; font-size:.58rem; font-weight:800; letter-spacing:.1em; }
.gr-acct-grid b { color:#E2E8F0; font-family:'Space Grotesk',sans-serif; font-size:.98rem; }
.gr-acct-add { display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; border-style:dashed; border-color:rgba(148,163,184,.4); }
.gr-add-plus { font-size:2rem; color:#60A5FA; line-height:1; }
.gr-add-t { font-family:'Space Grotesk',sans-serif; font-weight:800; color:#F8FAFC; margin-top:6px; }
.gr-add-s { color:#94A3B8; font-size:.78rem; margin-top:4px; max-width:240px; }

.gr-hero { margin:.9rem 0 1rem; padding:22px 26px; border-radius:20px; border:1px solid rgba(148,163,184,.24); background:linear-gradient(135deg,rgba(37,99,235,.20),rgba(124,58,237,.16) 55%,rgba(9,13,22,.9)); box-shadow:0 22px 50px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.08); }
.gr-hero-k { color:#93C5FD; font-size:.68rem; font-weight:800; letter-spacing:.2em; }
.gr-hero-t { font-family:'Space Grotesk',sans-serif; font-weight:800; font-size:2rem; color:#F8FAFC; margin:4px 0 2px; }
.gr-hero-s { color:#CBD5E1; font-size:.9rem; }
.gr-sel { display:inline-block; margin-top:7px; padding:3px 12px 3px 10px; border-left:3px solid #60A5FA; background:linear-gradient(90deg,rgba(59,130,246,.20),rgba(59,130,246,.02)); color:#BFDBFE; font-size:.76rem; font-weight:800; border-radius:0 8px 8px 0; }
.gr-mini { display:grid; grid-template-columns:repeat(3,1fr); gap:12px; margin:.7rem 0 1rem; }
.gr-mini div { background:rgba(9,13,22,.7); border:1px solid rgba(148,163,184,.2); border-radius:14px; padding:12px 14px; }
.gr-mini i { display:block; font-style:normal; color:#94A3B8; font-size:.62rem; font-weight:800; letter-spacing:.12em; }
.gr-mini b { font-family:'Space Grotesk',sans-serif; font-size:1.3rem; color:#F8FAFC; }
.gr-mini div:last-child b { color:#C4B5FD; }
</style>
"""



_resolve_active_account()
init_database()
init_shared_db()


def _compute_trade_gross_pnl(symbol, direction, ep, xp, q, exact_pnl=None):
    if exact_pnl is not None:
        return float(exact_pnl)
    f = 1 if direction == "Long" else -1
    sym_u = str(symbol).upper()
    if "JPY" in sym_u:
        return ((xp - ep) * f * q * 100000.0) / max(xp, 1.0)
    if any(fx in sym_u for fx in ("EUR", "GBP", "AUD", "NZD", "CAD", "CHF")) and "USDT" not in sym_u:
        return (xp - ep) * f * q * 100000.0
    if "XAU" in sym_u:
        return (xp - ep) * f * q * 100.0
    return (xp - ep) * q * f


def compute_connected_metrics(journal, positions, base_capital, tz_name="Asia/Kolkata"):
    chron = sorted(journal, key=lambda t: (str(t.get("trade_date", "")), int(t.get("id", 0))))
    trades = []
    for t in chron:
        ep, xp, q, fees = float(t["entry_price"]), float(t["exit_price"]), float(t["quantity"]), float(t.get("fees") or 0.0)
        gross = _compute_trade_gross_pnl(t["asset"], t["direction"], ep, xp, q, t.get("exact_pnl"))
        trades.append({
            "id": int(t["id"]),
            "trade_date": str(t["trade_date"])[:10],
            "close_date": str(t.get("close_date") or t["trade_date"])[:10],
            "asset": str(t["asset"]),
            "direction": str(t["direction"]),
            "session": infer_session(t),
            "entry_price": ep,
            "exit_price": xp,
            "quantity": q,
            "fees": fees,
            "gross_pnl": gross,
            "net_pnl": gross - fees,
            "notional": ep * q,
            "rr_target": float(t.get("rr_target") or 2.0),
            "rating": float(t.get("rating") or 8.0),
            "pre_trade_analysis": str(t.get("pre_trade_analysis") or t.get("notes") or ""),
            "post_trade_review": str(t.get("post_trade_review") or ""),
            "emotions": str(t.get("emotions") or ""),
            "lessons_learned": str(t.get("lessons_learned") or ""),
            "tags": str(t.get("tags") or ""),
            "checklist_json": t.get("checklist_json") or "",
            "screenshot": t.get("screenshot"),
            "screenshot_name": t.get("screenshot_name")
        })

    tot = len(trades)
    wins = [r for r in trades if r["net_pnl"] > 0]
    losses = [r for r in trades if r["net_pnl"] < 0]
    breakevens = [r for r in trades if r["net_pnl"] == 0]
    rpnl = sum(r["net_pnl"] for r in trades)
    gp, gl = sum(r["net_pnl"] for r in wins), sum(r["net_pnl"] for r in losses)
    tfees = sum(r["fees"] for r in trades)
    wr = (len(wins) / tot * 100) if tot else 0.0
    avg_w, avg_l = (gp / len(wins)) if wins else 0.0, (gl / len(losses)) if losses else 0.0
    best_t, worst_t = max((r["net_pnl"] for r in trades), default=0.0), min((r["net_pnl"] for r in trades), default=0.0)
    avg_rr = (sum(r["rr_target"] for r in trades) / tot) if tot else 0.0

    cw = mw = cl = ml = 0
    req = peq = float(base_capital)
    mdd = 0.0
    mdd_pct = 0.0
    for r in trades:
        if r["net_pnl"] > 0: cw += 1; mw = max(mw, cw); cl = 0
        elif r["net_pnl"] < 0: cl += 1; ml = max(ml, cl); cw = 0
        else: cw = cl = 0
        req += r["net_pnl"]
        peq = max(peq, req)
        dd_now = peq - req
        if dd_now > mdd:
            mdd = dd_now
            mdd_pct = (mdd / max(peq, 1.0)) * 100.0

    by_day = {}
    for r in trades:
        by_day.setdefault(r["trade_date"], []).append(r)
    day_pnls = {d: sum(x["net_pnl"] for x in items) for d, items in by_day.items()}

    sorted_days = sorted(day_pnls.keys())
    trading_days = len(sorted_days)
    win_days_vals = [day_pnls[d] for d in sorted_days if day_pnls[d] > 0]
    loss_days_vals = [day_pnls[d] for d in sorted_days if day_pnls[d] < 0]
    be_days_cnt = sum(1 for d in sorted_days if day_pnls[d] == 0)

    cwd = mwd = cld = mld = 0
    for d in sorted_days:
        v = day_pnls[d]
        if v > 0: cwd += 1; mwd = max(mwd, cwd); cld = 0
        elif v < 0: cld += 1; mld = max(mld, cld); cwd = 0
        else: cwd = cld = 0

    month_pnls = {}
    for d, v in day_pnls.items():
        ym = d[:7]
        month_pnls[ym] = month_pnls.get(ym, 0.0) + v
    if month_pnls:
        best_m_key = max(month_pnls.keys(), key=lambda k: month_pnls[k])
        worst_m_key = min(month_pnls.keys(), key=lambda k: month_pnls[k])
        best_m_val, best_m_lbl = month_pnls[best_m_key], datetime.strptime(best_m_key, "%Y-%m").strftime("%b %Y")
        worst_m_val, worst_m_lbl = month_pnls[worst_m_key], datetime.strptime(worst_m_key, "%Y-%m").strftime("%b %Y")
        avg_monthly_pnl = sum(month_pnls.values()) / len(month_pnls)
    else:
        best_m_val, best_m_lbl = 0.0, "No Data"
        worst_m_val, worst_m_lbl = 0.0, "No Data"
        avg_monthly_pnl = 0.0

    lt, st_l = [r for r in trades if r["direction"] == "Long"], [r for r in trades if r["direction"] == "Short"]
    wd_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    wd_pnl = {w: 0.0 for w in wd_names}
    for r in trades:
        try: wd_pnl[wd_names[date.fromisoformat(r["trade_date"]).weekday()]] += r["net_pnl"]
        except ValueError: pass

    smap = {}
    for r in trades:
        smap.setdefault(r["asset"], {"pnl": 0.0, "trades": 0, "wins": 0})
        smap[r["asset"]]["pnl"] += r["net_pnl"]; smap[r["asset"]]["trades"] += 1
        if r["net_pnl"] > 0: smap[r["asset"]]["wins"] += 1
    top_syms = sorted([{"symbol": k, "pnl": v["pnl"], "trades": v["trades"], "win_rate": (v["wins"] / v["trades"] * 100) if v["trades"] else 0.0} for k, v in smap.items()], key=lambda x: x["pnl"], reverse=True)

    sstats = {}
    for sn in TRADING_SESSIONS:
        si = [r for r in trades if r["session"] == sn]
        sp, sc, sw = sum(r["net_pnl"] for r in si), len(si), sum(1 for r in si if r["net_pnl"] > 0)
        sstats[sn] = {"pnl": sp, "trades": sc, "win_rate": (sw / sc * 100) if sc else 0.0, "avg_trade": (sp / sc) if sc else 0.0, "volume_share": (sc / tot * 100) if tot else 0.0}

    return {
        "trades": trades, "by_day": by_day, "day_pnls": day_pnls,
        "total_trades": tot, "wins_count": len(wins), "losses_count": len(losses), "be_count": len(breakevens),
        "realized_pnl": rpnl, "gross_profit": gp, "gross_loss": gl, "total_fees": tfees,
        "win_rate": wr, "avg_winner": avg_w, "avg_loser": avg_l, "best_trade": best_t, "worst_trade": worst_t, "avg_rr": avg_rr,
        "max_win_streak": mw, "max_loss_streak": ml, "expectancy": (rpnl / tot) if tot else 0.0,
        "live_equity": float(base_capital) + rpnl, "peak_equity": peq, "max_dd_usd": mdd, "max_dd_pct": mdd_pct,
        "today_realized_pnl": day_pnls.get(get_active_now(tz_name).date().isoformat(), 0.0),
        "trading_days": trading_days, "win_days": len(win_days_vals), "loss_days": len(loss_days_vals), "be_days": be_days_cnt,
        "max_win_days": mwd, "max_loss_days": mld,
        "avg_daily_vol": (sum(r["quantity"] for r in trades) / trading_days) if trading_days else 0.0,
        "avg_daily_pnl": (rpnl / trading_days) if trading_days else 0.0,
        "avg_win_day_pnl": (sum(win_days_vals) / len(win_days_vals)) if win_days_vals else 0.0,
        "avg_loss_day_pnl": (sum(loss_days_vals) / len(loss_days_vals)) if loss_days_vals else 0.0,
        "largest_win_day": max(win_days_vals, default=0.0),
        "largest_loss_day": min(loss_days_vals, default=0.0),
        "best_m_val": best_m_val, "best_m_lbl": best_m_lbl,
        "worst_m_val": worst_m_val, "worst_m_lbl": worst_m_lbl,
        "avg_monthly_pnl": avg_monthly_pnl,
        "long_trades_cnt": len(lt), "short_trades_cnt": len(st_l), "long_pnl": sum(r["net_pnl"] for r in lt), "short_pnl": sum(r["net_pnl"] for r in st_l),
        "long_wr": (sum(1 for r in lt if r["net_pnl"] > 0) / len(lt) * 100) if lt else 0.0, "short_wr": (sum(1 for r in st_l if r["net_pnl"] > 0) / len(st_l) * 100) if st_l else 0.0,
        "weekday_pnl": wd_pnl, "top_symbols": top_syms, "session_stats": sstats, "open_count": len(positions),
        "total_exposure": sum(p["Entry Price"] * p["Quantity"] for p in positions),
        "total_planned_risk": sum(abs(p["Entry Price"] - p["Stop Loss"]) * p["Quantity"] for p in positions)
    }


def compute_dynamic_drawdown_buffers(capital, daily_dd_pct, max_dd_pct, metrics):
    """
    Dynamic Buffer Logic:
    - Base Daily Buffer = capital * (daily_dd_pct / 100)
    - Effective Daily Buffer = Base Daily Buffer + Today's Realized P&L (profits add, losses subtract)
    - Remaining Daily Buffer = Effective Daily Buffer - Open Floating Stop-Loss Risk
    - Effective Max Buffer = Base Max Buffer + Total Realized P&L (profits add, losses subtract)
    """
    base_daily_buf = float(capital) * (float(daily_dd_pct) / 100.0)
    base_max_buf = float(capital) * (float(max_dd_pct) / 100.0)

    today_pnl = float(metrics["today_realized_pnl"])
    total_pnl = float(metrics["realized_pnl"])
    open_risk = float(metrics["total_planned_risk"])

    effective_daily_buf = max(0.0, base_daily_buf + today_pnl)
    remaining_daily_buf = max(0.0, effective_daily_buf - open_risk)

    effective_max_buf = max(0.0, base_max_buf + total_pnl)
    remaining_max_buf = max(0.0, effective_max_buf - open_risk)

    # Loss is measured against the limit you started the day with; profit made today makes the limit bigger.
    daily_loss_consumed = max(0.0, -today_pnl) + open_risk
    daily_util_pct = min((daily_loss_consumed / max(base_daily_buf + max(today_pnl, 0.0), 1.0)) * 100.0, 100.0)

    max_loss_consumed = max(0.0, -total_pnl) + open_risk
    max_util_pct = min((max_loss_consumed / max(base_max_buf + max(total_pnl, 0.0), 1.0)) * 100.0, 100.0)

    return {
        "base_daily_buf": base_daily_buf,
        "base_max_buf": base_max_buf,
        "today_pnl": today_pnl,
        "total_pnl": total_pnl,
        "open_risk": open_risk,
        "effective_daily_buf": effective_daily_buf,
        "remaining_daily_buf": remaining_daily_buf,
        "effective_max_buf": effective_max_buf,
        "remaining_max_buf": remaining_max_buf,
        "daily_util_pct": daily_util_pct,
        "max_util_pct": max_util_pct
    }


def _money(v):
    return f"{v:+,.2f} {st.session_state.get('account_currency', 'USD')}"


def parse_checklist_json(raw):
    try:
        data = json.loads(raw or "{}")
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def audit_single_trade_ai(trade, metrics, base_capital):
    """Personal AI Coach: explains ONE trade in plain English, using your own history for comparison."""
    t = trade
    all_trades = metrics["trades"]
    others = [x for x in all_trades if x["id"] != t["id"]]
    net, gross, fees = t["net_pnl"], t["gross_pnl"], t["fees"]
    ep, xp, direction, session, rating = t["entry_price"], t["exit_price"], t["direction"], t["session"], t["rating"]
    asset = t["asset"]
    won = net > 0

    move_pct = ((xp - ep) / ep * 100.0) if ep else 0.0
    if direction == "Short":
        move_pct = -move_pct
    eq_imp = (net / max(base_capital, 1.0)) * 100.0

    try:
        hold_days = max((date.fromisoformat(t["close_date"]) - date.fromisoformat(t["trade_date"])).days, 0)
    except Exception:
        hold_days = 0
    try:
        weekday = date.fromisoformat(t["trade_date"]).strftime("%A")
    except Exception:
        weekday = ""

    # ---- your own history, used for comparison ----
    same_asset = [x for x in others if x["asset"] == asset]
    same_sess = [x for x in others if x["session"] == session]
    avg_notional = (sum(x["notional"] for x in others) / len(others)) if others else 0.0
    size_ratio = (t["notional"] / avg_notional) if avg_notional else 1.0
    ranked = sorted(all_trades, key=lambda x: x["net_pnl"], reverse=True)
    rank_pos = next((i + 1 for i, x in enumerate(ranked) if x["id"] == t["id"]), 1)

    chron = all_trades  # already sorted oldest -> newest
    idx = next((i for i, x in enumerate(chron) if x["id"] == t["id"]), 0)
    before = chron[:idx]
    prev_trade = before[-1] if before else None
    losing_streak_before = 0
    for x in reversed(before):
        if x["net_pnl"] < 0:
            losing_streak_before += 1
        else:
            break
    same_day = [x for x in chron if x["trade_date"] == t["trade_date"]]
    same_day_before = [x for x in same_day if chron.index(x) < idx]
    pnl_before_today = sum(x["net_pnl"] for x in same_day_before)

    # ---- checklist ----
    checks = parse_checklist_json(t.get("checklist_json"))
    ticked = [k for k, v in checks.items() if v]
    skipped = [k for k, v in checks.items() if not v]
    auto_logged = (t.get("pre_trade_analysis") or "").strip() == "Closed from Live Open Positions"

    # ---- mindset words ----
    emo_text = (t.get("emotions") or "").lower()
    bad_words = [w for w in ("fomo", "revenge", "angry", "greed", "greedy", "fear", "scared", "anxious", "nervous", "rushed", "rush", "impatient", "bored", "tilt", "overconfident", "panic") if w in emo_text]
    good_words = [w for w in ("calm", "patient", "disciplined", "focused", "confident", "plan", "waited", "relaxed") if w in emo_text]

    strengths, mistakes, improvements = [], [], []

    # ---------- result ----------
    if won:
        strengths.append(f"You made {_money(net)} on this trade. Price moved {abs(move_pct):.2f}% in your favour.")
    else:
        strengths.append(f"You lost {abs(net):,.2f} {_cc()}, which is {abs(eq_imp):.2f}% of your account. That is a normal, survivable loss." if abs(eq_imp) <= 1.5 else "You took the loss and logged it honestly. That is the first step to fixing it.")

    if not won and abs(eq_imp) > 1.5:
        mistakes.append(f"This one trade cost {abs(eq_imp):.2f}% of your account. That is too big. Most traders keep one loss to 1% or less.")
        improvements.append("Before you enter, use the Risk Calculator. It tells you the exact size so a stop loss hit costs you about 1%.")
    elif not won:
        mistakes.append(f"Price went {abs(move_pct):.2f}% against you. Ask yourself: did I enter too early, before price confirmed the move?")
        improvements.append("Wait for one more candle to close in your direction before you enter. It is slower, but it removes many early entries.")

    if won and move_pct < 0.8:
        improvements.append("You won, but the move was small. Try taking half the profit at 1.5x your risk and moving your stop loss to your entry price, so a winner can never turn into a loser.")

    # ---------- fees ----------
    fee_share = (fees / abs(gross) * 100.0) if gross else 0.0
    if gross > 0 and fees > gross * 0.25:
        mistakes.append(f"Fees took {fee_share:.0f}% of your profit ({fees:,.2f} {_cc()} out of {gross:,.2f} {_cc()}).")
        improvements.append("Use limit orders instead of market orders. They usually have lower fees.")
    elif fees > 0 and gross <= 0:
        mistakes.append(f"You also paid {fees:,.2f} {_cc()} in fees on a losing trade, so the real loss is a little bigger.")

    # ---------- checklist ----------
    if checks:
        if skipped:
            mistakes.append(f"You did not tick {len(skipped)} item(s) of your own checklist: {', '.join(skipped)}.")
            improvements.append("Do not press the buy/sell button until every box on your checklist is ticked. You wrote these rules for a reason.")
        else:
            strengths.append(f"You ticked all {len(ticked)} items on your pre-trade checklist. That is real discipline.")
    elif not auto_logged:
        improvements.append("Create a Pre-Trade Checklist in the Trade page and tick it before each trade. This trade has no checklist saved.")

    # ---------- notes & review ----------
    if not t["post_trade_review"].strip():
        mistakes.append("You did not write a post-trade review. Without it, the same mistake is easy to repeat.")
        improvements.append("Write 2 lines after every trade: what went well, and what you would change.")
    else:
        strengths.append("You wrote a post-trade review. Reviewing trades is how traders improve.")

    # ---------- mindset ----------
    if bad_words:
        mistakes.append(f"Your notes mention: {', '.join(bad_words)}. Trading in that state usually leads to bad entries.")
        improvements.append("When you feel this way, stop for 15 minutes, take a walk, then look at the chart again.")
    elif good_words:
        strengths.append(f"Your mindset notes look healthy ({', '.join(good_words)}).")

    if rating < 6.5:
        mistakes.append(f"You scored your own execution {rating:.1f}/10. That tells me you were not happy with how you took this trade.")
        improvements.append("Only trade setups that you would score 8/10 or higher. Skip the rest.")
    elif rating >= 8 and not won:
        strengths.append(f"You rated the execution {rating:.1f}/10 even though it lost. A good process can still lose. Judge yourself on the process, not on one result.")

    # ---------- habits ----------
    if len(same_day) >= 4:
        mistakes.append(f"This was trade {len(same_day_before) + 1} of {len(same_day)} that day. Many trades in one day often means overtrading.")
        improvements.append("Set a daily limit, for example 3 trades. After that, close the chart.")
    if prev_trade and prev_trade["net_pnl"] < 0 and not won and prev_trade["trade_date"] == t["trade_date"]:
        mistakes.append("You took this trade right after a loss on the same day. This is a common 'revenge trade' pattern.")
        improvements.append("After a loss, wait at least 30 minutes before the next trade.")
    if losing_streak_before >= 3:
        mistakes.append(f"You had lost {losing_streak_before} trades in a row before this one. Trading while on a losing streak is risky.")
        improvements.append("After 3 losses in a row, stop for the day and review your trades.")
    if size_ratio >= 1.8 and len(others) >= 2:
        mistakes.append(f"This position was {size_ratio:.1f}x bigger than your usual trade size.")
        improvements.append("Keep your size steady. Raise it only when you have a long run of good results.")
    elif size_ratio <= 0.5 and len(others) >= 2 and won:
        improvements.append(f"This position was only {size_ratio:.1f}x your usual size, so the win was small. When your setup is strong, you can use your normal size.")

    sp = metrics["session_stats"].get(session, {})
    if sp.get("trades", 0) >= 3 and sp.get("pnl", 0.0) < 0:
        mistakes.append(f"Overall you are losing money in the {session} session ({_money(sp['pnl'])}).")
        improvements.append(f"Trade smaller, or skip, the {session} session until your results improve.")

    if t["rr_target"] < 1.5:
        mistakes.append(f"Your planned reward-to-risk was only 1 : {t['rr_target']:.1f}. You need to win very often for that to pay off.")
        improvements.append("Aim for at least 1 : 2. That means your target is double your stop loss distance.")

    if not mistakes:
        mistakes.append("I could not find any clear mistake in this trade. Good job.")
    if not improvements:
        improvements.append("Keep doing exactly what you did here: same size, same checks, same patience.")

    # ---------- deep dive sections ----------
    deep = []

    money = [
        f"You {'bought' if direction == 'Long' else 'sold (short)'} {t['quantity']:.4f} of {asset} at {ep:,.5f} and closed at {xp:,.5f}.",
        f"Price moved {move_pct:+.2f}% in the direction you wanted. Before fees you made {_money(gross)}.",
        f"Fees were {fees:,.2f} {_cc()}, so your final result is {_money(net)}.",
        f"This trade changed your account by {eq_imp:+.2f}% (on {base_capital:,.0f} {_cc()}).",
    ]
    if others:
        money.append(f"Your position was about {size_ratio:.1f}x your normal size ({t['notional']:,.0f} {_cc()} vs {avg_notional:,.0f} {_cc()} on average).")
    deep.append(("💰", "Money Check", money))

    timing = [f"Session: {session}. Day: {weekday or 'n/a'}. You held the trade for {'less than a day' if hold_days == 0 else f'{hold_days} day(s)'}."]
    timing.append(f"This was trade number {len(same_day_before) + 1} of {len(same_day)} on {t['trade_date']}.")
    if same_day_before:
        timing.append(f"Your earlier trades that day made {_money(pnl_before_today)} before this one.")
    if prev_trade:
        timing.append(f"The trade before this one was a {'win' if prev_trade['net_pnl'] > 0 else 'loss'} on {prev_trade['asset']} ({_money(prev_trade['net_pnl'])}).")
    else:
        timing.append("This is your first logged trade, so there is nothing to compare with yet.")
    deep.append(("⏱", "Timing & Habits", timing))

    mind = []
    mind.append(f"You gave this trade {rating:.1f}/10 for execution.")
    if won and rating < 6.5:
        mind.append("You won but scored yourself low. That can mean the win was lucky. Do not copy lucky wins.")
    elif (not won) and rating >= 8:
        mind.append("You lost but scored yourself high. That is fine if you followed your plan. A good trade can still lose.")
    elif won and rating >= 8:
        mind.append("You won and scored yourself high. Write down exactly what you did, so you can repeat it.")
    else:
        mind.append("You lost and scored yourself low. Good that you are honest. Find the one thing you would change.")
    mind.append(f"Your feelings note: \"{t['emotions'].strip()}\"." if t["emotions"].strip() else "You did not write how you felt. Add one line next time: calm, rushed, scared, or greedy?")
    deep.append(("🧠", "Mindset Check", mind))

    comp = []
    if others:
        comp.append(f"This trade ranks #{rank_pos} out of {len(all_trades)} of your trades by profit.")
        if same_asset:
            a_wr = sum(1 for x in same_asset if x["net_pnl"] > 0) / len(same_asset) * 100
            a_pnl = sum(x["net_pnl"] for x in same_asset)
            comp.append(f"On {asset} your other {len(same_asset)} trade(s): {a_wr:.0f}% wins, total {_money(a_pnl)}.")
        else:
            comp.append(f"This is the first time you traded {asset}.")
        if same_sess:
            s_wr = sum(1 for x in same_sess if x["net_pnl"] > 0) / len(same_sess) * 100
            s_pnl = sum(x["net_pnl"] for x in same_sess)
            comp.append(f"In the {session} session your other {len(same_sess)} trade(s): {s_wr:.0f}% wins, total {_money(s_pnl)}.")
        if metrics["avg_winner"] > 0 and won:
            comp.append(f"Your average winning trade is {_money(metrics['avg_winner'])}. This one was {'above' if net >= metrics['avg_winner'] else 'below'} that.")
        if metrics["avg_loser"] < 0 and not won:
            comp.append(f"Your average losing trade is {_money(metrics['avg_loser'])}. This one was {'bigger' if net < metrics['avg_loser'] else 'smaller'} than that.")
    else:
        comp.append("Log more trades and I will compare this one with your pairs, sessions and averages.")
    deep.append(("📊", "Compared With Your Other Trades", comp))

    rules = []
    if checks:
        rules.append(f"Checklist: {len(ticked)} of {len(checks)} items ticked.")
        rules += [f"✅ {k}" for k in ticked] + [f"⬜ Not ticked: {k}" for k in skipped]
    elif auto_logged:
        rules.append("This trade was closed from Open Positions, so no checklist was filled in.")
    else:
        rules.append("No checklist was saved with this trade.")
    deep.append(("✅", "Rules & Checklist", rules))

    # ---------- plain summary + next steps ----------
    verdict = "a winning" if won else "a losing"
    top_mistake = mistakes[0] if "could not find" not in mistakes[0] else ""
    summary = (
        f"This was {verdict} {direction.lower()} trade on {asset} in the {session} session. "
        f"You ended with {_money(net)} ({eq_imp:+.2f}% of your account). "
        + (f"The main thing to work on: {top_mistake}" if top_mistake else "Your execution looked clean.")
    )

    plan = improvements[:4]
    return {"move_pct": move_pct, "strengths": strengths, "mistakes": mistakes, "improvements": improvements, "deep": deep, "summary": summary, "plan": plan}


def _extract_numeric(val_str):
    if not val_str or val_str == "—":
        return None
    cleaned = "".join(ch for ch in str(val_str) if ch.isdigit() or ch in ".-")
    try:
        return float(cleaned)
    except Exception:
        return None


def autonomous_ai_news_research(ev, is_released):
    title = ev.get("title", "Economic Release")
    curr = ev.get("currency", "USD")
    actual_s = ev.get("actual", "—")
    forecast_s = ev.get("forecast", "—")
    prev_s = ev.get("previous", "—")
    impact = ev.get("impact", "MED")

    act_v = _extract_numeric(actual_s)
    fc_v = _extract_numeric(forecast_s)
    pr_v = _extract_numeric(prev_s)

    bull_prob = 54
    delta_note = f"Forecast ({forecast_s}) vs Previous ({prev_s})"

    if is_released and act_v is not None and fc_v is not None:
        diff = act_v - fc_v
        delta_note = f"Released Actual ({actual_s}) vs Consensus Forecast ({forecast_s})"
        if any(k in title.lower() for k in ["unemployment", "cpi", "inflation", "claims"]):
            bull_prob = 82 if diff < 0 else (34 if diff > 0 else 58)
        elif "payroll" in title.lower() or "nfp" in title.lower():
            bull_prob = 84 if diff < 0 else (36 if diff > 15 else 62)
        else:
            bull_prob = 79 if diff > 0 else (40 if diff < 0 else 56)
    elif fc_v is not None and pr_v is not None:
        diff = fc_v - pr_v
        if any(k in title.lower() for k in ["unemployment", "cpi", "inflation", "claims"]):
            bull_prob = 81 if diff < 0 else (38 if diff > 0 else 58)
        elif "payroll" in title.lower() or "nfp" in title.lower():
            bull_prob = 83 if diff <= 90 else 41
        else:
            bull_prob = 78 if diff > 0 else (42 if diff < 0 else 57)
    elif "balance sheet" in title.lower() or "etf" in title.lower():
        bull_prob = 85

    bear_prob = 100 - bull_prob
    t_low = title.lower()

    if any(k in t_low for k in ["nfp", "payroll", "adp", "jolts", "unemployment", "claims"]):
        htf_structure = "4H Bullish BOS (Higher Highs Intact above Daily EQ)"
        liquidity_pool = "Buy-Side Liquidity (BSL) resting above Equal Highs (+2.4%)"
        zone_area = "DISCOUNT ZONE (38.2% - 50.0% HTF Fib OTE)"
        order_block = "4H Bullish Order Block (Unmitigated Institutional Demand)"
    elif any(k in t_low for k in ["cpi", "inflation", "earnings", "prices"]):
        htf_structure = "Daily Range Expansion — Sweeping Internal Range Liquidity"
        liquidity_pool = "Sell-Side Liquidity (SSL) Sweep below Asia/London Lows"
        zone_area = "DEEP DISCOUNT (61.8% - 70.5% OTE Confluence)"
        order_block = "Daily Demand Order Block + 4H Fair Value Gap (FVG)"
    elif any(k in t_low for k in ["etf", "cftc", "cme", "stablecoin", "balance sheet"]):
        htf_structure = "Weekly & Daily Bullish Order Flow (Strong Displacement)"
        liquidity_pool = "External Range Buy-Side Liquidity (Weekly Swing High)"
        zone_area = "EQUILIBRIUM -> PREMIUM EXPANSION"
        order_block = "4H Breaker Block + Institutional Accumulation Base"
    else:
        htf_structure = "4H Consolidation inside Premium/Discount Dealing Range"
        liquidity_pool = "Dual-Sided Liquidity Raid (London Highs & Lows)"
        zone_area = "DISCOUNT RETRACEMENT (Optimal Risk-to-Reward Pocket)"
        order_block = "4H Institutional Mitigation Block"

    if bull_prob >= 58:
        regime = "BULLISH SMC STRUCTURE · HIGH-PROBABILITY LONG BIAS"
        regime_color = "#34D399"
        stance = "Wait for initial release spike to sweep Sell-Side Liquidity into the 4H Discount Order Block; execute Long once 15m Market Structure Shift (MSS) confirms."
    elif bull_prob <= 44:
        regime = "BEARISH / DXY STRENGTH · SUPPLY REJECTION BIAS"
        regime_color = "#FB7185"
        stance = "DXY yield strength pressures risk assets; fade weak bounces into 4H Bearish Supply Order Block targeting Sell-Side Liquidity below London lows."
    else:
        regime = "RANGE EQUILIBRIUM · TWO-SIDED LIQUIDITY RAID"
        regime_color = "#FBBF24"
        stance = "Market sits near 50% Equilibrium; avoid chasing initial T-0 wicks and trade confirmed false breakouts back toward range equilibrium."

    status_txt = "POST-RELEASE TELEMETRY" if is_released else "PRE-RELEASE SMC PROBABILITY MODEL"
    risk_cap = "0.5% max risk per trade during high-impact volatility window" if impact == "HIGH" else "1.0% standard risk cap with Limit Post-Only execution"

    ai_report = (
        f"[{status_txt} · {ev.get('source', 'Macro DB')}] Analyzing {title} ({curr}): {delta_note}. "
        f"Cross-asset correlation models align DXY treasury yield sensitivity with High Timeframe Order Blocks and liquidity sweeps."
    )
    execution_plan = f"SMC Execution Protocol: {stance} Allow the initial 5-minute spread expansion to settle before entering."
    risk_protocol = f"Enforce {risk_cap}. Place Stop-Loss strictly beyond the HTF Order Block invalidation level and trail to breakeven at 1:1.5 R:R."

    return {
        "regime": regime,
        "regime_color": regime_color,
        "bull_prob": bull_prob,
        "bear_prob": bear_prob,
        "htf_structure": htf_structure,
        "liquidity_pool": liquidity_pool,
        "zone_area": zone_area,
        "order_block": order_block,
        "ai_report": ai_report,
        "execution_plan": execution_plan,
        "risk_protocol": risk_protocol
    }


# =========================================================
# PERSISTENT SESSION STATE BOOTSTRAP FROM SQLITE DB
# =========================================================
_saved_cfg = load_persisted_settings()


def _load_checklist_from_cfg(cfg):
    try:
        items = json.loads(cfg.get("pre_trade_checklist", "[]"))
        return [str(i).strip() for i in items if str(i).strip()]
    except Exception:
        return []


_init_defaults = [
    ("workspace_page", "Dashboard"),  # every new session starts on the Dashboard
    ("active_tz_idx", int(_saved_cfg.get("active_tz_idx", 0))),
    ("account_capital", float(_saved_cfg.get("account_capital", 200000.0))),
    ("account_risk_percent", float(_saved_cfg.get("account_risk_percent", 1.0))),
    ("global_daily_dd_limit", float(_saved_cfg.get("global_daily_dd_limit", 5.0))),
    ("global_max_dd_limit", float(_saved_cfg.get("global_max_dd_limit", 10.0))),
    ("account_currency", _saved_cfg.get("account_currency", "USD") if _saved_cfg.get("account_currency", "USD") in CURRENCIES else "USD"),
    ("max_trades_per_day", int(float(_saved_cfg.get("max_trades_per_day", 5)))),
    ("loss_streak_break", int(float(_saved_cfg.get("loss_streak_break", 3)))),
    ("min_rr", float(_saved_cfg.get("min_rr", 2.0))),
    # Risk Calculator Persistent Widget Keys
    ("rc_calc_asset_choice", _saved_cfg.get("rc_calc_asset_choice", "BTCUSDT")),
    ("rc_calc_custom_symbol", _saved_cfg.get("rc_calc_custom_symbol", "")),
    ("rc_dir", _saved_cfg.get("rc_dir", "Long")),
    ("rc_entry", float(_saved_cfg.get("rc_entry", 65000.0))),
    ("rc_stop", float(_saved_cfg.get("rc_stop", 64000.0))),
    ("rc_tp", float(_saved_cfg.get("rc_tp", 67500.0))),
    ("rc_leverage", int(_saved_cfg.get("rc_leverage", 10))),
    ("rc_commission", float(_saved_cfg.get("rc_commission", 5.0))),
    ("rc_use_live_eq", _saved_cfg.get("rc_use_live_eq", "1") == "1"),
    # Drawdown alert + custom pre-trade checklist
    ("dd_alert_enabled", _saved_cfg.get("dd_alert_enabled", "1") == "1"),
    ("dd_alert_sound", _saved_cfg.get("dd_alert_sound", "1") == "1"),
    ("dd_alert_threshold", float(_saved_cfg.get("dd_alert_threshold", 80.0))),
    ("dd_alert_threshold_int", int(float(_saved_cfg.get("dd_alert_threshold", 80.0)))),
    ("dd_alert_force_test", False),
    ("pre_trade_checklist_items", _load_checklist_from_cfg(_saved_cfg)),
    ("chk_editor_text", "\n".join(_load_checklist_from_cfg(_saved_cfg))),
    # UI Ephemeral States
    ("show_tz_search", False),
    ("tz_search_query", ""),
    ("cal_year", get_active_now("Asia/Kolkata").year),
    ("cal_month", get_active_now("Asia/Kolkata").month),
    ("selected_cal_date", None),
    ("selected_journal_trade_id", None),
    ("show_add_trade_box", False),
    ("show_add_account", False),
    ("ecal_day_tab", "All"),
    ("selected_ecal_id", None),
    ("show_ecal_sync_box", False),
    ("last_db_sync_ts", datetime.now(timezone.utc).strftime("%H:%M:%S"))
]
for k, v in _init_defaults:
    if k not in st.session_state:
        st.session_state[k] = v

# Background 1-Second Auto-Save & Telemetry Heartbeat
if hasattr(st, "fragment"):
    @st.fragment(run_every="1s")
    def _one_second_autosave_heartbeat():
        persist_all_state_now()
    _one_second_autosave_heartbeat()

pages = ["Dashboard", "Accounts", "Risk Calculator", "Trade", "Drawdown Monitor", "AI Analyst", "Overview"]
if "nav_target" in st.session_state:
    tp = st.session_state.pop("nav_target")
    if tp in pages:
        st.session_state.workspace_page = tp
        persist_all_state_now()

active_tz = WORLD_TIMEZONES[st.session_state.active_tz_idx]
tz_name = active_tz["tz"]
tz_code = _tz_code_now(active_tz)
now_local = get_active_now(tz_name)
now_utc = datetime.now(timezone.utc)
clean_time_str = now_local.strftime("%I:%M %p")

# =========================================================
# TOP COMMAND DOCK
# =========================================================
st.markdown('<div class="bb-nav-dock">', unsafe_allow_html=True)
nav_brand_col, nav_tz_col, nav_pills_col = st.columns([1.65, 1.35, 7.0], vertical_alignment="center")
with nav_brand_col:
    st.markdown(
        '<div class="bb-brand-badge">'
        '<span class="bb-brand-icon">◈</span>'
        '<span class="bb-brand-text">CRYPTO RISK AI</span>'
        '</div>',
        unsafe_allow_html=True
    )
with nav_tz_col:
    if st.button(
        f"🕒 {tz_code} {clean_time_str} ▾",
        key="toggle_tz_search_btn",
        type="secondary",
        use_container_width=True,
        help="Live Timezone Clock"
    ):
        st.session_state.show_tz_search = not st.session_state.show_tz_search
        st.rerun()
with nav_pills_col:
    pill_cols = st.columns([0.95, 1.25, 0.72, 1.42, 0.96, 0.86])
    for idx, p_name in enumerate([p for p in pages if p != "Accounts"]):
        with pill_cols[idx]:
            if st.button(
                p_name,
                key=f"top_nav_{p_name}",
                type="primary" if st.session_state.workspace_page == p_name else "secondary",
                use_container_width=True
            ):
                st.session_state.workspace_page = p_name
                persist_all_state_now()
                st.rerun()

# Synchronized Live Clock
components.html(
    f"""
    <script>
    (function() {{
        const tz = {json.dumps(tz_name)};
        const code = {json.dumps(tz_code)};
        function updateLiveClock() {{
            try {{
                const pDoc = window.parent.document;
                const now = new Date();
                const fmt = new Intl.DateTimeFormat('en-US', {{
                    timeZone: tz,
                    hour: '2-digit',
                    minute: '2-digit',
                    hour12: true
                }}).format(now);
                const btns = pDoc.querySelectorAll('button');
                btns.forEach(b => {{
                    if (b.innerText && b.innerText.includes('🕒') && b.innerText.includes('▾')) {{
                        const targetTxt = '🕒 ' + code + ' ' + fmt + ' ▾';
                        if (b.innerText !== targetTxt) b.innerText = targetTxt;
                    }}
                }});
                pDoc.querySelectorAll('.tz-live').forEach(el => {{
                    try {{
                        const t = new Intl.DateTimeFormat('en-US', {{ timeZone: el.dataset.tz, hour: '2-digit', minute: '2-digit', hour12: true }}).format(now);
                        if (el.innerText !== t) el.innerText = t;
                    }} catch (e2) {{}}
                }});
                const tzNow = pDoc.getElementById('bb-tz-now-time');
                if (tzNow && tzNow.innerText !== fmt) tzNow.innerText = fmt;
                const aiClock = pDoc.getElementById('bb-ai-active-clock');
                if (aiClock && aiClock.innerText !== fmt) {{
                    aiClock.innerText = fmt;
                }}
            }} catch (e) {{}}
        }}
        if (window.parent._cryptoRiskClockInterval) {{
            clearInterval(window.parent._cryptoRiskClockInterval);
        }}
        updateLiveClock();
        window.parent._cryptoRiskClockInterval = setInterval(updateLiveClock, 1000);
    }})();
    </script>
    """,
    height=0,
    width=0
)

if st.session_state.show_tz_search:
    _, tz_mid, _ = st.columns([1.0, 2.6, 1.0])
    with tz_mid:
        st.markdown("<style>" + ".tz-head { display:flex; align-items:center; gap:10px; margin:2px 0 8px; font-family:'Space Grotesk',sans-serif; font-weight:800; font-size:.78rem; letter-spacing:.16em; color:#CBD5E1; }.tz-head b { display:inline-flex; width:26px; height:26px; align-items:center; justify-content:center; border-radius:9px; background:linear-gradient(135deg,#2563EB,#7C3AED); box-shadow:0 6px 16px rgba(79,70,229,.45); }.tz-now { display:flex; justify-content:space-between; align-items:center; gap:14px; margin-top:10px; padding:14px 18px; border-radius:16px; border:1px solid rgba(148,163,184,.26); background:linear-gradient(135deg,rgba(37,99,235,.20),rgba(124,58,237,.14) 60%,rgba(9,13,22,.9)); box-shadow:0 16px 36px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.08); }.tz-now-k { color:#93C5FD; font-size:.62rem; font-weight:800; letter-spacing:.18em; }.tz-now-name { font-family:'Space Grotesk',sans-serif; font-weight:800; font-size:1.15rem; color:#F8FAFC; margin-top:3px; }.tz-now-sub { color:#94A3B8; font-size:.8rem; margin-top:2px; }.tz-now-time { font-family:'Space Grotesk',sans-serif; font-weight:800; font-size:2rem; color:#F8FAFC; text-align:right; line-height:1.05; }.tz-now-time span { display:block; font-size:.74rem; font-weight:600; color:#94A3B8; margin-top:3px; }.tz-res { display:grid; grid-template-columns:repeat(auto-fill,minmax(210px,1fr)); gap:8px; margin:6px 0 10px; }.tz-res div { display:flex; justify-content:space-between; align-items:center; gap:8px; padding:8px 12px; border-radius:12px; border:1px solid rgba(148,163,184,.22); background:rgba(9,13,22,.72); }.tz-res i { font-style:normal; color:#E2E8F0; font-size:.8rem; font-weight:700; }.tz-res small { display:block; color:#94A3B8; font-size:.66rem; font-weight:600; }.tz-res b { font-family:'Space Grotesk',sans-serif; color:#F8FAFC; font-size:.95rem; white-space:nowrap; }" + "</style>", unsafe_allow_html=True)
        st.markdown('<div class="tz-head"><b>🌍</b>WORLD CLOCK · SEARCH ANY COUNTRY OR CITY</div>', unsafe_allow_html=True)
        q_tz = st.text_input(
            "Search Country / City Timezone",
            value=st.session_state.tz_search_query,
            placeholder="Search any country or city: Brazil, Spain, Pakistan, Nepal, Tokyo, Dubai...",
            key="tz_search_input_box",
            label_visibility="collapsed"
        )
        st.session_state.tz_search_query = q_tz
        ql = q_tz.strip().lower()
        matched_tz = [
            (i, item) for i, item in enumerate(WORLD_TIMEZONES)
            if not ql or ql in item["label"].lower() or ql in item["keywords"] or ql in str(item.get("code") or "").lower()
        ]
        if not matched_tz:
            st.warning(f"No country or city found for “{q_tz.strip()}”. Showing every location instead.")
            matched_tz = list(enumerate(WORLD_TIMEZONES))
            ql = ""
        elif ql:
            st.caption(f"{len(matched_tz)} location(s) found")
        if ql:
            _chips = "".join(
                f'<div><span><i>{html.escape(item["label"])}</i><small>{_tz_offset_str(item["tz"])}</small></span>'
                f'<b class="tz-live" data-tz="{item["tz"]}">{get_active_now(item["tz"]).strftime("%I:%M %p")}</b></div>'
                for _, item in matched_tz[:12]
            )
            st.markdown(f'<div class="tz-res">{_chips}</div>', unsafe_allow_html=True)
        tz_labels = [f"{item['label']}   ·   {_tz_offset_str(item['tz'])}" for _, item in matched_tz]
        cur_pos = next((pos for pos, (orig_i, _) in enumerate(matched_tz) if orig_i == st.session_state.active_tz_idx), 0)
        picked_tz_lbl = st.selectbox("Select Timezone", tz_labels, index=cur_pos, key="tz_match_selector", label_visibility="collapsed")
        new_orig_idx = matched_tz[tz_labels.index(picked_tz_lbl)][0]
        if new_orig_idx != st.session_state.active_tz_idx:
            st.session_state.active_tz_idx = new_orig_idx
            persist_all_state_now()
            st.rerun()
        st.markdown(
            f'<div class="tz-now"><div><div class="tz-now-k">ACTIVE ZONE</div>'
            f'<div class="tz-now-name">{html.escape(active_tz["label"])}</div>'
            f'<div class="tz-now-sub">{_tz_offset_str(tz_name)} · {html.escape(tz_code)} · exact local time</div></div>'
            f'<div class="tz-now-time"><div id="bb-tz-now-time">{clean_time_str}</div><span>{now_local.strftime("%a, %d %b %Y")}</span></div></div>',
            unsafe_allow_html=True
        )

st.markdown('</div>', unsafe_allow_html=True)

page = st.session_state.workspace_page

_close_js = r"""
<script>
(function() {
  try {
    const P = window.parent, pd = P.document;
    P.__bbClose = {tz: __TZ__, acct: __ACCT__};
    if (P.__bbCloseBound) return;
    P.__bbCloseBound = true;
    const outer = (el) => { let o = null, n = el; while (n && n.parentElement) { n = n.parentElement.closest('[data-testid="stColumn"]'); if (n) o = n; } return o; };
    const findBtn = (pred) => Array.from(pd.querySelectorAll('button')).find(pred);
    const closeOpen = (target) => {
      const s = P.__bbClose; if (!s) return;
      if (s.tz) {
        const inp = pd.querySelector('input[aria-label="Search Country / City Timezone"]');
        const panel = inp ? outer(inp) : null;
        if (panel && !(target && panel.contains(target))) {
          const b = findBtn(x => x.innerText && x.innerText.includes('\uD83D\uDD52') && x.innerText.includes('\u25BE'));
          if (b) b.click();
          return;
        }
      }
      if (s.acct) {
        const inp = pd.querySelector('input[aria-label="Account name"]');
        const panel = inp ? outer(inp) : null;
        if (panel && !(target && panel.contains(target))) {
          const b = findBtn(x => x.innerText && x.innerText.trim().endsWith('Back'));
          if (b) b.click();
        }
      }
    };
    pd.addEventListener('click', function(e) {
      const t = e.target;
      if (!t || !t.closest) return;
      if (t.closest('button, input, textarea, select, [role="listbox"], [role="option"], [data-baseweb="popover"], [data-baseweb="select"], [data-testid="stNumberInput"]')) return;
      closeOpen(t);
    }, true);
    pd.addEventListener('keydown', function(e) { if (e.key === 'Escape') closeOpen(null); }, true);
  } catch (err) {}
})();
</script>
""".replace("__TZ__", "true" if st.session_state.get("show_tz_search") else "false").replace("__ACCT__", "true" if page == "Accounts" else "false")
components.html(_close_js, height=0, width=0)

_all_accounts = load_accounts()
_active_aid = st.session_state.account_id
_active_acct_name = next((a["name"] for a in _all_accounts if a["id"] == _active_aid), "Account 1")

st.markdown(
    f'<div class="bb-hero">'
    f'<div class="bb-eyebrow">QUANTITATIVE EXECUTION &amp; GOVERNANCE SUITE · ACCOUNT: {html.escape(_active_acct_name.upper())} · ACTIVE ZONE: {html.escape(active_tz["label"].upper())} ({tz_code})</div>'
    f'<div class="bb-hero-title">Crypto AI Risk Manager<span class="bb-hero-pill">● INSTANT + 1S SQLITE AUTO-SAVE</span></div>'
    f'<div class="bb-hero-copy">Institutional position sizing, dynamic +Profit / -Loss drawdown buffer governance, manual trade journaling, AI trade coaching, and live economic calendar intelligence.</div>'
    f'</div>',
    unsafe_allow_html=True
)

# ---------- My Accounts: switch between accounts or add more ----------
# Small account icon (right corner, just under the hero): opens the Accounts panel
_ic_sp, _ic_btn = st.columns([8.4, 1.6])
with _ic_btn:
    _ic_name = _active_acct_name if len(_active_acct_name) <= 13 else _active_acct_name[:12] + "…"
    if st.button(f"👤 {_ic_name}", key="acct_icon_btn", use_container_width=True, help="Accounts: balance, currency & risk rules"):
        if st.session_state.workspace_page != "Accounts":
            st.session_state.acct_back_page = st.session_state.workspace_page
        _gr_reset()
        st.session_state.workspace_page = "Accounts"
        persist_all_state_now()
        st.rerun()

# Balance, currency, risk rules and account management now live on the "Accounts" page.
capital = float(st.session_state.account_capital)
risk_percent = float(st.session_state.account_risk_percent)
global_daily_dd_limit = float(st.session_state.global_daily_dd_limit)
global_max_dd_limit = float(st.session_state.global_max_dd_limit)

persist_all_state_now()

positions = load_positions(tz_name, tz_code)
journal = load_journal()
metrics = compute_connected_metrics(journal, positions, capital, tz_name)
dd_buffers = compute_dynamic_drawdown_buffers(capital, global_daily_dd_limit, global_max_dd_limit, metrics)


def render_drawdown_alert_popup(dd, threshold, sound_on, force_test=False):
    """Shows a pop-up (and alarm sound) on screen. Each alert level shows only once per day until you recover."""
    level, title, body = "", "", ""
    if force_test:
        level, title, body = "test", "🔔 TEST ALERT", "This is how your drawdown alert will look and sound."
    elif dd["effective_daily_buf"] <= 0 or dd["remaining_daily_buf"] <= 0:
        level, title = "breach", "🚨 DAILY DRAWDOWN HIT"
        body = "Your daily drawdown limit is used up. Close open trades and stop trading for today."
    elif dd["effective_max_buf"] <= 0 or dd["remaining_max_buf"] <= 0:
        level, title = "breach", "🚨 MAX DRAWDOWN HIT"
        body = "Your maximum drawdown limit is used up. Stop trading and review your account."
    elif dd["daily_util_pct"] >= threshold:
        level, title = "warn", "⚠️ DAILY DRAWDOWN ALMOST HIT"
        body = f"You have used {dd['daily_util_pct']:.0f}% of today's drawdown. Only {dd['remaining_daily_buf']:,.2f} {_cc()} is left. Be careful with your next trade."
    elif dd["max_util_pct"] >= threshold:
        level, title = "warn", "⚠️ MAX DRAWDOWN ALMOST HIT"
        body = f"You have used {dd['max_util_pct']:.0f}% of your maximum drawdown. Only {dd['remaining_max_buf']:,.2f} {_cc()} is left."
    components.html(
        f"""
        <script>
        (function() {{
            try {{
                const P = window.parent, D = P.document;
                const level = {json.dumps(level)};
                const title = {json.dumps(title)};
                const body = {json.dumps(body)};
                const soundOn = {json.dumps(bool(sound_on))};
                const dayKey = {json.dumps(get_active_now(tz_name).date().isoformat())};
                const store = P.sessionStorage;
                const old = D.getElementById('bb-dd-alert-overlay');
                if (!level) {{
                    // everything is safe again: re-arm the alerts and remove any old pop-up
                    Object.keys(store).filter(k => k.indexOf('bb_dd_alert_') === 0).forEach(k => store.removeItem(k));
                    if (old) old.remove();
                    if (P._bbDdTimer) {{ clearInterval(P._bbDdTimer); P._bbDdTimer = null; }}
                    return;
                }}
                const key = 'bb_dd_alert_' + level + '_' + dayKey;
                if (level !== 'test' && store.getItem(key)) return;   // already shown
                if (level !== 'test') store.setItem(key, '1');
                if (old) old.remove();
                if (P._bbDdTimer) {{ clearInterval(P._bbDdTimer); P._bbDdTimer = null; }}

                const color = level === 'breach' ? '#FB7185' : (level === 'warn' ? '#FBBF24' : '#60A5FA');
                const ov = D.createElement('div');
                ov.id = 'bb-dd-alert-overlay';
                ov.style.cssText = 'position:fixed;inset:0;z-index:2147483000;background:rgba(2,4,10,0.78);display:flex;align-items:center;justify-content:center;padding:18px;backdrop-filter:blur(4px);';
                const card = D.createElement('div');
                card.style.cssText = 'max-width:460px;width:100%;background:#0B1020;border:2px solid ' + color + ';border-radius:18px;padding:26px 24px;text-align:center;box-shadow:0 0 60px ' + color + '55;font-family:Inter,sans-serif;';
                const h = D.createElement('div'); h.textContent = title; h.style.cssText = 'font-size:1.35rem;font-weight:800;color:' + color + ';margin-bottom:10px;';
                const p = D.createElement('div'); p.textContent = body; p.style.cssText = 'font-size:1rem;line-height:1.5;color:#E2E8F0;margin-bottom:20px;';
                const btn = D.createElement('button'); btn.textContent = 'OK, I understand'; btn.style.cssText = 'width:100%;padding:13px;border:0;border-radius:11px;background:' + color + ';color:#05070D;font-weight:800;font-size:1rem;cursor:pointer;';
                card.appendChild(h); card.appendChild(p); card.appendChild(btn); ov.appendChild(card); D.body.appendChild(ov);

                let ctx = null;
                function tone(freq, start, dur, vol) {{
                    const o = ctx.createOscillator(), g = ctx.createGain();
                    o.type = 'square'; o.frequency.value = freq;
                    g.gain.setValueAtTime(vol, ctx.currentTime + start);
                    g.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + start + dur);
                    o.connect(g); g.connect(ctx.destination);
                    o.start(ctx.currentTime + start); o.stop(ctx.currentTime + start + dur + 0.02);
                }}
                function alarm() {{
                    try {{
                        if (!ctx) ctx = new (P.AudioContext || P.webkitAudioContext)();
                        if (ctx.state === 'suspended') ctx.resume();
                        if (level === 'breach') {{ tone(988, 0, 0.22, 0.25); tone(740, 0.26, 0.22, 0.25); tone(988, 0.52, 0.22, 0.25); tone(740, 0.78, 0.22, 0.25); }}
                        else {{ tone(880, 0, 0.18, 0.22); tone(880, 0.28, 0.18, 0.22); }}
                    }} catch (e) {{}}
                }}
                function stop() {{
                    if (P._bbDdTimer) {{ clearInterval(P._bbDdTimer); P._bbDdTimer = null; }}
                    ov.remove();
                }}
                btn.onclick = stop;
                if (soundOn) {{
                    alarm();
                    let n = 0;
                    P._bbDdTimer = setInterval(function() {{ n++; if (n > 25) {{ clearInterval(P._bbDdTimer); P._bbDdTimer = null; return; }} alarm(); }}, 1600);
                    ov.addEventListener('click', function() {{ if (ctx && ctx.state === 'suspended') ctx.resume(); }});
                }}
            }} catch (e) {{}}
        }})();
        </script>
        """,
        height=0,
        width=0
    )


_force_dd_test = bool(st.session_state.pop("dd_alert_force_test", False))
if st.session_state.dd_alert_enabled or _force_dd_test:
    render_drawdown_alert_popup(dd_buffers, float(st.session_state.dd_alert_threshold), st.session_state.dd_alert_sound, _force_dd_test)


# =========================================================
# 1. DASHBOARD
# =========================================================
if page == "Dashboard":
    st.markdown('<div class="bb-kicker">CRYPTO RISK AI · DASHBOARD &amp; PERFORMANCE ANALYTICS</div>', unsafe_allow_html=True)
    st.title("Dashboard")
    st.caption(f"{now_local.strftime('%a, %b %d, %Y')} · {clean_time_str} {tz_code} ({active_tz['label']}) · DB Persisted")
    rpnl, tpr, tct, wt, wr = metrics["realized_pnl"], metrics["total_planned_risk"], metrics["total_trades"], metrics["wins_count"], metrics["win_rate"]
    rc = "#34D399" if rpnl >= 0 else "#FB7185"

    k1, k2, k3, k4 = st.columns(4)
    with k1: st.markdown(f'<div class="bb-kpi-card"><div class="bb-kpi-icon">▣</div><div><div class="bb-kpi-title">TOTAL P&amp;L</div><div class="bb-kpi-val" style="color:{rc};">{rpnl:+,.2f}</div><div class="bb-kpi-sub" style="color:#93C5FD;">→ {tct} trades</div></div></div>', unsafe_allow_html=True)
    with k2: st.markdown(f'<div class="bb-kpi-card"><div class="bb-kpi-icon">〰</div><div><div class="bb-kpi-title">PLANNED RISK</div><div class="bb-kpi-val" style="color:#C4B5FD;">-{tpr:,.2f}</div><div class="bb-kpi-sub">{metrics["open_count"]} open positions</div></div></div>', unsafe_allow_html=True)
    with k3: st.markdown(f'<div class="bb-kpi-card"><div class="bb-kpi-icon">▤</div><div><div class="bb-kpi-title">REALIZED</div><div class="bb-kpi-val" style="color:{rc};">{rpnl:+,.2f}</div><div class="bb-kpi-sub">{tct} closed trades</div></div></div>', unsafe_allow_html=True)
    with k4: st.markdown(f'<div class="bb-kpi-card"><div class="bb-kpi-icon">🏆</div><div style="flex:1;"><div class="bb-kpi-title">WIN RATE</div><div class="bb-kpi-val" style="color:#F8FAFC;">{wr:.0f}%</div><div class="bb-kpi-sub">{wt} wins / {tct} trades</div><div class="bb-win-bar"><div class="bb-win-fill" style="width:{min(max(wr,0),100):.1f}%;"></div></div></div></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        pl, pr = st.columns([4.2, 1.8], vertical_alignment="center")
        with pr:
            curve_mode = st.radio("Curve Mode", ["Equity", "Drawdown"], index=0, horizontal=True, label_visibility="collapsed", key="dash_curve_mode")
        with pl:
            if curve_mode == "Drawdown":
                st.markdown('<div class="bb-panel-label"><span style="color:#2563EB;">〰</span> Drawdown</div><div style="color:#94A3B8;font-size:.82rem;">Decline from peak equity</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="bb-panel-label"><span style="color:#2563EB;">〰</span> Equity Curve</div><div style="color:#94A3B8;font-size:.82rem;">Cumulative P&amp;L progression</div>', unsafe_allow_html=True)

        tf_col1, tf_col2 = st.columns([3.5, 2.5], vertical_alignment="center")
        with tf_col2:
            tf_choice = st.radio("Timeframe", ["1D", "1W", "1M", "3M", "ALL"], index=4, horizontal=True, label_visibility="collapsed", key="dash_perf_tf")

        td = now_local.date()
        cut = {"1D": td - timedelta(days=1), "1W": td - timedelta(days=7), "1M": td - timedelta(days=30), "3M": td - timedelta(days=90), "ALL": None}[tf_choice]
        ft = [r for r in metrics["trades"] if cut is None or date.fromisoformat(r["trade_date"][:10]) >= cut]
        pp = sum(r["net_pnl"] for r in ft)

        pts, rs, peak_rs = [], 0.0, 0.0
        for idx, r in enumerate(ft, start=1):
            rs += r["net_pnl"]
            peak_rs = max(peak_rs, rs)
            dd_val = rs - peak_rs
            try:
                short_dt = date.fromisoformat(r["trade_date"][:10]).strftime("%b %d")
            except Exception:
                short_dt = r["trade_date"][5:10]
            pts.append((f"#{idx} {r['asset']} ({r['trade_date']})", dd_val if curve_mode == "Drawdown" else rs, short_dt))

        with tf_col1:
            if curve_mode == "Drawdown":
                max_tf_dd = min([p[1] for p in pts], default=0.0)
                st.markdown(f'<div class="bb-perf-big" style="color:#EF4444;">{max_tf_dd:,.2f} {_cc()}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="bb-perf-big" style="color:{"#34D399" if pp>=0 else "#FB7185"};">{pp:+,.2f} {_cc()}</div>', unsafe_allow_html=True)

        st.markdown(render_performance_svg(pts, mode=curve_mode), unsafe_allow_html=True)
        st.markdown(f'<div class="bb-mini-strip"><div class="bb-mini-box"><div class="bb-mini-lbl">AVG WINNER</div><div class="bb-mini-val" style="color:#2563EB;">{metrics["avg_winner"]:,.2f}</div></div><div class="bb-mini-box"><div class="bb-mini-lbl">AVG LOSER</div><div class="bb-mini-val" style="color:#EF4444;">{metrics["avg_loser"]:,.2f}</div></div><div class="bb-mini-box"><div class="bb-mini-lbl">BEST TRADE</div><div class="bb-mini-val" style="color:#2563EB;">{metrics["best_trade"]:,.2f}</div></div><div class="bb-mini-box"><div class="bb-mini-lbl">WORST TRADE</div><div class="bb-mini-val" style="color:#EF4444;">{metrics["worst_trade"]:,.2f}</div></div><div class="bb-mini-box"><div class="bb-mini-lbl">WIN STREAK</div><div class="bb-mini-val" style="color:#F8FAFC;">{metrics["max_win_streak"]}</div></div><div class="bb-mini-box"><div class="bb-mini-lbl">LOSS STREAK</div><div class="bb-mini-val" style="color:#F8FAFC;">{metrics["max_loss_streak"]}</div></div><div class="bb-mini-box"><div class="bb-mini-lbl">RISK:REWARD</div><div class="bb-mini-val" style="color:#2563EB;">1:{metrics["avg_rr"]:.2f}</div></div><div class="bb-mini-box"><div class="bb-mini-lbl">OPEN TRADES</div><div class="bb-mini-val" style="color:#F8FAFC;">{metrics["open_count"]}</div></div></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(
            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">'
            f'<span style="font-family:Space Grotesk,sans-serif;font-size:1.18rem;font-weight:800;color:#F8FAFC;">📋 Your Stats &amp; Execution Telemetry</span>'
            f'<span class="bb-live-pill">{tf_choice} WINDOW</span></div>',
            unsafe_allow_html=True
        )
        bm_c = "#60A5FA" if metrics["best_m_val"] >= 0 else "#FB7185"
        wm_c = "#60A5FA" if metrics["worst_m_val"] >= 0 else "#FB7185"
        am_c = "#60A5FA" if metrics["avg_monthly_pnl"] >= 0 else "#FB7185"

        left_rows = [
            ("Total P&L", f"{metrics['realized_pnl']:+,.2f} {_cc()}", "#34D399" if metrics["realized_pnl"] >= 0 else "#FB7185"),
            ("Average daily volume", f"{metrics['avg_daily_vol']:,.4f}", "#F8FAFC"),
            ("Average winning trade", f"{metrics['avg_winner']:,.2f}", "#60A5FA"),
            ("Average losing trade", f"{metrics['avg_loser']:,.2f}", "#FB7185"),
            ("Total number of trades", f"{metrics['total_trades']}", "#F8FAFC"),
            ("Number of winning trades", f"{metrics['wins_count']}", "#60A5FA"),
            ("Number of losing trades", f"{metrics['losses_count']}", "#FB7185"),
            ("Number of break even trades", f"{metrics['be_count']}", "#CBD5E1"),
            ("Max consecutive wins", f"{metrics['max_win_streak']}", "#60A5FA"),
            ("Max consecutive losses", f"{metrics['max_loss_streak']}", "#FB7185"),
            ("Total commissions & fees", f"-{metrics['total_fees']:,.2f}", "#F8FAFC"),
            ("Largest profit", f"{metrics['best_trade']:+,.2f}", "#60A5FA"),
            ("Largest loss", f"{metrics['worst_trade']:,.2f}", "#FB7185"),
        ]

        right_rows = [
            ("Open trades", f"{metrics['open_count']}", "#F8FAFC"),
            ("Total trading days", f"{metrics['trading_days']}", "#F8FAFC"),
            ("Winning days", f"{metrics['win_days']}", "#60A5FA"),
            ("Losing days", f"{metrics['loss_days']}", "#FB7185"),
            ("Breakeven days", f"{metrics['be_days']}", "#CBD5E1"),
            ("Max consecutive winning days", f"{metrics['max_win_days']}", "#60A5FA"),
            ("Max consecutive losing days", f"{metrics['max_loss_days']}", "#FB7185"),
            ("Average daily P&L", f"{metrics['avg_daily_pnl']:+,.2f}", "#60A5FA" if metrics["avg_daily_pnl"] >= 0 else "#FB7185"),
            ("Average winning day P&L", f"{metrics['avg_win_day_pnl']:+,.2f}", "#60A5FA"),
            ("Average losing day P&L", f"{metrics['avg_loss_day_pnl']:+,.2f}", "#FB7185"),
            ("Largest profitable day", f"{metrics['largest_win_day']:+,.2f}", "#60A5FA"),
            ("Largest losing day", f"{metrics['largest_loss_day']:,.2f}", "#FB7185"),
            ("Trade expectancy", f"{metrics['expectancy']:+,.2f}", "#60A5FA" if metrics["expectancy"] >= 0 else "#FB7185"),
            ("Max drawdown", f"-{metrics['max_dd_usd']:,.2f} ({metrics['max_dd_pct']:.2f}%)", "#FB7185"),
        ]

        l_html = "".join(f'<div class="bb-stat-row"><span class="bb-stat-k">{k}</span><span class="bb-stat-v" style="color:{c};">{v}</span></div>' for k, v, c in left_rows)
        r_html = "".join(f'<div class="bb-stat-row"><span class="bb-stat-k">{k}</span><span class="bb-stat-v" style="color:{c};">{v}</span></div>' for k, v, c in right_rows)

        st.markdown(
            f'<div class="bb-stats-top3">'
            f'<div class="bb-sub-box"><div class="bb-mini-lbl">BEST MONTH</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.55rem;font-weight:800;color:{bm_c};">{metrics["best_m_val"]:+,.2f}</div><div style="color:#94A3B8;font-size:.75rem;">{metrics["best_m_lbl"]}</div></div>'
            f'<div class="bb-sub-box"><div class="bb-mini-lbl">WORST MONTH</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.55rem;font-weight:800;color:{wm_c};">{metrics["worst_m_val"]:+,.2f}</div><div style="color:#94A3B8;font-size:.75rem;">{metrics["worst_m_lbl"]}</div></div>'
            f'<div class="bb-sub-box"><div class="bb-mini-lbl">MONTHLY AVERAGE</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.55rem;font-weight:800;color:{am_c};">{metrics["avg_monthly_pnl"]:+,.2f}</div><div style="color:#94A3B8;font-size:.75rem;">per Month</div></div>'
            f'</div>'
            f'<div class="bb-stats-matrix"><div>{l_html}</div><div>{r_html}</div></div>',
            unsafe_allow_html=True
        )

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        wc, lc = metrics["wins_count"], metrics["losses_count"]
        wpb = (wc / max(wc + lc, 1) * 100) if (wc + lc) > 0 else 50.0
        st.markdown(f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;"><span style="font-family:Space Grotesk,sans-serif;font-size:1.15rem;font-weight:800;color:#F8FAFC;">◈ Win / Loss Distribution</span><span style="color:#94A3B8;font-size:.82rem;font-weight:600;">{wc} winners · {lc} losers</span></div><div style="display:flex;width:100%;height:30px;border-radius:9px;overflow:hidden;font-size:.82rem;font-weight:800;margin-bottom:12px;"><div style="width:{wpb:.1f}%;background:linear-gradient(90deg,#059669,#34D399);color:#06120E;display:flex;align-items:center;justify-content:center;">{wc}W</div><div style="width:{100-wpb:.1f}%;background:linear-gradient(90deg,#4F46E5,#8B5CF6);color:#FFFFFF;display:flex;align-items:center;justify-content:center;">{lc}L</div></div><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;"><div class="bb-sub-box"><div class="bb-mini-lbl">GROSS PROFIT</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.45rem;font-weight:800;color:#34D399;">+{metrics["gross_profit"]:,.2f}</div></div><div class="bb-sub-box"><div class="bb-mini-lbl">GROSS LOSS</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.45rem;font-weight:800;color:#FB7185;">{metrics["gross_loss"]:,.2f}</div></div><div class="bb-sub-box"><div class="bb-mini-lbl">NET RESULT</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.45rem;font-weight:800;color:{rc};">{metrics["realized_pnl"]:+,.2f}</div></div></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    b1, b2, b3 = st.columns(3)
    with b1:
        with st.container(border=True):
            ls = (metrics["long_trades_cnt"] / max(metrics["long_trades_cnt"] + metrics["short_trades_cnt"], 1) * 100) if (metrics["long_trades_cnt"] + metrics["short_trades_cnt"]) else 50.0
            st.markdown(f'<div style="font-family:Space Grotesk,sans-serif;font-size:1.1rem;font-weight:800;color:#F8FAFC;">⇄ Long vs Short</div><div style="color:#94A3B8;font-size:.78rem;margin-bottom:10px;">Performance by trade direction</div><div style="display:flex;height:8px;border-radius:99px;overflow:hidden;margin-bottom:12px;"><div style="width:{ls:.1f}%;background:#3B82F6;"></div><div style="width:{100-ls:.1f}%;background:#8B5CF6;"></div></div><div class="bb-sub-box" style="margin-bottom:8px;display:flex;justify-content:space-between;align-items:center;"><div><strong style="color:#60A5FA;">↗ Long</strong><br><span style="color:#94A3B8;font-size:.76rem;">{metrics["long_trades_cnt"]} trades · {metrics["long_wr"]:.1f}% win</span></div><div style="font-family:Space Grotesk,sans-serif;font-size:1.15rem;font-weight:800;color:{"#34D399" if metrics["long_pnl"]>=0 else "#FB7185"};">{metrics["long_pnl"]:+,.2f}</div></div><div class="bb-sub-box" style="display:flex;justify-content:space-between;align-items:center;"><div><strong style="color:#C4B5FD;">↘ Short</strong><br><span style="color:#94A3B8;font-size:.76rem;">{metrics["short_trades_cnt"]} trades · {metrics["short_wr"]:.1f}% win</span></div><div style="font-family:Space Grotesk,sans-serif;font-size:1.15rem;font-weight:800;color:{"#34D399" if metrics["short_pnl"]>=0 else "#FB7185"};">{metrics["short_pnl"]:+,.2f}</div></div>', unsafe_allow_html=True)
    with b2:
        with st.container(border=True):
            wdm = metrics["weekday_pnl"]
            maw = max([abs(v) for v in wdm.values()] + [1.0])
            wdr = "".join(f'<div style="display:grid;grid-template-columns:42px 1fr 78px;align-items:center;gap:8px;margin-bottom:7px;font-size:.82rem;"><span style="color:#CBD5E1;font-weight:700;">{dl}</span><div style="height:6px;background:#06080E;border-radius:99px;overflow:hidden;"><div style="width:{min(abs(wdm[dl])/maw*100,100):.1f}%;height:100%;background:{"#3B82F6" if wdm[dl]>=0 else "#8B5CF6"};"></div></div><span style="text-align:right;font-weight:800;color:{"#34D399" if wdm[dl]>0 else ("#FB7185" if wdm[dl]<0 else "#64748B")};">{f"{wdm[dl]:+,.2f}" if wdm[dl]!=0 else "—"}</span></div>' for dl in ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"])
            st.markdown('<div style="font-family:Space Grotesk,sans-serif;font-size:1.1rem;font-weight:800;color:#F8FAFC;">📅 Day Performance</div><div style="color:#94A3B8;font-size:.78rem;margin-bottom:10px;">Best performing weekdays</div>' + wdr, unsafe_allow_html=True)
    with b3:
        with st.container(border=True):
            tsy = metrics["top_symbols"][:4]
            sbody = "".join(f'<div class="bb-sub-box" style="margin-bottom:8px;padding:10px 12px;"><div style="display:flex;justify-content:space-between;align-items:center;"><div><span style="color:#60A5FA;font-weight:800;margin-right:8px;">#{rk}</span><strong style="color:#F8FAFC;">{html.escape(it["symbol"])}</strong><br><span style="color:#94A3B8;font-size:.74rem;margin-left:22px;">{it["trades"]} trades · {it["win_rate"]:.0f}% win</span></div><div style="font-family:Space Grotesk,sans-serif;font-weight:800;font-size:1.05rem;color:{"#34D399" if it["pnl"]>=0 else "#FB7185"};">{it["pnl"]:+,.2f}</div></div></div>' for rk, it in enumerate(tsy, 1)) if tsy else '<div style="color:#94A3B8;font-size:.82rem;padding:24px 0;">Log trades in Trade to rank top symbols.</div>'
            st.markdown('<div style="font-family:Space Grotesk,sans-serif;font-size:1.1rem;font-weight:800;color:#F8FAFC;">🏆 Top Symbols</div><div style="color:#94A3B8;font-size:.78rem;margin-bottom:10px;">Highest impact pairs</div>' + sbody, unsafe_allow_html=True)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(f'<div style="font-family:Space Grotesk,sans-serif;font-size:1.18rem;font-weight:800;color:#F8FAFC;">🌐 Session Performance (Synced to {tz_code})</div><div style="color:#94A3B8;font-size:.80rem;margin-bottom:12px;">Global liquidity session breakdown — Asian, London &amp; New York</div>', unsafe_allow_html=True)
        sc1, sc2, sc3 = st.columns(3)
        d_ref = now_utc.strftime("%Y-%m-%d")
        s_asian_start = convert_utc_str_to_tz(f"{d_ref} 22:00", tz_name).strftime("%I:%M %p")
        s_asian_end = convert_utc_str_to_tz(f"{d_ref} 08:00", tz_name).strftime("%I:%M %p")
        s_lon_start = convert_utc_str_to_tz(f"{d_ref} 08:00", tz_name).strftime("%I:%M %p")
        s_lon_end = convert_utc_str_to_tz(f"{d_ref} 13:00", tz_name).strftime("%I:%M %p")
        s_ny_start = convert_utc_str_to_tz(f"{d_ref} 13:00", tz_name).strftime("%I:%M %p")
        s_ny_end = convert_utc_str_to_tz(f"{d_ref} 22:00", tz_name).strftime("%I:%M %p")

        for sn, sh, sa, scol in [
            ("Asian", f"{s_asian_start} – {s_asian_end} {tz_code}", "#60A5FA", sc1),
            ("London", f"{s_lon_start} – {s_lon_end} {tz_code}", "#818CF8", sc2),
            ("New York", f"{s_ny_start} – {s_ny_end} {tz_code}", "#C084FC", sc3)
        ]:
            d = metrics["session_stats"][sn]
            pc = "#34D399" if d["pnl"] >= 0 else "#FB7185"
            with scol:
                st.markdown(f'<div class="bb-sub-box"><div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;"><span style="color:{sa};font-size:1.1rem;font-weight:800;">◆</span><div><strong style="color:#F8FAFC;">{sn}</strong><br><span style="color:#94A3B8;font-size:.72rem;">{sh}</span></div></div><div style="font-family:Space Grotesk,sans-serif;font-size:1.55rem;font-weight:800;color:{pc};">{d["pnl"]:+,.2f}</div><div class="bb-prog-track"><div class="{"bb-prog-fill-green" if d["pnl"]>=0 else "bb-prog-fill-blue"}" style="width:{min(max(d["win_rate"],4),100):.1f}%;"></div></div><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:.82rem;"><div><span style="color:#94A3B8;font-size:.68rem;font-weight:800;">TRADES</span><br><strong style="color:#F8FAFC;">{d["trades"]}</strong></div><div><span style="color:#94A3B8;font-size:.68rem;font-weight:800;">WIN RATE</span><br><strong style="color:{sa};">{d["win_rate"]:.1f}%</strong></div><div><span style="color:#94A3B8;font-size:.68rem;font-weight:800;">AVG TRADE</span><br><strong style="color:{pc};">{d["avg_trade"]:+,.2f}</strong></div><div><span style="color:#94A3B8;font-size:.68rem;font-weight:800;">VOLUME</span><br><strong style="color:#E2E8F0;">{d["volume_share"]:.0f}%</strong></div></div></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        mhl, mnp, mnl, mnn = st.columns([4.4, 1.0, 2.0, 1.0])
        with mnp:
            if st.button("❮ Prev", key="cal_prev_month", use_container_width=True):
                st.session_state.cal_month = 12 if st.session_state.cal_month == 1 else st.session_state.cal_month - 1
                if st.session_state.cal_month == 12: st.session_state.cal_year -= 1
                st.rerun()
        with mnn:
            if st.button("Next ❯", key="cal_next_month", use_container_width=True):
                st.session_state.cal_month = 1 if st.session_state.cal_month == 12 else st.session_state.cal_month + 1
                if st.session_state.cal_month == 1: st.session_state.cal_year += 1
                st.rerun()
        sy, sm = st.session_state.cal_year, st.session_state.cal_month
        dstats, mtot = {}, 0.0
        for r in metrics["trades"]:
            try:
                do = date.fromisoformat(r["trade_date"][:10])
                if do.year == sy and do.month == sm:
                    dstats.setdefault(do.day, {"pnl": 0.0, "count": 0})
                    dstats[do.day]["pnl"] += r["net_pnl"]; dstats[do.day]["count"] += 1; mtot += r["net_pnl"]
            except ValueError: pass
        with mhl: st.markdown(f'<div style="display:flex;align-items:baseline;gap:14px;flex-wrap:wrap;padding-top:4px;"><span style="font-family:Space Grotesk,sans-serif;font-size:1.35rem;font-weight:800;color:#F8FAFC;">📅 Trading Calendar</span><span style="font-size:.84rem;color:#94A3B8;font-weight:600;">Monthly: <strong style="color:{"#34D399" if mtot>=0 else "#FB7185"};">{mtot:+,.2f} {_cc()}</strong></span></div>', unsafe_allow_html=True)
        with mnl: st.markdown(f'<div style="text-align:center;padding-top:9px;font-weight:800;color:#E2E8F0;font-size:.95rem;">{date(sy, sm, 1).strftime("%B %Y")}</div>', unsafe_allow_html=True)

        gcells = [f'<div class="bb-cal-head">{h}</div>' for h in ["M","T","W","T","F","S","S","Weekly"]]
        for wk in calendar.monthcalendar(sy, sm):
            wp, wtd = 0.0, 0
            for dn in wk:
                if dn == 0: gcells.append('<div class="bb-cal-cell empty"></div>')
                elif dn in dstats:
                    di, dp, dc = date(sy, sm, dn).isoformat(), dstats[dn]["pnl"], dstats[dn]["count"]
                    wp += dp; wtd += 1
                    ccls = ("win" if dp >= 0 else "loss") + (" selected" if st.session_state.selected_cal_date == di else "")
                    gcells.append(f'<div class="bb-cal-cell {ccls}"><div class="bb-cal-day">{dn}</div><div class="bb-cal-pnl" style="color:{"#34D399" if dp>=0 else "#FB7185"};">{dp:+,.2f}</div><div class="bb-cal-sub">{dc} trade{"s" if dc>1 else ""}</div></div>')
                else: gcells.append(f'<div class="bb-cal-cell"><div class="bb-cal-day">{dn}</div><div class="bb-cal-pnl" style="color:#334155;">—</div><div class="bb-cal-sub">&nbsp;</div></div>')
            gcells.append(f'<div class="bb-cal-cell weekly"><div class="bb-cal-day" style="color:#93C5FD;">WEEKLY</div><div class="bb-cal-pnl" style="color:{"#34D399" if wp>0 else ("#FB7185" if wp<0 else "#94A3B8")};">{wp:+,.2f}</div><div class="bb-cal-sub">Traded Days {wtd}</div></div>')
        st.markdown(f'<div class="bb-cal-grid">{"".join(gcells)}</div>', unsafe_allow_html=True)

        if dstats:
            st.caption("Select a traded date below to inspect its trades:")
            sdays = sorted(dstats.keys())
            bcols = st.columns(min(len(sdays), 7))
            for idx, dn in enumerate(sdays):
                di = date(sy, sm, dn).isoformat()
                with bcols[idx % len(bcols)]:
                    if st.button(f"{date(sy, sm, dn).strftime('%b %d')} ({dstats[dn]['count']}t · {dstats[dn]['pnl']:+,.0f})", key=f"cal_pick_{di}", use_container_width=True):
                        st.session_state.selected_cal_date = None if st.session_state.selected_cal_date == di else di
                        st.rerun()

    pdate = st.session_state.selected_cal_date
    if pdate and pdate in metrics["by_day"]:
        dtrades = metrics["by_day"][pdate]
        with st.container(border=True):
            dhl, dhr = st.columns([6, 1])
            with dhl: st.markdown(f'<div style="font-family:Space Grotesk,sans-serif;font-size:1.22rem;font-weight:800;color:#F8FAFC;">📋 Trades on {date.fromisoformat(pdate).strftime("%b %d, %Y")}</div>', unsafe_allow_html=True)
            with dhr:
                if st.button("✕", key="close_day_panel", use_container_width=True): st.session_state.selected_cal_date = None; st.rerun()
            for dti in dtrades:
                ic = "#34D399" if dti["net_pnl"] >= 0 else "#FB7185"
                rl, rr = st.columns([8.2, 1.8])
                with rl: st.markdown(f'<div class="bb-sub-box" style="display:flex;justify-content:space-between;align-items:center;padding:12px 16px;"><div><strong style="color:#F8FAFC;">{html.escape(dti["asset"])}</strong> <span style="color:#94A3B8;font-size:.76rem;">({dti["session"]})</span><br><span style="color:#CBD5E1;font-size:.78rem;">{dti["quantity"]:.4f} @ {dti["entry_price"]:,.5f} → {dti["exit_price"]:,.5f}</span></div><div style="font-family:Space Grotesk,sans-serif;font-size:1.12rem;font-weight:800;color:{ic};">{dti["net_pnl"]:+,.2f}</div></div>', unsafe_allow_html=True)
                with rr:
                    if st.button("Open History", key=f"cal_j_{dti['id']}", use_container_width=True):
                        st.session_state.selected_journal_trade_id = dti["id"]; st.session_state["nav_target"] = "Trade"; st.rerun()


# =========================================================
# 2. RISK CALCULATOR (INSTANT + 1S PERSISTENT STATE)
# =========================================================
elif page == "Risk Calculator":
    st.markdown('<div class="bb-kicker">CRYPTO RISK AI · POSITION SIZING, MARGIN &amp; RISK-OF-RUIN TELEMETRY</div>', unsafe_allow_html=True)
    st.title("Risk Calculator")
    t1, t2, t3, t4 = st.columns(4)
    with t1: hud_card("LIVE ACCOUNT EQUITY", f"{metrics['live_equity']:,.2f} {_cc()}", f"Base: {capital:,.2f} {_cc()}", "#F8FAFC", "EQUITY")
    with t2: hud_card("RISK BUDGET / TRADE", f"{max(metrics['live_equity'],1.0)*risk_percent/100:,.2f} {_cc()}", f"{risk_percent:.2f}% of Live Equity", "#93C5FD", "LOCKED")
    with t3: hud_card("EFFECTIVE DAILY BUFFER", f"{dd_buffers['remaining_daily_buf']:,.2f} {_cc()}", f"Base {dd_buffers['base_daily_buf']:,.0f} {dd_buffers['today_pnl']:+,.0f} Today P&L", "#34D399" if dd_buffers["today_pnl"] >= 0 else "#C4B5FD", "DYNAMIC")
    with t4: hud_card("ACTIVE OPEN EXPOSURE", f"{metrics['total_exposure']:,.2f} {_cc()}", f"{metrics['open_count']} open positions", "#34D399", "OPEN")

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        c1, c2 = st.columns(2)
        with c1:
            asset = crypto_asset_selector("Crypto / Trading Pair", key_prefix="rc_calc", default="BTCUSDT", on_change_cb=persist_all_state_now)
            direction = st.selectbox("Trade Direction", ["Long", "Short"], key="rc_dir", on_change=persist_all_state_now)
            entry = st.number_input("Entry Price (USD)", min_value=0.0001, step=10.0, format="%.5f", key="rc_entry", on_change=persist_all_state_now)
            stop = st.number_input("Stop Loss Price (USD)", min_value=0.0001, step=10.0, format="%.5f", key="rc_stop", on_change=persist_all_state_now)
        with c2:
            tp = st.number_input("Take Profit Target (USD)", min_value=0.0001, step=10.0, format="%.5f", key="rc_tp", on_change=persist_all_state_now)
            leverage = st.slider("Leverage (x)", min_value=1, max_value=125, key="rc_leverage", on_change=persist_all_state_now)
            commission_usd = st.number_input(f"Commission / Fees ({_cc()})", min_value=0.0, step=0.5, format="%.2f", key="rc_commission", on_change=persist_all_state_now)
            use_live_eq = st.checkbox("Size using Live Equity (Base + Realized P&L)", key="rc_use_live_eq", on_change=persist_all_state_now)

    # Guarantee immediate save on every render pass of Risk Calculator as well
    persist_all_state_now()

    sizing_cap = max(metrics["live_equity"], 1.0) if use_live_eq else float(capital)
    sl_dist, tp_dist = abs(entry - stop), abs(tp - entry)
    valid_dir = (direction == "Long" and stop < entry and tp > entry) or (direction == "Short" and stop > entry and tp < entry)

    if not asset:
        alert("warning", "Please enter a valid trading pair symbol.")
    elif sl_dist <= 0:
        alert("danger", "Stop Loss cannot equal Entry Price.")
    else:
        if not valid_dir:
            alert("warning", f"Check SL/TP alignment for a {direction} trade: Long requires SL < Entry < TP; Short requires TP < Entry < SL.")
        risk_amt = sizing_cap * (risk_percent / 100.0)
        qty = risk_amt / sl_dist
        pos_val = qty * entry
        margin_req = pos_val / leverage
        est_fees = float(commission_usd)
        pot_profit = (qty * tp_dist) - est_fees
        rr_ratio = (tp_dist / sl_dist) if sl_dist else 0.0
        liq_price = entry * (1 - (1 / leverage) + 0.005) if direction == "Long" else entry * (1 + (1 / leverage) - 0.005)

        r1, r2, r3, r4 = st.columns(4)
        with r1: hud_card("OPTIMAL POSITION SIZE", f"{qty:,.4f} {asset.replace('USDT','')}", f"Notional: {pos_val:,.2f} {_cc()}", "#F8FAFC", "SIZE")
        with r2: hud_card("INITIAL MARGIN REQUIRED", f"{margin_req:,.2f} {_cc()}", f"Leverage: {leverage}x Isolated", "#93C5FD", "MARGIN")
        with r3: hud_card("NET PROFIT AT TP", f"+{pot_profit:,.2f} {_cc()}", f"R:R 1:{rr_ratio:.2f} (Commission -${est_fees:,.2f})", "#34D399", "REWARD")
        with r4: hud_card("EST. LIQUIDATION PRICE", f"{max(liq_price,0):,.2f} USD", f"SL Buffer: {abs(entry-liq_price):,.2f} USD", "#FB7185", "LIQ")

        hist_wr = (metrics["win_rate"] / 100.0) if metrics["total_trades"] >= 3 else 0.55
        kelly_full = max(0.0, hist_wr - ((1.0 - hist_wr) / max(rr_ratio, 0.1))) * 100.0
        quarter_kelly = kelly_full * 0.25
        losses_to_max_dd = int(global_max_dd_limit // max(risk_percent, 0.01))

        st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown(
                f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">'
                f'<span style="font-family:Space Grotesk,sans-serif;font-size:1.12rem;font-weight:800;color:#F8FAFC;">🧮 Institutional Quant Survival &amp; Kelly Sizing Telemetry</span>'
                f'<span class="bb-live-pill">RISK ENGINE · SAVED TO DB</span></div>'
                f'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;">'
                f'<div class="bb-sub-box"><div class="bb-mini-lbl">QUARTER-KELLY OPTIMAL RISK</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.35rem;font-weight:800;color:#93C5FD;">{quarter_kelly:.2f}% / trade</div><div style="color:#94A3B8;font-size:.75rem;">Full Kelly: {kelly_full:.1f}% (at {hist_wr*100:.0f}% Win Rate)</div></div>'
                f'<div class="bb-sub-box"><div class="bb-mini-lbl">CONSECUTIVE STOP-OUT BUFFER</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.35rem;font-weight:800;color:#34D399;">{losses_to_max_dd} Losses</div><div style="color:#94A3B8;font-size:.75rem;">Before hitting {global_max_dd_limit:.1f}% Max Drawdown</div></div>'
                f'<div class="bb-sub-box"><div class="bb-mini-lbl">SL DISTANCE &amp; BREAKEVEN WR</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.35rem;font-weight:800;color:#C4B5FD;">{(sl_dist/entry*100):.2f}% Move</div><div style="color:#94A3B8;font-size:.75rem;">Min Win Rate Needed: {(100/(1+max(rr_ratio,0.1))):.1f}%</div></div>'
                f'</div>',
                unsafe_allow_html=True
            )

        if margin_req > sizing_cap:
            alert("danger", f"Required margin ({margin_req:,.2f} {_cc()}) exceeds available equity ({sizing_cap:,.2f} {_cc()}). Increase leverage or widen Stop Loss.")
        elif rr_ratio < 1.5:
            alert("warning", f"Risk-to-Reward is 1:{rr_ratio:.2f}. Professional setups target at least 1:2.0 R:R.")
        else:
            alert("success", f"Setup validated & persisted: Risking {risk_amt:,.2f} {_cc()} ({risk_percent:.2f}%) for +{pot_profit:,.2f} {_cc()} target (1:{rr_ratio:.2f} R:R, Commission -${est_fees:,.2f}).")

        if st.button("➕ Deploy Position to Active Open Positions", type="primary", use_container_width=True):
            save_position({"Asset": asset, "Direction": direction, "Entry Price": float(entry), "Stop Loss": float(stop), "Quantity": float(qty), "Leverage": int(leverage)}, tz_name, tz_code)
            persist_all_state_now()
            alert("success", f"{asset} ({direction}) deployed to Active Open Positions and synced with Drawdown Monitor.")
            st.rerun()


# =========================================================
# 3. TRADE & HISTORY (MANUAL TRADE MANAGER & JOURNAL)
# =========================================================
elif page == "Trade":
    st.markdown('<div class="bb-kicker">CRYPTO RISK AI · MANUAL POSITION MANAGER &amp; TRADING JOURNAL</div>', unsafe_allow_html=True)
    st.title("Trades & Trading History")

    with st.container(border=True):
        ap_l, ap_r = st.columns([6.0, 4.0], vertical_alignment="center")
        with ap_l:
            st.markdown('<div style="font-family:Space Grotesk,sans-serif;font-size:1.18rem;font-weight:800;color:#F8FAFC;">⚡ Active Open Positions (Connected to Dynamic Buffer)</div>', unsafe_allow_html=True)
        with ap_r:
            st.markdown(
                f'<div style="text-align:right;font-family:JetBrains Mono,monospace;font-size:.76rem;color:#93C5FD;">'
                f'Effective Daily Buffer: <strong style="color:#F8FAFC;">{dd_buffers["effective_daily_buf"]:,.2f}</strong> · Buffer Left: <strong style="color:#34D399;">{dd_buffers["remaining_daily_buf"]:,.2f} {_cc()}</strong>'
                f'</div>',
                unsafe_allow_html=True
            )

        if not positions:
            alert(
                "info",
                f"No active open positions right now. Base Daily Buffer: {dd_buffers['base_daily_buf']:,.2f} {_cc()} | Today's Realized P&L: {dd_buffers['today_pnl']:+,.2f} {_cc()} | Effective Daily Buffer Available: {dd_buffers['remaining_daily_buf']:,.2f} {_cc()}."
            )
        else:
            for p in positions:
                notional = p["Entry Price"] * p["Quantity"]
                planned_r = abs(p["Entry Price"] - p["Stop Loss"]) * p["Quantity"]
                margin_u = notional / p["Leverage"]
                pc1, pc2 = st.columns([6.5, 3.5], vertical_alignment="center")
                with pc1:
                    d_cls = "bb-dir-long" if p["Direction"] == "Long" else "bb-dir-short"
                    st.markdown(f'<div class="bb-sub-box"><div style="display:flex;justify-content:space-between;align-items:center;"><div><strong style="font-size:1.05rem;color:#F8FAFC;">{html.escape(p["Asset"])}</strong> <span class="{d_cls}">{p["Direction"]} {p["Leverage"]}x</span></div><span style="color:#94A3B8;font-size:.76rem;">Opened: {html.escape(p["Created At"])}</span></div><div style="margin-top:8px;color:#CBD5E1;font-size:.84rem;">Entry: <strong>{p["Entry Price"]:,.5f}</strong> · SL: <strong style="color:#FB7185;">{p["Stop Loss"]:,.5f}</strong> · Qty: <strong>{p["Quantity"]:.4f}</strong> · Margin: <strong>{margin_u:,.2f} {_cc()}</strong> · Planned Risk: <strong style="color:#C4B5FD;">-{planned_r:,.2f} {_cc()}</strong></div></div>', unsafe_allow_html=True)
                with pc2:
                    c_col1, c_col2, c_col3 = st.columns([1.4, 1.1, 0.9])
                    with c_col1:
                        exit_px = st.number_input("Exit Price", min_value=0.0001, value=float(p["Entry Price"]), format="%.5f", key=f"close_px_{p['db_id']}", label_visibility="collapsed")
                    with c_col2:
                        if st.button("Close & Log", key=f"close_btn_{p['db_id']}", type="primary", use_container_width=True):
                            save_journal_trade({
                                "trade_date": now_local.date().isoformat(),
                                "close_date": now_local.date().isoformat(),
                                "asset": p["Asset"],
                                "direction": p["Direction"],
                                "session": "New York",
                                "entry_price": p["Entry Price"],
                                "exit_price": float(exit_px),
                                "quantity": p["Quantity"],
                                "fees": round(notional * 0.0008, 2),
                                "pre_trade_analysis": "Closed from Live Open Positions",
                                "rr_target": 2.0,
                                "rating": 8.5,
                                "checklist_json": ""
                            }, tz_name)
                            delete_position(p["db_id"])
                            st.rerun()
                    with c_col3:
                        if st.button("Drop", key=f"del_pos_{p['db_id']}", type="secondary", use_container_width=True):
                            delete_position(p["db_id"])
                            st.rerun()

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    today_iso = now_local.date().isoformat()
    today_trades = [t for t in reversed(metrics["trades"]) if t["trade_date"] == today_iso]
    with st.container(border=True):
        rt_l, rt_r = st.columns([7, 3], vertical_alignment="center")
        with rt_l:
            st.markdown(f'<div style="font-family:Space Grotesk,sans-serif;font-size:1.18rem;font-weight:800;color:#F8FAFC;">🕒 Recent Trades (Today · {now_local.strftime("%d %b %Y")} {tz_code})</div>', unsafe_allow_html=True)
        with rt_r:
            tp_today = metrics["today_realized_pnl"]
            st.markdown(f'<div style="text-align:right;font-family:Space Grotesk,sans-serif;font-weight:800;font-size:.95rem;color:{"#34D399" if tp_today>=0 else "#FB7185"};">{len(today_trades)} Trade{"s" if len(today_trades)!=1 else ""} Today · {tp_today:+,.2f} {_cc()}</div>', unsafe_allow_html=True)

        if not today_trades:
            st.caption("No trades executed today yet. Click '＋ Add Trade Manually' below to record your trade.")
        else:
            rt_cols = st.columns(min(len(today_trades), 3))
            for idx_rt, rtr in enumerate(today_trades):
                rtc = "#34D399" if rtr["net_pnl"] >= 0 else "#FB7185"
                d_cls = "bb-dir-long" if rtr["direction"] == "Long" else "bb-dir-short"
                with rt_cols[idx_rt % len(rt_cols)]:
                    st.markdown(
                        f'<div class="bb-hist-card">'
                        f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">'
                        f'<div><strong style="color:#F8FAFC;font-size:.98rem;">{html.escape(rtr["asset"])}</strong> <span class="{d_cls}">{rtr["direction"]}</span></div>'
                        f'<span style="font-family:Space Grotesk,sans-serif;font-weight:800;font-size:1.05rem;color:{rtc};">{rtr["net_pnl"]:+,.2f} {_cc()}</span></div>'
                        f'<div style="color:#94A3B8;font-size:.76rem;">{rtr["session"]} · {rtr["entry_price"]:,.5f} → {rtr["exit_price"]:,.5f} · Rating {rtr["rating"]:.1f}/10</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    # ---------- My Pre-Trade Checklist (set up once, ticked on every trade) ----------
    with st.expander("✅ My Pre-Trade Checklist — set up the things you must check before every trade", expanded=not st.session_state.pre_trade_checklist_items):
        st.caption("Write one thing per line, then press Save. When you click 'Add Trade Manually' these will appear as tick boxes.")
        st.text_area(
            "Checklist items (one per line)",
            key="chk_editor_text",
            height=150,
            placeholder="Higher timeframe trend checked\nStop loss is placed\nRisk is 1% or less\nNo big news in the next 30 minutes"
        )
        if st.button("💾 Save Checklist", key="save_checklist_btn", type="primary", use_container_width=True):
            cleaned, seen = [], set()
            for line in st.session_state.chk_editor_text.splitlines():
                item = line.strip().lstrip("-•*").strip()
                if item and item.lower() not in seen:
                    seen.add(item.lower())
                    cleaned.append(item)
            st.session_state.pre_trade_checklist_items = cleaned
            save_persisted_settings({"pre_trade_checklist": json.dumps(cleaned)})
            if cleaned:
                alert("success", f"Checklist saved with {len(cleaned)} item(s). It will show up when you add a trade.")
            else:
                alert("info", "Checklist is empty. Add at least one item to use it.")
        if st.session_state.pre_trade_checklist_items:
            st.markdown("**Saved checklist:**  " + "  ·  ".join(f"✔ {html.escape(i)}" for i in st.session_state.pre_trade_checklist_items), unsafe_allow_html=True)

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

    jh1, jh2 = st.columns([7.5, 2.5], vertical_alignment="center")
    with jh1:
        st.markdown('<div style="font-family:Space Grotesk,sans-serif;font-size:1.35rem;font-weight:800;color:#F8FAFC;">📜 Trading History</div>', unsafe_allow_html=True)
    with jh2:
        if st.button("＋ Add Trade Manually", type="primary", use_container_width=True):
            st.session_state.show_add_trade_box = not st.session_state.show_add_trade_box

    if st.session_state.show_add_trade_box:
        st.markdown("#### Log New Completed Trade Manually")
        # The pair picker sits OUTSIDE the form on purpose: inside a form it cannot react instantly,
        # so the 'Other / Custom' box would never open.
        pair_col, _pair_sp = st.columns([1, 2])
        with pair_col:
            j_asset = crypto_asset_selector("Asset Pair", key_prefix="j_new", default="BTCUSDT")
        with st.form("add_journal_trade_form"):
            f2, f3, f4 = st.columns(3)
            with f2: j_dir = st.selectbox("Direction", ["Long", "Short"])
            with f3: j_sess = st.selectbox("Trading Session", TRADING_SESSIONS, index=1)
            with f4: j_date = st.date_input("Trade Date", value=now_local.date())
            f5, f6, f7, f8 = st.columns(4)
            with f5: j_ep = st.number_input("Entry Price", min_value=0.0001, value=65000.0, format="%.5f")
            with f6: j_xp = st.number_input("Exit Price", min_value=0.0001, value=66200.0, format="%.5f")
            with f7: j_qty = st.number_input("Quantity / Lots", min_value=0.0001, value=0.25, format="%.4f")
            with f8: j_fees = st.number_input(f"Commission / Fees ({_cc()})", min_value=0.0, value=6.5, step=0.5)
            f9, f10, f11 = st.columns([1.1, 1.1, 2.8])
            with f9: j_rr = st.number_input("Planned R:R", min_value=0.1, value=2.5, step=0.1)
            with f10: j_rat = st.slider("Execution Rating", 1.0, 10.0, 8.5, 0.5)
            with f11: j_emo = st.text_input("How did you feel? (Psychology)", placeholder="e.g. Calm, waited for my setup")
            j_img = st.file_uploader("Upload Trade Chart Screenshot (PNG/JPG)", type=["png", "jpg", "jpeg"])
            j_post = st.text_area("Post-Trade Review & Lessons", placeholder="What went well? What would you change?")

            chk_map = {}
            if st.session_state.pre_trade_checklist_items:
                st.markdown("**✅ Pre-Trade Checklist — tick everything you checked before this trade:**")
                for item in st.session_state.pre_trade_checklist_items:
                    chk_map[item] = st.checkbox(item, value=False, key="new_chk_" + hashlib.md5(item.encode("utf-8")).hexdigest()[:12])
            else:
                st.info("You have no pre-trade checklist yet. Open 'My Pre-Trade Checklist' above, add your items and press Save.")

            if st.form_submit_button("💾 Save Trade to History", type="primary", use_container_width=True):
                if not j_asset:
                    st.warning("Please type the custom pair symbol (for example NEARUSDT) before saving.")
                else:
                    save_journal_trade({
                        "trade_date": j_date.isoformat(),
                        "close_date": j_date.isoformat(),
                        "asset": j_asset,
                        "direction": j_dir,
                        "session": j_sess,
                        "entry_price": float(j_ep),
                        "exit_price": float(j_xp),
                        "quantity": float(j_qty),
                        "fees": float(j_fees),
                        "pre_trade_analysis": "",
                        "post_trade_review": j_post,
                        "emotions": j_emo,
                        "rr_target": float(j_rr),
                        "rating": float(j_rat),
                        "checklist_json": json.dumps(chk_map) if chk_map else "",
                        "screenshot": j_img.getvalue() if j_img else None,
                        "screenshot_mime": j_img.type if j_img else None,
                        "screenshot_name": j_img.name if j_img else None
                    }, tz_name)
                    st.session_state.show_add_trade_box = False
                    st.rerun()

    if not metrics["trades"]:
        alert("info", "Your trading history is empty. Click '＋ Add Trade Manually' above to log your first trade.")
    else:
        for tr in reversed(metrics["trades"]):
            nc = "#34D399" if tr["net_pnl"] >= 0 else "#FB7185"
            d_cls = "bb-dir-long" if tr["direction"] == "Long" else "bb-dir-short"
            badge_icon = "🟢" if tr["net_pnl"] >= 0 else "🟣"
            with st.expander(
                f"{badge_icon} #{tr['id']}  ·  {tr['trade_date']}  ·  {tr['asset']}  [{tr['direction'].upper()} · {tr['session']}]   |   Net P&L: {tr['net_pnl']:+,.2f} {_cc()}   |   R:R 1:{tr['rr_target']:.1f}   |   Score: {tr['rating']:.1f}/10",
                expanded=(st.session_state.selected_journal_trade_id == tr["id"])
            ):
                st.markdown(
                    f'<div class="bb-hist-card" style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;margin-bottom:12px;">'
                    f'<div style="display:flex;align-items:center;gap:10px;">'
                    f'<span style="font-family:Space Grotesk,sans-serif;font-size:1.15rem;font-weight:800;color:#F8FAFC;">{html.escape(tr["asset"])}</span>'
                    f'<span class="{d_cls}">{tr["direction"].upper()}</span>'
                    f'<span class="bb-live-pill">{tr["session"].upper()} SESSION</span></div>'
                    f'<div style="display:flex;gap:22px;align-items:center;font-family:JetBrains Mono,monospace;font-size:.82rem;">'
                    f'<div><span style="color:#94A3B8;">ENTRY</span><br><strong style="color:#F8FAFC;">{tr["entry_price"]:,.5f}</strong></div>'
                    f'<div><span style="color:#94A3B8;">EXIT</span><br><strong style="color:#F8FAFC;">{tr["exit_price"]:,.5f}</strong></div>'
                    f'<div><span style="color:#94A3B8;">QTY</span><br><strong style="color:#F8FAFC;">{tr["quantity"]:.4f}</strong></div>'
                    f'<div><span style="color:#94A3B8;">FEES</span><br><strong style="color:#CBD5E1;">-${tr["fees"]:,.2f}</strong></div>'
                    f'<div><span style="color:#94A3B8;">NET P&amp;L</span><br><strong style="color:{nc};font-size:1.05rem;">{tr["net_pnl"]:+,.2f} {_cc()}</strong></div>'
                    f'</div></div>',
                    unsafe_allow_html=True
                )
                ec1, ec2, ec3 = st.columns(3)
                with ec1:
                    st.markdown("**✅ Pre-Trade Checklist (saved with this trade)**")
                    _chk = parse_checklist_json(tr.get("checklist_json"))
                    if _chk:
                        for _k, _v in _chk.items():
                            st.markdown(f"{'✅' if _v else '⬜'} {html.escape(_k)}", unsafe_allow_html=True)
                    else:
                        st.caption("No checklist was saved with this trade.")
                with ec2:
                    up_post = st.text_area("Post-Trade Review & Notes", value=tr["post_trade_review"], key=f"ed_post_{tr['id']}", height=115)
                with ec3:
                    up_emo = st.text_input("Psychology / Mindset", value=tr["emotions"], key=f"ed_emo_{tr['id']}")
                    up_rat = st.slider("Execution Quality Score", 1.0, 10.0, float(tr["rating"]), 0.5, key=f"ed_rat_{tr['id']}")
                    if tr.get("screenshot"):
                        st.image(tr["screenshot"], caption=tr.get("screenshot_name") or "Trade Chart", use_container_width=True)

                b_upd, b_ai, b_del = st.columns([2, 2, 1])
                with b_upd:
                    if st.button("💾 Save Review Updates", key=f"upd_j_{tr['id']}", use_container_width=True):
                        update_journal_entry(tr["id"], {"post_trade_review": up_post, "emotions": up_emo, "rating": float(up_rat)})
                        st.rerun()
                with b_ai:
                    if st.button("🧠 Review This Trade with Personal AI Coach", key=f"ai_j_{tr['id']}", type="primary", use_container_width=True):
                        st.session_state.selected_journal_trade_id = tr["id"]
                        st.session_state["nav_target"] = "AI Analyst"
                        st.rerun()
                with b_del:
                    if st.button("Delete", key=f"del_j_{tr['id']}", type="secondary", use_container_width=True):
                        delete_journal_trade(tr["id"])
                        st.rerun()


# =========================================================
# 4. DRAWDOWN MONITOR (DYNAMIC +PROFIT / -LOSS BUFFER)
# =========================================================
elif page == "Drawdown Monitor":
    st.markdown('<div class="bb-kicker">CRYPTO RISK AI · DYNAMIC PROFIT/LOSS DRAWDOWN GOVERNANCE</div>', unsafe_allow_html=True)
    st.title("Drawdown Monitor")

    base_d = dd_buffers["base_daily_buf"]
    today_p = dd_buffers["today_pnl"]
    eff_d = dd_buffers["effective_daily_buf"]
    rem_d = dd_buffers["remaining_daily_buf"]
    d_pct = dd_buffers["daily_util_pct"]

    base_m = dd_buffers["base_max_buf"]
    tot_p = dd_buffers["total_pnl"]
    eff_m = dd_buffers["effective_max_buf"]
    rem_m = dd_buffers["remaining_max_buf"]
    m_pct = dd_buffers["max_util_pct"]
    open_r = dd_buffers["open_risk"]

    d1, d2, d3, d4 = st.columns(4)
    with d1:
        hud_card("LIVE ACCOUNT EQUITY", f"{metrics['live_equity']:,.2f} {_cc()}", f"Peak Equity: {metrics['peak_equity']:,.2f} {_cc()}", "#F8FAFC", "EQUITY")
    with d2:
        daily_col = "#34D399" if today_p > 0 else ("#FB7185" if d_pct >= 80 else "#93C5FD")
        daily_tag = f"+{today_p:,.0f} ADDED" if today_p > 0 else f"{d_pct:.1f}% USED"
        hud_card(
            "DAILY BUFFER (DYNAMIC)",
            f"{rem_d:,.2f} {_cc()}",
            f"Base {base_d:,.2f} {today_p:+,.2f} Today P&L (Open Risk -{open_r:,.2f})",
            daily_col,
            daily_tag
        )
    with d3:
        max_col = "#34D399" if tot_p > 0 else ("#FB7185" if m_pct >= 80 else "#C4B5FD")
        max_tag = f"+{tot_p:,.0f} ADDED" if tot_p > 0 else f"{m_pct:.1f}% USED"
        hud_card(
            "MAX BUFFER (DYNAMIC)",
            f"{rem_m:,.2f} {_cc()}",
            f"Base {base_m:,.2f} {tot_p:+,.2f} Total P&L (Open Risk -{open_r:,.2f})",
            max_col,
            max_tag
        )
    with d4:
        hud_card(
            "TODAY'S P&L BUFFER IMPACT",
            f"{today_p:+,.2f} {_cc()}",
            f"Effective Day Buffer: {eff_d:,.2f} {_cc()}",
            "#34D399" if today_p >= 0 else "#FB7185",
            "PROFIT + / LOSS -"
        )

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(
            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:8px;">'
            f'<span style="font-family:Space Grotesk,sans-serif;font-size:1.15rem;font-weight:800;color:#F8FAFC;">📊 Live Dynamic Buffer Breakdown (Profit Adds · Loss Subtracts)</span>'
            f'<span class="bb-live-pill">AUTO-UPDATED FROM JOURNAL</span></div>'
            f'<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:16px;">'
            f'<div class="bb-sub-box"><div class="bb-mini-lbl">1. BASE DAILY BUFFER ({global_daily_dd_limit:.1f}%)</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.35rem;font-weight:800;color:#F8FAFC;">{base_d:,.2f} {_cc()}</div><div style="color:#94A3B8;font-size:.74rem;">Starting day limit</div></div>'
            f'<div class="bb-sub-box"><div class="bb-mini-lbl">2. TODAY REALIZED P&amp;L</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.35rem;font-weight:800;color:{"#34D399" if today_p>=0 else "#FB7185"};">{today_p:+,.2f} {_cc()}</div><div style="color:#94A3B8;font-size:.74rem;">{"Added to buffer" if today_p>=0 else "Subtracted from buffer"}</div></div>'
            f'<div class="bb-sub-box"><div class="bb-mini-lbl">3. EFFECTIVE DAY BUFFER</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.35rem;font-weight:800;color:#93C5FD;">{eff_d:,.2f} {_cc()}</div><div style="color:#94A3B8;font-size:.74rem;">{base_d:,.0f} {today_p:+,.0f}</div></div>'
            f'<div class="bb-sub-box"><div class="bb-mini-lbl">4. NET AVAILABLE BUFFER</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.35rem;font-weight:800;color:#34D399;">{rem_d:,.2f} {_cc()}</div><div style="color:#94A3B8;font-size:.74rem;">After -{open_r:,.2f} open risk</div></div>'
            f'</div>',
            unsafe_allow_html=True
        )

        st.markdown(f"#### Daily Drawdown Risk Consumption ({d_pct:.1f}% Consumed · {rem_d:,.2f} {_cc()} Remaining)")
        st.progress(d_pct / 100.0)
        st.caption(f"Formula: Base Daily Limit ({base_d:,.2f} {_cc()}) + Today's Realized P&L ({today_p:+,.2f} {_cc()}) = {eff_d:,.2f} {_cc()} Effective Daily Buffer | Minus Open Risk ({open_r:,.2f} {_cc()}) = {rem_d:,.2f} {_cc()} Available.")

        st.markdown(f"#### Maximum Drawdown Risk Consumption ({m_pct:.1f}% Consumed · {rem_m:,.2f} {_cc()} Remaining)")
        st.progress(m_pct / 100.0)
        st.caption(f"Formula: Base Max Limit ({base_m:,.2f} {_cc()}) + Total Realized P&L ({tot_p:+,.2f} {_cc()}) = {eff_m:,.2f} {_cc()} Effective Max Buffer | Minus Open Risk ({open_r:,.2f} {_cc()}) = {rem_m:,.2f} {_cc()} Available.")

    with st.container(border=True):
        st.markdown('<div style="font-family:Space Grotesk,sans-serif;font-size:1.15rem;font-weight:800;color:#F8FAFC;">🔔 Drawdown Alert (Pop-up + Sound)</div>', unsafe_allow_html=True)
        st.caption("You get a pop-up with an alarm sound when your daily (or maximum) drawdown is about to be hit, and again if it is hit.")
        al1, al2, al3 = st.columns([1.2, 1.2, 2.6], vertical_alignment="center")
        with al1:
            st.toggle("Alert ON", key="dd_alert_enabled", on_change=persist_all_state_now)
        with al2:
            st.toggle("Alert sound", key="dd_alert_sound", on_change=persist_all_state_now)
        with al3:
            st.slider("Warn me when this % of my drawdown limit is used", min_value=50, max_value=99, step=1, key="dd_alert_threshold_int", on_change=lambda: st.session_state.update(dd_alert_threshold=float(st.session_state.dd_alert_threshold_int)))
        if st.button("▶ Test pop-up & sound", key="dd_alert_test_btn", use_container_width=True):
            st.session_state["dd_alert_force_test"] = True
            st.rerun()

    if eff_d <= 0 or rem_d <= 0 or eff_m <= 0 or rem_m <= 0:
        alert("danger", f"HARD KILL-SWITCH TRIGGERED: Your dynamic drawdown buffer has reached 0.00 {_cc()}! Close open positions and halt trading for 24 hours.")
    elif d_pct >= 75 or m_pct >= 75:
        alert("warning", "DRAWDOWN WARNING (>75% Buffer Used): Reduce risk per trade to 0.25%–0.50% until your buffer recovers.")
    else:
        alert("success", f"GOVERNANCE STATUS GREEN: You have {rem_d:,.2f} {_cc()} in your Daily Buffer and {rem_m:,.2f} {_cc()} in your Maximum Buffer.")


# =========================================================
# 5. AI ANALYST
# =========================================================
elif page == "AI Analyst":
    st.markdown('<div class="bb-kicker">CRYPTO RISK AI · PERFORMANCE AUDITOR &amp; REAL-TIME ECONOMIC CALENDAR</div>', unsafe_allow_html=True)
    st.title("AI Analyst")

    # Keeps the news live: every 60s this page re-checks the feed (it only downloads when the copy is 10+ min old)
    st.session_state["_cal_tick_seen"] = False
    if hasattr(st, "fragment"):
        @st.fragment(run_every="60s")
        def _calendar_live_tick():
            if not st.session_state.get("_cal_tick_seen"):
                st.session_state["_cal_tick_seen"] = True      # first run of this page load: do nothing
                return
            refresh_live_calendar()
            st.rerun()                                         # redraw countdowns and any new numbers
        _calendar_live_tick()

    live_events_raw = load_live_economic_events()
    cal_status = get_calendar_status()

    ai_k1, ai_k2, ai_k3, ai_k4 = st.columns(4)
    best_pair_lbl = metrics["top_symbols"][0]["symbol"] if metrics["top_symbols"] else "BTCUSDT"
    best_sess_lbl = max(metrics["session_stats"].items(), key=lambda x: x[1]["pnl"])[0] if metrics["trades"] else "London"
    with ai_k1:
        hud_card("PORTFOLIO EXPECTANCY", f"{metrics['expectancy']:+,.2f} {_cc()}", f"Across {metrics['total_trades']} audited trades", "#34D399" if metrics["expectancy"] >= 0 else "#FB7185", "AI EDGE")
    with ai_k2:
        hud_card("ALPHA SYMBOL & SESSION", f"{best_pair_lbl}", f"Best Window: {best_sess_lbl} Session", "#93C5FD", "FOCUS")
    with ai_k3:
        hud_card(f"ACTIVE {tz_code} CLOCK", f"{clean_time_str}", f"{now_local.strftime('%d %b %Y')} · {active_tz['label']}", "#C4B5FD", f"LIVE {tz_code}", val_id="bb-ai-active-clock")
    with ai_k4:
        if cal_status["updated"]:
            _upd = cal_status["updated"].astimezone(ZoneInfo(tz_name)).strftime("%I:%M %p")
            hud_card("LIVE NEWS FEED", f"{len(live_events_raw)} Events", f"Updated {_upd} {tz_code} · refreshes every 10 min", "#34D399", "LIVE")
        else:
            hud_card("LIVE NEWS FEED", "OFFLINE", "Could not reach the news feed yet", "#FB7185", "RETRYING")

    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown(
            '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;flex-wrap:wrap;gap:8px;">'
            '<div><span style="font-family:Space Grotesk,sans-serif;font-size:1.25rem;font-weight:800;color:#F8FAFC;">🧠 1. Overall Trade Journal Review</span>'
            '<div style="color:#94A3B8;font-size:.80rem;">A simple, easy-to-read review of all your trades: what works, what hurts, and what to do next</div></div>'
            '<span class="bb-live-pill">FULL JOURNAL INTELLIGENCE</span></div>',
            unsafe_allow_html=True
        )
        if not metrics["trades"]:
            alert("info", "Log at least 1 completed trade in Trade to generate a full portfolio AI diagnostic.")
        else:
            worst_sess = min(metrics["session_stats"].items(), key=lambda x: x[1]["pnl"])[0]
            do_best = [
                f"Your best pair is {best_pair_lbl}. It makes you the most money.",
                f"Your best time to trade is the {best_sess_lbl} session: {metrics['session_stats'][best_sess_lbl]['pnl']:+,.2f} {_cc()} with {metrics['session_stats'][best_sess_lbl]['win_rate']:.0f}% wins.",
                f"On average each trade makes you {metrics['expectancy']:+,.2f} {_cc()}. That is a positive edge." if metrics["expectancy"] >= 0 else f"When you win, you win about +{metrics['avg_winner']:,.2f} {_cc()} on average.",
            ]
            if metrics["max_win_streak"] >= 3:
                do_best.append(f"Your longest winning streak is {metrics['max_win_streak']} trades in a row. You can stay consistent.")
            leaks = []
            if metrics["win_rate"] < 45:
                leaks.append(f"You win only {metrics['win_rate']:.0f}% of your trades. You may be entering too early. Wait for confirmation first.")
            if abs(metrics["avg_loser"]) > metrics["avg_winner"] and metrics["avg_winner"] > 0:
                leaks.append(f"Your average loss ({metrics['avg_loser']:,.2f} {_cc()}) is bigger than your average win (+{metrics['avg_winner']:,.2f} {_cc()}). Cut losses sooner or let winners run longer.")
            if metrics["session_stats"][worst_sess]["pnl"] < 0:
                leaks.append(f"You lose money in the {worst_sess} session ({metrics['session_stats'][worst_sess]['pnl']:,.2f} {_cc()}). Trade less or smaller in that session.")
            if metrics["total_fees"] > max(metrics["gross_profit"] * 0.15, 1.0):
                leaks.append(f"Fees are eating your profit ({metrics['total_fees']:,.2f} {_cc()} paid in total). Try limit orders.")
            if metrics["max_loss_streak"] >= 3:
                leaks.append(f"Your longest losing streak is {metrics['max_loss_streak']} trades in a row. After 3 losses, take a break.")
            if not leaks:
                leaks.append("No big problems found. Keep risking 1% or less on each trade.")

            imp_plan = [
                f"1. Spend most of your trading time in the {best_sess_lbl} session on {best_pair_lbl}.",
                "2. Use the Risk Calculator before every trade so one loss stays around 1% of your account.",
                "3. Use limit orders when you can. They usually cost less in fees.",
                "4. Tick your pre-trade checklist and write a short review after every trade.",
            ]

            oa1, oa2, oa3 = st.columns(3)
            with oa1:
                items_html = "".join(f'<div class="bb-ai-item">✦ {html.escape(x)}</div>' for x in do_best)
                st.markdown(f'<div class="bb-ai-pillar" style="border-top:3px solid #34D399;"><div class="bb-ai-pillar-head" style="color:#34D399;"><span>✅</span><span>What You Do Well</span></div>{items_html}</div>', unsafe_allow_html=True)
            with oa2:
                items_html = "".join(f'<div class="bb-ai-item">✦ {html.escape(x)}</div>' for x in leaks)
                st.markdown(f'<div class="bb-ai-pillar" style="border-top:3px solid #FB7185;"><div class="bb-ai-pillar-head" style="color:#FB7185;"><span>⚠️</span><span>Where You Lose Money</span></div>{items_html}</div>', unsafe_allow_html=True)
            with oa3:
                items_html = "".join(f'<div class="bb-ai-item">✦ {html.escape(x)}</div>' for x in imp_plan)
                st.markdown(f'<div class="bb-ai-pillar" style="border-top:3px solid #60A5FA;"><div class="bb-ai-pillar-head" style="color:#93C5FD;"><span>🚀</span><span>Your Action Plan</span></div>{items_html}</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown(
            '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;flex-wrap:wrap;gap:8px;">'
            '<div><span style="font-family:Space Grotesk,sans-serif;font-size:1.25rem;font-weight:800;color:#F8FAFC;">🔍 2. Personal AI Coach</span>'
            '<div style="color:#94A3B8;font-size:.80rem;">Pick one trade. Your coach explains it in simple words and compares it with your other trades.</div></div>'
            '<span class="bb-live-pill">ONE-TRADE REVIEW</span></div>',
            unsafe_allow_html=True
        )
        if not metrics["trades"]:
            alert("info", "No completed trades yet. Add a trade in the Trade page and your Personal AI Coach will review it.")
        else:
            rev_trades = list(reversed(metrics["trades"]))
            label_map = {f"Trade #{t['id']}  |  {t['trade_date']}  |  {t['asset']} ({t['direction'].upper()} · {t['session']})  |  Net P&L: {t['net_pnl']:+,.2f} {_cc()}": t for t in rev_trades}
            keys_list = list(label_map.keys())
            def_idx = next((i for i, k_s in enumerate(keys_list) if label_map[k_s]["id"] == st.session_state.selected_journal_trade_id), 0)
            chosen_lbl = st.selectbox("Choose a trade to review:", keys_list, index=def_idx, key="ai_single_trade_picker")
            chosen_tr = label_map[chosen_lbl]
            audit = audit_single_trade_ai(chosen_tr, metrics, capital)

            st.markdown(
                f'<div class="bb-sub-box" style="margin:6px 0 12px;"><div class="bb-mini-lbl" style="color:#93C5FD;">IN SIMPLE WORDS</div>'
                f'<div style="color:#E2E8F0;font-size:.95rem;line-height:1.6;">{html.escape(audit["summary"])}</div></div>',
                unsafe_allow_html=True
            )

            st1, st2, st3 = st.columns(3)
            with st1:
                s_html = "".join(f'<div class="bb-ai-item">✦ {html.escape(x)}</div>' for x in audit["strengths"])
                st.markdown(f'<div class="bb-ai-pillar" style="border-left:4px solid #34D399;"><div class="bb-ai-pillar-head" style="color:#34D399;"><span>✅</span><span>What Went Well</span></div>{s_html}</div>', unsafe_allow_html=True)
            with st2:
                m_html = "".join(f'<div class="bb-ai-item">✦ {html.escape(x)}</div>' for x in audit["mistakes"])
                st.markdown(f'<div class="bb-ai-pillar" style="border-left:4px solid #FB7185;"><div class="bb-ai-pillar-head" style="color:#FB7185;"><span>⚠️</span><span>What Went Wrong</span></div>{m_html}</div>', unsafe_allow_html=True)
            with st3:
                i_html = "".join(f'<div class="bb-ai-item">✦ {html.escape(x)}</div>' for x in audit["improvements"])
                st.markdown(f'<div class="bb-ai-pillar" style="border-left:4px solid #8B5CF6;"><div class="bb-ai-pillar-head" style="color:#C4B5FD;"><span>🚀</span><span>How To Do Better</span></div>{i_html}</div>', unsafe_allow_html=True)

            st.markdown('<div style="font-family:Space Grotesk,sans-serif;font-size:1.05rem;font-weight:800;color:#F8FAFC;margin:14px 0 6px;">🔬 Deep Dive Into This Trade</div>', unsafe_allow_html=True)
            dd_cols = st.columns(2)
            for di, (d_icon, d_title, d_lines) in enumerate(audit["deep"]):
                with dd_cols[di % 2]:
                    lines_html = "".join(f'<div class="bb-ai-item">• {html.escape(x)}</div>' for x in d_lines)
                    st.markdown(f'<div class="bb-ai-pillar" style="border-top:3px solid #3B82F6;margin-bottom:10px;"><div class="bb-ai-pillar-head" style="color:#93C5FD;"><span>{d_icon}</span><span>{html.escape(d_title)}</span></div>{lines_html}</div>', unsafe_allow_html=True)

            plan_html = "".join(f'<div class="bb-ai-item">{n}. {html.escape(x)}</div>' for n, x in enumerate(audit["plan"], 1))
            st.markdown(f'<div class="bb-ai-pillar" style="border-top:3px solid #34D399;"><div class="bb-ai-pillar-head" style="color:#34D399;"><span>🎯</span><span>Your Plan For The Next Trade</span></div>{plan_html}</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        ec_top_l, ec_top_r = st.columns([7.5, 2.5], vertical_alignment="center")
        with ec_top_l:
            st.markdown(
                f'<div style="margin-bottom:8px;">'
                f'<span style="font-family:Space Grotesk,sans-serif;font-size:1.55rem;font-weight:800;color:#F8FAFC;">Economic Calendar</span>'
                f'<div style="color:#94A3B8;font-size:.82rem;">Live market news (this week &amp; next week) · Impact: High / Medium / Low · Times shown in <strong style="color:#93C5FD;">{active_tz["label"]} ({tz_code})</strong></div>'
                f'</div>',
                unsafe_allow_html=True
            )
        with ec_top_r:
            if st.button("＋ Sync / Add Live News Event", key="toggle_ecal_sync_btn", type="secondary", use_container_width=True):
                st.session_state.show_ecal_sync_box = not st.session_state.show_ecal_sync_box

        if st.session_state.show_ecal_sync_box:
            with st.form("ecal_add_live_event_form"):
                st.markdown(f"**Add or Update Real-Time Economic Release in Database (Enter Time in {tz_code}):**")
                ne1, ne2, ne3, ne4 = st.columns([1.2, 1.0, 1.0, 2.3])
                with ne1: ev_d_in = st.date_input("Release Date", value=now_local.date())
                with ne2: ev_t_in = st.text_input(f"Time ({tz_code} HH:MM)", value="20:30")
                with ne3: ev_c_in = st.selectbox("Currency", ["USD", "EUR", "GBP", "JPY", "CNY", "AUD", "CAD"])
                with ne4: ev_title_in = st.text_input("Event Title", placeholder="e.g. US Non-Farm Payrolls (NFP)")
                ne5, ne6, ne7, ne8 = st.columns(4)
                with ne5: ev_imp_in = st.selectbox("Impact", ["HIGH", "MED", "LOW"])
                with ne6: ev_per_in = st.text_input("Period", value="Current")
                with ne7: ev_fc_in = st.text_input("Forecast", value="—")
                with ne8: ev_pr_in = st.text_input("Previous", value="—")
                ev_act_in = st.text_input("Actual Value (Leave '—' if upcoming)", value="—")
                if st.form_submit_button("💾 Save to Live Economic Database", type="primary", use_container_width=True):
                    if ev_title_in.strip():
                        try:
                            hh, mm = [int(x) for x in ev_t_in.strip().split(":")]
                            local_dt_obj = datetime(ev_d_in.year, ev_d_in.month, ev_d_in.day, hh, mm, tzinfo=ZoneInfo(tz_name))
                            utc_dt_formatted = local_dt_obj.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M")
                            upsert_custom_economic_event(utc_dt_formatted, ev_c_in, ev_imp_in, ev_title_in.strip(), ev_per_in.strip(), ev_act_in.strip(), ev_fc_in.strip(), ev_pr_in.strip())
                            st.session_state.show_ecal_sync_box = False
                            st.rerun()
                        except Exception:
                            alert("warning", "Please enter time in valid 24-hour HH:MM format (e.g. 20:30).")

        tab_c1, tab_c2, tab_c3, tab_c4, tab_c5, _sp = st.columns([1.05, 0.90, 1.05, 1.05, 0.75, 2.2])
        for t_lbl, t_col in [("Upcoming", tab_c1), ("Today", tab_c2), ("Tomorrow", tab_c3), ("This Week", tab_c4), ("All", tab_c5)]:
            with t_col:
                if st.button(t_lbl, key=f"ecal_tab_{t_lbl}", type="primary" if st.session_state.ecal_day_tab == t_lbl else "secondary", use_container_width=True):
                    st.session_state.ecal_day_tab = t_lbl
                    st.rerun()

        flt_c1, flt_c2, flt_c3 = st.columns([1.8, 1.2, 2.0], vertical_alignment="center")
        with flt_c1:
            imp_choice = st.radio("Impact Filter", ["All", "High", "Med", "Low"], horizontal=True, label_visibility="collapsed", key="ecal_imp_radio")
        with flt_c2:
            cntry_choice = st.selectbox("Country Filter", ["All Countries"] + sorted({e["currency"] for e in live_events_raw} | {"USD", "EUR", "GBP", "JPY"}), label_visibility="collapsed", key="ecal_country_sel")
        with flt_c3:
            ev_search_q = st.text_input("Search events", placeholder="🔍 Search live events (NFP, ISM, Unemployment, Retail Sales, Fed)...", label_visibility="collapsed", key="ecal_search_box")

        today_local_date = now_local.date()
        tmrw_local_date = today_local_date + timedelta(days=1)

        enriched_events = []
        next_up_assigned = False
        for ev in live_events_raw:
            dt_utc = parse_utc_dt(ev["utc_dt"])
            dt_loc = dt_utc.astimezone(ZoneInfo(tz_name))
            countdown_str, is_released = format_live_countdown(dt_utc, now_utc)
            ev_date_loc = dt_loc.date()

            if ev_date_loc == today_local_date:
                day_bucket = f"Today · {dt_loc.strftime('%a, %d %b %Y')}"
                tab_tag = "Today"
            elif ev_date_loc == tmrw_local_date:
                day_bucket = f"Tomorrow · {dt_loc.strftime('%a, %d %b %Y')}"
                tab_tag = "Tomorrow"
            else:
                day_bucket = dt_loc.strftime("%A · %d %b %Y")
                tab_tag = "This Week"

            is_next_up = False
            if not is_released and not next_up_assigned:
                is_next_up = True
                next_up_assigned = True

            enriched_events.append({
                **ev,
                "dt_utc": dt_utc,
                "dt_loc": dt_loc,
                "local_time_str": dt_loc.strftime("%I:%M %p"),
                "countdown_str": countdown_str,
                "is_released": is_released,
                "is_next_up": is_next_up,
                "day_bucket": day_bucket,
                "tab_tag": tab_tag
            })

        filtered_evs = []
        for ev in enriched_events:
            if st.session_state.ecal_day_tab == "Upcoming" and ev["is_released"]:
                continue
            elif st.session_state.ecal_day_tab in ["Today", "Tomorrow"] and ev["tab_tag"] != st.session_state.ecal_day_tab:
                continue
            if imp_choice != "All" and ev["impact"] != imp_choice.upper():
                continue
            if cntry_choice != "All Countries" and ev["currency"] != cntry_choice:
                continue
            if ev_search_q.strip() and ev_search_q.strip().lower() not in ev["title"].lower() and ev_search_q.strip().lower() not in ev["currency"].lower():
                continue
            filtered_evs.append(ev)

        st.caption(f"{len(filtered_evs)} LIVE NEWS EVENTS · TIMEZONE: {tz_code} ({active_tz['label']}) · AUTO-UPDATES EVERY MINUTE · 'ACTUAL' NUMBERS ARE NOT IN THE FREE FEED — USE '＋ Sync / Add Live News Event' TO TYPE ONE IN")
        if cal_status["error"] and not cal_status["feed_count"]:
            alert("warning", "Could not download the live news feed right now (" + cal_status["error"] + "). I will retry automatically. Check the server's internet connection if this stays.")
        elif cal_status["error"]:
            alert("info", "The news feed had a small hiccup, so you are seeing the last good copy. It retries automatically.")

        if not filtered_evs:
            alert("info", "No events match the selected filter tab. Switch to 'All' or 'Upcoming' to view scheduled releases.")
        else:
            buckets_ordered = []
            bucket_map = {}
            for ev in filtered_evs:
                b = ev["day_bucket"]
                if b not in bucket_map:
                    bucket_map[b] = []
                    buckets_ordered.append(b)
                bucket_map[b].append(ev)

            for b_label in buckets_ordered:
                grp_items = bucket_map[b_label]
                st.markdown(
                    f'<div style="display:flex;justify-content:space-between;align-items:center;margin:14px 2px 8px;">'
                    f'<span style="font-family:Space Grotesk,sans-serif;font-size:1.28rem;font-weight:800;color:#F8FAFC;">{html.escape(b_label)}</span>'
                    f'<span style="font-family:JetBrains Mono,monospace;font-size:.74rem;color:#94A3B8;font-weight:700;">{len(grp_items)} EVENTS</span></div>',
                    unsafe_allow_html=True
                )

                for ev in grp_items:
                    ek = ev["event_key"]
                    is_act = (st.session_state.selected_ecal_id == ek)
                    imp_cls = "bb-impact-high" if ev["impact"] == "HIGH" else ("bb-impact-med" if ev["impact"] == "MED" else "bb-impact-low")
                    dot_col = "#FB7185" if ev["impact"] == "HIGH" else ("#FBBF24" if ev["impact"] == "MED" else "#34D399")
                    next_badge = '<span class="bb-ecal-next-tag">NEXT UP</span>' if ev["is_next_up"] else ""
                    ai_prev = autonomous_ai_news_research(ev, ev["is_released"])
                    status_badge = '<span class="bb-released-pill">✓ RELEASED</span>' if ev["is_released"] else f'<span class="bb-ai-ready-pill">✓ AI Ready</span><span class="bb-smc-badge">SMC {ai_prev["bull_prob"]}%</span>'

                    actual_display = ev["actual"] if (ev["is_released"] and ev["actual"] != "—") else ev["countdown_str"]
                    actual_color = "#34D399" if (ev["is_released"] and ev["actual"] != "—") else "#93C5FD"

                    row_col, btn_col = st.columns([8.3, 1.7], vertical_alignment="center")
                    with row_col:
                        st.markdown(
                            f'<div class="bb-ecal-row {"active" if is_act else ""}">'
                            f'{next_badge}'
                            f'<div style="font-family:Space Grotesk,sans-serif;font-weight:800;font-size:.96rem;color:#F8FAFC;">{ev["local_time_str"]}</div>'
                            f'<div><span class="bb-curr-pill">{ev["currency"]}</span></div>'
                            f'<div><span class="{imp_cls}"><span style="color:{dot_col};">●</span> {ev["impact"]}</span></div>'
                            f'<div><div style="font-weight:700;color:#F8FAFC;font-size:.94rem;">{html.escape(ev["title"])}{status_badge}</div><div style="color:#94A3B8;font-size:.75rem;">{tz_code} · {html.escape(ev["source"])}</div></div>'
                            f'<div style="text-align:right;"><div style="color:#64748B;font-size:.63rem;font-weight:800;">ACTUAL</div><div style="color:{actual_color};font-weight:700;font-size:.83rem;">{html.escape(actual_display)}</div></div>'
                            f'<div style="text-align:right;"><div style="color:#64748B;font-size:.63rem;font-weight:800;">FORECAST</div><div style="color:#CBD5E1;font-weight:700;font-size:.84rem;">{html.escape(ev["forecast"])}</div></div>'
                            f'<div style="text-align:right;"><div style="color:#64748B;font-size:.63rem;font-weight:800;">PREVIOUS</div><div style="color:#94A3B8;font-weight:700;font-size:.84rem;">{html.escape(ev["previous"])}</div></div>'
                            f'</div>',
                            unsafe_allow_html=True
                        )
                    with btn_col:
                        if st.button(
                            "▾ AI Report Open" if is_act else "🔮 Predict AI Report",
                            key=f"ecal_pick_{ek}",
                            type="primary" if is_act else "secondary",
                            use_container_width=True
                        ):
                            st.session_state.selected_ecal_id = None if is_act else ek
                            st.rerun()

                    if is_act:
                        ai_res = autonomous_ai_news_research(ev, ev["is_released"])
                        st.markdown(
                            f'<div class="bb-inline-report">'
                            f'<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:10px;">'
                            f'<div><span class="bb-live-pill">CRYPTO RISK AI · INSTITUTIONAL SMC &amp; MACRO PREDICTION · {ev["currency"]}</span>'
                            f'<div style="font-family:Space Grotesk,sans-serif;font-size:1.18rem;font-weight:800;color:#F8FAFC;margin-top:5px;">{html.escape(ev["title"])} ({ev["local_time_str"]} {tz_code})</div></div>'
                            f'<div style="text-align:right;">'
                            f'<div style="font-family:Space Grotesk,sans-serif;font-weight:800;font-size:1.0rem;color:{ai_res["regime_color"]};">{ai_res["regime"]}</div>'
                            f'<div style="font-family:JetBrains Mono,monospace;font-size:.80rem;color:#F8FAFC;font-weight:700;">HIGH-ACCURACY BUY PROBABILITY {ai_res["bull_prob"]}%  ·  SELL PROBABILITY {ai_res["bear_prob"]}%</div>'
                            f'</div></div>'
                            f'<div style="display:flex;width:100%;height:10px;border-radius:99px;overflow:hidden;margin-bottom:12px;background:#05070D;border:1px solid rgba(148,163,184,0.22);">'
                            f'<div style="width:{ai_res["bull_prob"]}%;background:linear-gradient(90deg,#059669,#34D399);"></div>'
                            f'<div style="width:{ai_res["bear_prob"]}%;background:linear-gradient(90deg,#7C3AED,#F43F5E);"></div></div>'
                            f'<div class="bb-smc-grid">'
                            f'<div class="bb-smc-box"><div class="bb-smc-lbl">1. HIGH TIMEFRAME STRUCTURE</div><div class="bb-smc-val" style="color:#93C5FD;">{html.escape(ai_res["htf_structure"])}</div></div>'
                            f'<div class="bb-smc-box"><div class="bb-smc-lbl">2. LIQUIDITY POOL &amp; SWEEP</div><div class="bb-smc-val" style="color:#FBBF24;">{html.escape(ai_res["liquidity_pool"])}</div></div>'
                            f'<div class="bb-smc-box"><div class="bb-smc-lbl">3. PREMIUM / DISCOUNT ZONE</div><div class="bb-smc-val" style="color:#34D399;">{html.escape(ai_res["zone_area"])}</div></div>'
                            f'<div class="bb-smc-box"><div class="bb-smc-lbl">4. HTF ORDER BLOCK</div><div class="bb-smc-val" style="color:#C4B5FD;">{html.escape(ai_res["order_block"])}</div></div>'
                            f'</div>'
                            f'<div style="display:grid;grid-template-columns:1.25fr 1fr 1fr;gap:12px;">'
                            f'<div class="bb-sub-box"><div class="bb-mini-lbl" style="color:#93C5FD;">📊 DATA-DRIVEN MACRO REPORT</div><div style="color:#E2E8F0;font-size:.84rem;line-height:1.58;">{html.escape(ai_res["ai_report"])}</div></div>'
                            f'<div class="bb-sub-box"><div class="bb-mini-lbl" style="color:#34D399;">🎯 SMC STRUCTURE &amp; EXECUTION</div><div style="color:#E2E8F0;font-size:.84rem;line-height:1.58;">{html.escape(ai_res["execution_plan"])}</div></div>'
                            f'<div class="bb-sub-box"><div class="bb-mini-lbl" style="color:#C4B5FD;">🛡 RISK GOVERNANCE PROTOCOL</div><div style="color:#E2E8F0;font-size:.84rem;line-height:1.58;">{html.escape(ai_res["risk_protocol"])}</div></div>'
                            f'</div></div>',
                            unsafe_allow_html=True
                        )


# =========================================================
# 7. ACCOUNTS & GUARDRAILS  (opened from the small account icon)
# =========================================================
elif page == "Accounts":
    st.markdown(GR_CSS, unsafe_allow_html=True)
    ss = st.session_state
    _aid = ss.account_id
    _accts_now = load_accounts()
    _cur_name = next((a["name"] for a in _accts_now if a["id"] == _aid), "Account 1")
    _add = bool(ss.get("gr_add_mode"))

    _pad_l, _mid, _pad_r = st.columns([0.7, 6.6, 0.7])
    with _mid:
        # ---- top row: back, your accounts (click to switch), add more ----
        _chips = _accts_now[:6]
        _tc = st.columns([1.1] + [1.35] * len(_chips) + [1.35, 0.01 + max(0, 6 - len(_chips)) * 1.0])
        with _tc[0]:
            st.button("← Back", key="gr_back_btn", on_click=_gr_back, use_container_width=True)
        for _i, _a in enumerate(_chips):
            with _tc[1 + _i]:
                _on = (_a["id"] == _aid) and not _add
                if st.button(("● " if _a["id"] == _aid else "") + _a["name"], key=f"gr_sw_{_a['id']}",
                             type="primary" if _on else "secondary", use_container_width=True):
                    if _a["id"] != _aid:
                        switch_account(_a["id"])
                    else:
                        _gr_reset()
                    st.rerun()
        with _tc[1 + len(_chips)]:
            st.button("＋ Add more", key="gr_add_more", on_click=_gr_enter_add, use_container_width=True,
                      type="primary" if _add else "secondary")

        st.markdown(
            '<div class="gr-hero"><div class="gr-hero-k">ACCOUNTS &amp; RISK GUARDRAILS</div>'
            f'<div class="gr-hero-t">{"Add new account" if _add else html.escape(_cur_name)}</div>'
            f'<div class="gr-hero-s">{"Enter the account you trade manually and set its risk limits." if _add else "Edit this account and press Save changes."}</div></div>',
            unsafe_allow_html=True
        )

        # ---- draft values (applied only when you press Save / Create) ----
        for _k in GR_SPECS:
            _gr_init(_k)
        _gr_cur_init()
        if "gr_name" not in ss: ss["gr_name"] = "" if _add else _cur_name
        if "gr_balance" not in ss: ss["gr_balance"] = 10000.0 if _add else float(ss.account_capital)

        _flash = ss.pop("gr_flash", None)
        if _flash:
            (st.warning if _flash.startswith("!") else st.success)(_flash.lstrip("!"))

        with st.container(border=True):
            st.markdown('<div class="gr-sec"><span class="gr-sec-n">1</span>ACCOUNT</div>', unsafe_allow_html=True)
            ac1, ac2 = st.columns([1.6, 1])
            with ac1:
                st.text_input("Account name", key="gr_name", max_chars=30, placeholder="e.g. Prop Firm 100K / Live / Demo")
            with ac2:
                st.number_input("Starting balance", min_value=1.0, step=100.0, key="gr_balance")
            _gr_cur_picker()

            st.markdown('<div class="gr-sec" style="margin-top:1.3rem;"><span class="gr-sec-n">2</span>RISK GUARDRAILS</div>', unsafe_allow_html=True)
            _gr_row("risk", "Risk per trade", "Share of your balance on one trade")
            _gr_row("daily", "Daily drawdown limit", "Stop trading for the day after this")
            _gr_row("maxdd", "Max drawdown limit", "Overall account drawdown you never cross")

            d_name = str(ss.get("gr_name", "")).strip()[:30]
            d_bal = float(ss.get("gr_balance", 10000.0))
            d_cur = _gr_cur_value()
            d_sym = CURRENCIES.get(d_cur, "$")
            d = {k: _gr_value(k) for k in GR_SPECS}

            st.markdown(
                '<div class="gr-mini">'
                f'<div><i>RISK PER TRADE</i><b>{_fm(d_bal * d["risk"] / 100, d_sym)}</b></div>'
                f'<div><i>MAX LOSS PER DAY</i><b>{_fm(d_bal * d["daily"] / 100, d_sym)}</b></div>'
                f'<div><i>MAX DRAWDOWN</i><b>{_fm(d_bal * d["maxdd"] / 100, d_sym)}</b></div></div>',
                unsafe_allow_html=True
            )

            _dirty = (
                d_name != _cur_name
                or abs(d_bal - float(ss.account_capital)) > 1e-9
                or d_cur != ss.account_currency
                or any(abs(float(d[k]) - float(ss[GR_SPECS[k]["canon"]])) > 1e-9 for k in GR_SPECS)
            )
            if d["risk"] > d["daily"]:
                st.warning("Risk per trade is bigger than your daily drawdown limit. A single loss would break the day.")
            if d["daily"] > d["maxdd"]:
                st.warning("Daily drawdown limit is bigger than your max drawdown limit.")

            st.markdown("<div style='height:4px;'></div>", unsafe_allow_html=True)
            if _add:
                sb1, sb2 = st.columns([2, 1])
                with sb1:
                    st.button("✅  Create account & open it", type="primary", use_container_width=True, on_click=_gr_create, key="gr_create_btn")
                with sb2:
                    st.button("Cancel", use_container_width=True, on_click=_gr_reset, key="gr_cancel_btn")
            else:
                sb1, sb2, sb3 = st.columns([1.25, 0.9, 1.6], vertical_alignment="center")
                with sb1:
                    st.button("💾  Save changes", type="primary", use_container_width=True, on_click=_gr_save, key="gr_save_btn")
                with sb2:
                    st.button("↺  Reset", use_container_width=True, on_click=_gr_reset, key="gr_reset_btn", disabled=not _dirty)
                with sb3:
                    st.markdown(
                        '<span class="gr-pill gr-pill-warn">● Unsaved changes</span>' if _dirty
                        else '<span class="gr-pill gr-pill-ok">✓ All changes saved</span>',
                        unsafe_allow_html=True
                    )

        if not _add and _aid != "main":
            with st.expander("Delete this account", expanded=False):
                _conf = st.checkbox("I understand: this permanently removes all its trades and settings.", key=f"gr_del_conf_{_aid}")
                if st.button("🗑 Delete this account", key=f"gr_del_{_aid}", disabled=not _conf, use_container_width=True):
                    _del_id = _aid
                    switch_account("main")
                    delete_account(_del_id)
                    st.rerun()


# =========================================================
# 6. OVERVIEW
# =========================================================
elif page == "Overview":
    st.markdown('<div class="bb-kicker">CRYPTO RISK AI · SYSTEM ARCHITECTURE &amp; CAPABILITY GUIDE</div>', unsafe_allow_html=True)
    st.title("Overview")
    st.caption(f"Interactive operational guide to every Crypto Risk AI module · Live Timezone: {active_tz['label']} ({tz_code})")

    ov_cards = [
        (
            "📊", "Dashboard", "Dashboard", "Open Dashboard →",
            "Your institutional command center displaying Total P&L, Planned Risk, Realized P&L, Win Rate, interactive Equity & Drawdown Curves (1D–ALL), Your Stats matrix, Win/Loss Distribution, Long vs Short breakdown, Day Performance, Top Symbols, Session Performance (Asian/London/NY), and the interactive Trading Calendar.",
            ["Equity & Drawdown Curve", "Your Stats Matrix", "Trading Calendar"]
        ),
        (
            "🧮", "Risk Calculator", "Risk Calculator", "Open Risk Calculator →",
            "Computes exact position quantity, initial margin, net profit at Take Profit after manual USD commission fees, liquidation distance, Quarter-Kelly optimal risk %, and consecutive stop-out survival buffer before deploying trades directly into your Active Open Positions. All inputs save immediately and every 1 second.",
            ["Instant + 1s Auto-Save", "Commission Fee Deduct", "1-Click Deploy"]
        ),
        (
            "📜", "Trades & Trading History", "Trade", "Open Trade & History →",
            "Manage your active open positions, close trades directly into your journal, or manually log completed trades with your own custom Pre-Trade Checklist, Post-Trade Review, Psychology notes and chart screenshots. Pair list has an 'Other / Custom' box for any symbol.",
            ["Manual Trade Entry", "Custom Checklist", "Any Custom Pair"]
        ),
        (
            "🛡", "Drawdown Monitor", "Drawdown Monitor", "Open Drawdown Monitor →",
            "Dynamic prop-firm and portfolio risk governance engine where daily profits automatically add to your daily buffer (+Profit) and losses subtract (-Loss), tracking Live Account Equity, Peak High-Water Mark, and automated kill-switch protection. A pop-up with alarm sound warns you before the daily drawdown is hit.",
            ["Dynamic +Profit Buffer", "Pop-up + Sound Alert", "Kill-Switch"]
        ),
        (
            "🧠", "AI Analyst & Economic Calendar", "AI Analyst", "Open AI Analyst →",
            "Combines an easy-to-read Overall Trade Journal Review and a Personal AI Coach (deep review of one trade) with a live economic news calendar (High / Medium / Low impact) in your chosen timezone, plus Smart Money Concepts predictions.",
            ["Personal AI Coach", "Live News Calendar", "SMC News Predictions"]
        ),
        (
            "💾", "Instant + 1-Second Persistent SQLite Auto-Save", "Risk Calculator", "Verify Persistent Calculator →",
            "Every Risk Calculator input, account setting, drawdown limit, timezone selection, active position, checklist and journal entry is saved instantly. Each phone or browser has its own private data, and each device can keep several trading accounts, each with its own trades and settings.",
            ["Separate Data Per Device", "Multiple Accounts", "Persistent SQLite DB"]
        )
    ]

    for row_start in range(0, len(ov_cards), 2):
        col_a, col_b = st.columns(2)
        for idx_offset, target_col in enumerate([col_a, col_b]):
            icon, title, target_page, btn_txt, desc, tags = ov_cards[row_start + idx_offset]
            tags_html = "".join(f'<span class="bb-ov-tag">{html.escape(tg)}</span>' for tg in tags)
            with target_col:
                st.markdown(
                    f'<div class="bb-ov-card">'
                    f'<div>'
                    f'<div style="display:flex;align-items:center;gap:12px;margin-bottom:10px;">'
                    f'<div class="bb-kpi-icon">{icon}</div>'
                    f'<div style="font-family:Space Grotesk,sans-serif;font-size:1.22rem;font-weight:800;color:#F8FAFC;">{html.escape(title)}</div>'
                    f'</div>'
                    f'<div style="color:#CBD5E1;font-size:.87rem;line-height:1.62;">{html.escape(desc)}</div>'
                    f'</div>'
                    f'<div class="bb-ov-tag-row">{tags_html}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                if st.button(btn_txt, key=f"ov_jump_{row_start}_{idx_offset}", type="primary", use_container_width=True):
                    st.session_state.workspace_page = target_page
                    persist_all_state_now()
                    st.rerun()

st.markdown(f'<div class="bb-footer">CRYPTO RISK AI · INSTITUTIONAL RISK GOVERNANCE &amp; MANUAL JOURNAL TERMINAL · ACTIVE ZONE: {tz_code} · LAST DB SYNC: {st.session_state.last_db_sync_ts} UTC (1S AUTO-SAVE ACTIVE)</div>', unsafe_allow_html=True)