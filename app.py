import streamlit as st
import streamlit.components.v1 as components
import html, sqlite3, json, calendar, re
from datetime import datetime, date, timedelta, timezone
from zoneinfo import ZoneInfo
from pathlib import Path

st.set_page_config(
    page_title="Crypto AI Risk Manager | Institutional Risk & Journal Terminal",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="collapsed"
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
DEFAULT_CHECKLIST = ["Checked higher timeframe", "Risk within limits", "Fits my trading plan", "Key levels identified", "Economic calendar checked"]
DB_PATH = Path(__file__).with_name("crypto_risk_ai.db")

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
        f'<title>{html.escape(str(lbl))}: {v:+,.2f} USD</title></circle>'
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


def get_db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def _cols(conn, tbl):
    return {r["name"] for r in conn.execute(f"PRAGMA table_info({tbl})").fetchall()}


def _add_col(conn, tbl, col, kind):
    if col not in _cols(conn, tbl):
        conn.execute(f"ALTER TABLE {tbl} ADD COLUMN {col} {kind}")


def init_database():
    with get_db() as conn:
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


def load_persisted_settings():
    with get_db() as conn:
        rows = conn.execute("SELECT key, value FROM app_settings").fetchall()
    return {r["key"]: r["value"] for r in rows}


def save_persisted_settings(settings_dict):
    with get_db() as conn:
        for k, v in settings_dict.items():
            conn.execute("INSERT OR REPLACE INTO app_settings (key, value) VALUES (?, ?)", (str(k), str(v)))


def persist_all_state_now():
    payload = {
        "account_capital": float(st.session_state.get("account_capital", 200000.0)),
        "account_risk_percent": float(st.session_state.get("account_risk_percent", 1.0)),
        "global_daily_dd_limit": float(st.session_state.get("global_daily_dd_limit", 5.0)),
        "global_max_dd_limit": float(st.session_state.get("global_max_dd_limit", 10.0)),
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
        "rc_use_live_eq": "1" if st.session_state.get("rc_use_live_eq", True) else "0"
    }
    save_persisted_settings(payload)
    st.session_state.last_db_sync_ts = datetime.now(timezone.utc).strftime("%H:%M:%S")


def _make_stable_event_key(curr, d_str, hhmm, title):
    slug = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    return f"live_{curr.lower()}_{d_str}_{hhmm.replace(':', '')}_{slug}"


def seed_and_sync_realtime_calendar():
    now_utc = datetime.now(timezone.utc)
    today_utc = now_utc.date()

    weekly_schedule = {
        0: [
            ("10:00", "EUR", "MED", "Eurozone Sentix Investor Confidence", "Current", "-14.2", "-13.5", "-12.8", "MED", "Sentix Macro DB"),
            ("15:00", "USD", "MED", "US Conference Board Employment Trends", "Current", "108.4", "108.1", "107.9", "MED", "US Macro Feed"),
            ("21:00", "USD", "HIGH", "Spot BTC & ETH ETF Institutional Net Flow", "Daily", "+$412M", "+$350M", "+$285M", "HIGH", "Institutional ETF DB")
        ],
        1: [
            ("10:00", "EUR", "HIGH", "Eurozone Core CPI Flash Estimate (YoY)", "Current", "2.7%", "2.7%", "2.7%", "HIGH", "Eurostat Live DB"),
            ("15:00", "USD", "HIGH", "US JOLTS Job Openings", "Current", "7.62M", "7.55M", "7.44M", "HIGH", "BLS Labor Feed"),
            ("15:00", "USD", "MED", "ISM Manufacturing Prices Paid", "Current", "54.8", "54.2", "53.9", "MED", "ISM Macro Feed")
        ],
        2: [
            ("13:15", "USD", "HIGH", "ADP Non-Farm Employment Change", "Current", "148K", "145K", "152K", "HIGH", "ADP Research DB"),
            ("15:00", "USD", "HIGH", "ISM Services PMI", "Current", "54.5", "54.1", "56.0", "HIGH", "ISM Macro Feed"),
            ("15:30", "USD", "LOW", "EIA Crude Oil Inventories", "Current", "-1.4M", "-0.9M", "-1.8M", "LOW", "EIA Energy DB")
        ],
        3: [
            ("13:30", "USD", "HIGH", "US Initial Jobless Claims", "Current", "218K", "220K", "215K", "HIGH", "US Dept of Labor"),
            ("15:00", "USD", "MED", "Factory Orders (MoM)", "Current", "1.3%", "0.8%", "-0.2%", "MED", "US Census DB"),
            ("21:30", "USD", "MED", "Federal Reserve Balance Sheet (H.4.1)", "Current", "$2.929T", "—", "$2.941T", "HIGH", "Federal Reserve H.4.1")
        ],
        4: [
            ("10:00", "EUR", "MED", "Eurozone Retail Sales (YoY)", "Current", "—", "1.7%", "2.9%", "MED", "Eurostat Live DB"),
            ("13:30", "USD", "HIGH", "US Non-Farm Payrolls (NFP)", "Current", "—", "90K", "12K", "EXTREME", "BLS Employment DB"),
            ("13:30", "USD", "HIGH", "US Unemployment Rate", "Current", "—", "4.1%", "4.1%", "HIGH", "BLS Employment DB"),
            ("13:30", "USD", "HIGH", "Average Hourly Earnings (YoY)", "Current", "—", "3.1%", "3.1%", "HIGH", "BLS Employment DB"),
            ("18:00", "USD", "LOW", "Baker Hughes US Oil Rig Count", "Current", "—", "484", "482", "LOW", "Baker Hughes DB")
        ],
        5: [
            ("14:00", "USD", "MED", "CFTC Bitcoin & S&P 500 Speculative Net Positions", "Current", "—", "+16.0K", "+14.2K", "MED", "CFTC COT Feed"),
            ("18:30", "USD", "LOW", "Global Crypto Stablecoin Supply & On-Chain Liquidity", "Current", "—", "+$1.10B", "+$940M", "LOW", "On-Chain Liquidity DB")
        ],
        6: [
            ("17:00", "USD", "MED", "CME Bitcoin Futures Gap & Open Interest", "Current", "—", "$14.2B", "$13.9B", "MED", "CME Derivatives DB"),
            ("23:50", "JPY", "HIGH", "Japan GDP Growth Annualized (Final)", "Current", "—", "0.9%", "0.9%", "MED", "Cabinet Office Japan")
        ]
    }

    with get_db() as conn:
        conn.execute("DELETE FROM economic_events_live WHERE source != 'Live User/Feed Sync'")
        conn.execute("""
            DELETE FROM economic_events_live
            WHERE rowid NOT IN (
                SELECT MIN(rowid)
                FROM economic_events_live
                GROUP BY utc_dt, currency, LOWER(TRIM(title))
            )
        """)

        for offset in range(7):
            target_d = today_utc + timedelta(days=offset)
            d_str = target_d.isoformat()
            for hhmm, curr, imp, title, per, actual_v, forecast_v, prev_v, beta, src in weekly_schedule.get(target_d.weekday(), []):
                ekey = _make_stable_event_key(curr, d_str, hhmm, title)
                conn.execute("""
                    INSERT OR REPLACE INTO economic_events_live
                    (event_key, utc_dt, currency, impact, title, period, actual, forecast, previous, crypto_beta, source)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (ekey, f"{d_str} {hhmm}", curr, imp, title, per, actual_v, forecast_v, prev_v, beta, src))


def load_live_economic_events():
    seed_and_sync_realtime_calendar()
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM economic_events_live ORDER BY utc_dt ASC, title ASC").fetchall()
    seen = set()
    unique_events = []
    for r in rows:
        d = dict(r)
        sig = (d["utc_dt"], d["currency"], d["title"].strip().lower())
        if sig not in seen:
            seen.add(sig)
            unique_events.append(d)
    return unique_events


def upsert_custom_economic_event(utc_dt_str, currency, impact, title, period, actual, forecast, previous):
    slug = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    ekey = f"custom_{currency.lower()}_{utc_dt_str.replace(' ', '_').replace(':', '')}_{slug}"
    with get_db() as conn:
        conn.execute("""
            INSERT OR REPLACE INTO economic_events_live (event_key, utc_dt, currency, impact, title, period, actual, forecast, previous, crypto_beta, source)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (ekey, utc_dt_str, currency, impact, title, period, actual or "—", forecast or "—", previous or "—", "HIGH", "Live User/Feed Sync"))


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


init_database()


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

    daily_loss_consumed = max(0.0, -today_pnl) + open_risk
    daily_util_pct = min((daily_loss_consumed / max(effective_daily_buf, 1.0)) * 100.0, 100.0)

    max_loss_consumed = max(0.0, -total_pnl) + open_risk
    max_util_pct = min((max_loss_consumed / max(effective_max_buf, 1.0)) * 100.0, 100.0)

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


def audit_single_trade_ai(trade, metrics, base_capital):
    net, gross, fees, ep, xp, direction, session, rating = trade["net_pnl"], trade["gross_pnl"], trade["fees"], trade["entry_price"], trade["exit_price"], trade["direction"], trade["session"], trade["rating"]
    move_pct = ((xp - ep) / ep * 100.0) if ep else 0.0
    if direction == "Short":
        move_pct = -move_pct
    eq_imp = (net / max(base_capital, 1.0)) * 100.0
    try:
        checks = json.loads(trade.get("checklist_json") or "{}")
    except Exception:
        checks = {}
    unchecked = [i for i in DEFAULT_CHECKLIST if isinstance(checks, dict) and checks and not checks.get(i, True)]
    mistakes, improvements, strengths = [], [], []

    if net > 0:
        strengths.append(f"Clean Profit Execution: Captured {net:+,.2f} USD ({move_pct:+.2f}% directional move) on {trade['asset']}.")
        if move_pct < 0.8:
            improvements.append("Partial Profit Scaling: Scale out 50% at 1:1.5 R:R and trail Stop-Loss to breakeven to capture extended trend runners.")
    else:
        if abs(eq_imp) > 1.5:
            mistakes.append(f"Position Over-Sizing: This single trade lost {abs(eq_imp):.2f}% ({net:,.2f} USD) of account equity, exceeding the 1.0% institutional cap.")
            improvements.append("Strict Position Sizing: Calculate contract quantity via the Risk Calculator prior to entry so any stop-out is capped at 1.0%.")
        else:
            strengths.append(f"Controlled Risk Discipline: Drawdown was strictly capped at {abs(eq_imp):.2f}% ({net:,.2f} USD), preserving core account capital.")
            mistakes.append(f"Premature / Counter-Momentum Entry: Price moved {move_pct:+.2f}% against the entry immediately after execution.")
            improvements.append("HTF Confirmation Filter: Wait for a confirmed liquidity sweep and 15m/1H candle close before entering.")

    if gross > 0 and fees > gross * 0.25:
        mistakes.append(f"Elevated Fee Drag: Commission fees ({fees:,.2f} USD) consumed {(fees / gross * 100):.1f}% of gross profit.")
        improvements.append("Maker Order Execution: Utilize Limit Post-Only orders instead of market orders to cut commission drag by 50%.")

    if unchecked:
        mistakes.append(f"Pre-Trade Checklist Bypassed: {', '.join(unchecked)} were not verified prior to entry.")
        improvements.append("Mandatory Checklist Gate: Complete all 5 pre-trade verification rules before deploying capital.")
    else:
        strengths.append("100% Pre-Trade Execution Checklist compliance maintained.")

    if not trade["pre_trade_analysis"].strip() or trade["pre_trade_analysis"] == "Closed from Live Open Positions":
        mistakes.append("Missing Pre-Trade Thesis: No structured technical setup or invalidation level was documented prior to entry.")
        improvements.append("Document HTF bias, liquidity zone, and exact stop invalidation before opening every trade.")

    if not trade["post_trade_review"].strip():
        mistakes.append("Incomplete Post-Trade Review: No post-execution self-evaluation was logged after closing the position.")
        improvements.append("Log a concise Post-Trade Review in Trading History evaluating entry timing and exit management.")

    sp = metrics["session_stats"].get(session, {})
    if sp.get("trades", 0) >= 2 and sp.get("pnl", 0.0) < 0:
        mistakes.append(f"Underperforming Session ({session}): Historical net P&L in the {session} session is {sp['pnl']:+,.2f} USD.")
        improvements.append(f"Reduce position size by 50% during {session} hours or focus capital on your highest-expectancy session.")

    if rating < 6.5:
        mistakes.append(f"Sub-Optimal Setup Rating ({rating:.1f}/10): Indicates impulsive or FOMO-driven execution.")
        improvements.append("Restrict execution exclusively to A+ setups rated 8.0/10 or higher.")

    if not mistakes:
        mistakes.append("Zero major risk or execution deviations detected — disciplined institutional execution.")
    if not improvements:
        improvements.append("Maintain this exact risk sizing, session selectivity, and execution discipline across upcoming setups.")

    return {"move_pct": move_pct, "strengths": strengths, "mistakes": mistakes, "improvements": improvements}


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

_init_defaults = [
    ("workspace_page", _saved_cfg.get("workspace_page", "Dashboard")),
    ("active_tz_idx", int(_saved_cfg.get("active_tz_idx", 0))),
    ("account_capital", float(_saved_cfg.get("account_capital", 200000.0))),
    ("account_risk_percent", float(_saved_cfg.get("account_risk_percent", 1.0))),
    ("global_daily_dd_limit", float(_saved_cfg.get("global_daily_dd_limit", 5.0))),
    ("global_max_dd_limit", float(_saved_cfg.get("global_max_dd_limit", 10.0))),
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
    # UI Ephemeral States
    ("show_tz_search", False),
    ("tz_search_query", ""),
    ("cal_year", get_active_now("Asia/Kolkata").year),
    ("cal_month", get_active_now("Asia/Kolkata").month),
    ("selected_cal_date", None),
    ("selected_journal_trade_id", None),
    ("show_add_trade_box", False),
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

pages = ["Dashboard", "Risk Calculator", "Trade", "Drawdown Monitor", "AI Analyst", "Overview"]
if "nav_target" in st.session_state:
    tp = st.session_state.pop("nav_target")
    if tp in pages:
        st.session_state.workspace_page = tp
        persist_all_state_now()

active_tz = WORLD_TIMEZONES[st.session_state.active_tz_idx]
tz_name = active_tz["tz"]
tz_code = active_tz["code"]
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
    for idx, p_name in enumerate(pages):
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
    _, tz_mid, _ = st.columns([1.2, 2.2, 1.2])
    with tz_mid:
        q_tz = st.text_input(
            "Search Country / City Timezone",
            value=st.session_state.tz_search_query,
            placeholder="Search country or city: India, Dubai, USA, London...",
            key="tz_search_input_box",
            label_visibility="collapsed"
        )
        st.session_state.tz_search_query = q_tz
        ql = q_tz.strip().lower()
        matched_tz = [
            (i, item) for i, item in enumerate(WORLD_TIMEZONES)
            if not ql or ql in item["label"].lower() or ql in item["keywords"] or ql in item["code"].lower()
        ] or list(enumerate(WORLD_TIMEZONES))
        tz_labels = [f"{item['label']} [{item['code']}] — {get_active_now(item['tz']).strftime('%I:%M %p')}" for _, item in matched_tz]
        cur_pos = next((pos for pos, (orig_i, _) in enumerate(matched_tz) if orig_i == st.session_state.active_tz_idx), 0)
        picked_tz_lbl = st.selectbox("Select Timezone", tz_labels, index=cur_pos, key="tz_match_selector", label_visibility="collapsed")
        new_orig_idx = matched_tz[tz_labels.index(picked_tz_lbl)][0]
        if new_orig_idx != st.session_state.active_tz_idx:
            st.session_state.active_tz_idx = new_orig_idx
            persist_all_state_now()
            st.rerun()

st.markdown('</div>', unsafe_allow_html=True)

page = st.session_state.workspace_page

st.markdown(
    f'<div class="bb-hero">'
    f'<div class="bb-eyebrow">QUANTITATIVE EXECUTION &amp; GOVERNANCE SUITE · ACTIVE ZONE: {html.escape(active_tz["label"].upper())} ({tz_code})</div>'
    f'<div class="bb-hero-title">Crypto AI Risk Manager<span class="bb-hero-pill">● INSTANT + 1S SQLITE AUTO-SAVE</span></div>'
    f'<div class="bb-hero-copy">Institutional position sizing, dynamic +Profit / -Loss drawdown buffer governance, manual trade journaling, AI trade coaching, and live economic calendar intelligence.</div>'
    f'</div>',
    unsafe_allow_html=True
)

with st.expander("⚙ Account & Governance Settings (Instant + 1s Auto-Saved)", expanded=False):
    a1, a2, a3, a4 = st.columns(4)
    with a1:
        capital = st.number_input("Starting Balance (USD)", min_value=1.0, step=100.0, key="account_capital", on_change=persist_all_state_now)
    with a2:
        risk_percent = st.number_input("Risk Per Trade (%)", min_value=0.01, max_value=100.0, step=0.1, key="account_risk_percent", on_change=persist_all_state_now)
    with a3:
        global_daily_dd_limit = st.number_input("Daily Drawdown Limit (%)", min_value=0.01, max_value=100.0, step=0.5, key="global_daily_dd_limit", on_change=persist_all_state_now)
    with a4:
        global_max_dd_limit = st.number_input("Maximum Drawdown Limit (%)", min_value=0.01, max_value=100.0, step=0.5, key="global_max_dd_limit", on_change=persist_all_state_now)

persist_all_state_now()

positions = load_positions(tz_name, tz_code)
journal = load_journal()
metrics = compute_connected_metrics(journal, positions, capital, tz_name)
dd_buffers = compute_dynamic_drawdown_buffers(capital, global_daily_dd_limit, global_max_dd_limit, metrics)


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
                st.markdown(f'<div class="bb-perf-big" style="color:#EF4444;">{max_tf_dd:,.2f} USD</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="bb-perf-big" style="color:{"#34D399" if pp>=0 else "#FB7185"};">{pp:+,.2f} USD</div>', unsafe_allow_html=True)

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
            ("Total P&L", f"{metrics['realized_pnl']:+,.2f} USD", "#34D399" if metrics["realized_pnl"] >= 0 else "#FB7185"),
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
        with mhl: st.markdown(f'<div style="display:flex;align-items:baseline;gap:14px;flex-wrap:wrap;padding-top:4px;"><span style="font-family:Space Grotesk,sans-serif;font-size:1.35rem;font-weight:800;color:#F8FAFC;">📅 Trading Calendar</span><span style="font-size:.84rem;color:#94A3B8;font-weight:600;">Monthly: <strong style="color:{"#34D399" if mtot>=0 else "#FB7185"};">{mtot:+,.2f} USD</strong></span></div>', unsafe_allow_html=True)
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
    with t1: hud_card("LIVE ACCOUNT EQUITY", f"{metrics['live_equity']:,.2f} USD", f"Base: {capital:,.2f} USD", "#F8FAFC", "EQUITY")
    with t2: hud_card("RISK BUDGET / TRADE", f"{max(metrics['live_equity'],1.0)*risk_percent/100:,.2f} USD", f"{risk_percent:.2f}% of Live Equity", "#93C5FD", "LOCKED")
    with t3: hud_card("EFFECTIVE DAILY BUFFER", f"{dd_buffers['remaining_daily_buf']:,.2f} USD", f"Base {dd_buffers['base_daily_buf']:,.0f} {dd_buffers['today_pnl']:+,.0f} Today P&L", "#34D399" if dd_buffers["today_pnl"] >= 0 else "#C4B5FD", "DYNAMIC")
    with t4: hud_card("ACTIVE OPEN EXPOSURE", f"{metrics['total_exposure']:,.2f} USD", f"{metrics['open_count']} open positions", "#34D399", "OPEN")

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
            commission_usd = st.number_input("Commission / Fees ($ USD)", min_value=0.0, step=0.5, format="%.2f", key="rc_commission", on_change=persist_all_state_now)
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
        with r1: hud_card("OPTIMAL POSITION SIZE", f"{qty:,.4f} {asset.replace('USDT','')}", f"Notional: {pos_val:,.2f} USD", "#F8FAFC", "SIZE")
        with r2: hud_card("INITIAL MARGIN REQUIRED", f"{margin_req:,.2f} USD", f"Leverage: {leverage}x Isolated", "#93C5FD", "MARGIN")
        with r3: hud_card("NET PROFIT AT TP", f"+{pot_profit:,.2f} USD", f"R:R 1:{rr_ratio:.2f} (Commission -${est_fees:,.2f})", "#34D399", "REWARD")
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
            alert("danger", f"Required margin ({margin_req:,.2f} USD) exceeds available equity ({sizing_cap:,.2f} USD). Increase leverage or widen Stop Loss.")
        elif rr_ratio < 1.5:
            alert("warning", f"Risk-to-Reward is 1:{rr_ratio:.2f}. Professional setups target at least 1:2.0 R:R.")
        else:
            alert("success", f"Setup validated & persisted: Risking {risk_amt:,.2f} USD ({risk_percent:.2f}%) for +{pot_profit:,.2f} USD target (1:{rr_ratio:.2f} R:R, Commission -${est_fees:,.2f}).")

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
                f'Effective Daily Buffer: <strong style="color:#F8FAFC;">{dd_buffers["effective_daily_buf"]:,.2f}</strong> · Buffer Left: <strong style="color:#34D399;">{dd_buffers["remaining_daily_buf"]:,.2f} USD</strong>'
                f'</div>',
                unsafe_allow_html=True
            )

        if not positions:
            alert(
                "info",
                f"No active open positions right now. Base Daily Buffer: {dd_buffers['base_daily_buf']:,.2f} USD | Today's Realized P&L: {dd_buffers['today_pnl']:+,.2f} USD | Effective Daily Buffer Available: {dd_buffers['remaining_daily_buf']:,.2f} USD."
            )
        else:
            for p in positions:
                notional = p["Entry Price"] * p["Quantity"]
                planned_r = abs(p["Entry Price"] - p["Stop Loss"]) * p["Quantity"]
                margin_u = notional / p["Leverage"]
                pc1, pc2 = st.columns([6.5, 3.5], vertical_alignment="center")
                with pc1:
                    d_cls = "bb-dir-long" if p["Direction"] == "Long" else "bb-dir-short"
                    st.markdown(f'<div class="bb-sub-box"><div style="display:flex;justify-content:space-between;align-items:center;"><div><strong style="font-size:1.05rem;color:#F8FAFC;">{html.escape(p["Asset"])}</strong> <span class="{d_cls}">{p["Direction"]} {p["Leverage"]}x</span></div><span style="color:#94A3B8;font-size:.76rem;">Opened: {html.escape(p["Created At"])}</span></div><div style="margin-top:8px;color:#CBD5E1;font-size:.84rem;">Entry: <strong>{p["Entry Price"]:,.5f}</strong> · SL: <strong style="color:#FB7185;">{p["Stop Loss"]:,.5f}</strong> · Qty: <strong>{p["Quantity"]:.4f}</strong> · Margin: <strong>{margin_u:,.2f} USD</strong> · Planned Risk: <strong style="color:#C4B5FD;">-{planned_r:,.2f} USD</strong></div></div>', unsafe_allow_html=True)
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
                                "checklist_json": json.dumps({i: True for i in DEFAULT_CHECKLIST})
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
            st.markdown(f'<div style="text-align:right;font-family:Space Grotesk,sans-serif;font-weight:800;font-size:.95rem;color:{"#34D399" if tp_today>=0 else "#FB7185"};">{len(today_trades)} Trade{"s" if len(today_trades)!=1 else ""} Today · {tp_today:+,.2f} USD</div>', unsafe_allow_html=True)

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
                        f'<span style="font-family:Space Grotesk,sans-serif;font-weight:800;font-size:1.05rem;color:{rtc};">{rtr["net_pnl"]:+,.2f} USD</span></div>'
                        f'<div style="color:#94A3B8;font-size:.76rem;">{rtr["session"]} · {rtr["entry_price"]:,.5f} → {rtr["exit_price"]:,.5f} · Rating {rtr["rating"]:.1f}/10</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    jh1, jh2 = st.columns([7.5, 2.5], vertical_alignment="center")
    with jh1:
        st.markdown('<div style="font-family:Space Grotesk,sans-serif;font-size:1.35rem;font-weight:800;color:#F8FAFC;">📜 Trading History</div>', unsafe_allow_html=True)
    with jh2:
        if st.button("＋ Add Trade Manually", type="primary", use_container_width=True):
            st.session_state.show_add_trade_box = not st.session_state.show_add_trade_box

    if st.session_state.show_add_trade_box:
        with st.form("add_journal_trade_form"):
            st.markdown("#### Log New Completed Trade Manually")
            f1, f2, f3, f4 = st.columns(4)
            with f1: j_asset = crypto_asset_selector("Asset Pair", key_prefix="j_new", default="BTCUSDT")
            with f2: j_dir = st.selectbox("Direction", ["Long", "Short"])
            with f3: j_sess = st.selectbox("Trading Session", TRADING_SESSIONS, index=1)
            with f4: j_date = st.date_input("Trade Date", value=now_local.date())
            f5, f6, f7, f8 = st.columns(4)
            with f5: j_ep = st.number_input("Entry Price", min_value=0.0001, value=65000.0, format="%.5f")
            with f6: j_xp = st.number_input("Exit Price", min_value=0.0001, value=66200.0, format="%.5f")
            with f7: j_qty = st.number_input("Quantity / Lots", min_value=0.0001, value=0.25, format="%.4f")
            with f8: j_fees = st.number_input("Commission / Fees ($ USD)", min_value=0.0, value=6.5, step=0.5)
            f9, f10, f11 = st.columns([1.1, 1.1, 2.8])
            with f9: j_rr = st.number_input("Planned R:R", min_value=0.1, value=2.5, step=0.1)
            with f10: j_rat = st.slider("Execution Rating", 1.0, 10.0, 8.5, 0.5)
            with f11: j_emo = st.text_input("Psychology / Emotion State", placeholder="e.g. Calm, waited for liquidity sweep")
            j_img = st.file_uploader("Upload Trade Chart Screenshot (PNG/JPG)", type=["png", "jpg", "jpeg"])
            t_col1, t_col2 = st.columns(2)
            with t_col1: j_pre = st.text_area("Pre-Trade Thesis & Setup", placeholder="HTF bias, entry trigger, stop invalidation...")
            with t_col2: j_post = st.text_area("Post-Trade Review & Lessons", placeholder="What went well? Any early exit or FOMO?")
            st.markdown("**Pre-Trade Execution Checklist:**")
            chk_cols = st.columns(5)
            chk_map = {item: chk_cols[i].checkbox(item, value=True, key=f"new_chk_{i}") for i, item in enumerate(DEFAULT_CHECKLIST)}
            if st.form_submit_button("💾 Save Trade to History", type="primary", use_container_width=True):
                if j_asset:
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
                        "pre_trade_analysis": j_pre,
                        "post_trade_review": j_post,
                        "emotions": j_emo,
                        "rr_target": float(j_rr),
                        "rating": float(j_rat),
                        "checklist_json": json.dumps(chk_map),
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
                f"{badge_icon} #{tr['id']}  ·  {tr['trade_date']}  ·  {tr['asset']}  [{tr['direction'].upper()} · {tr['session']}]   |   Net P&L: {tr['net_pnl']:+,.2f} USD   |   R:R 1:{tr['rr_target']:.1f}   |   Score: {tr['rating']:.1f}/10",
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
                    f'<div><span style="color:#94A3B8;">NET P&amp;L</span><br><strong style="color:{nc};font-size:1.05rem;">{tr["net_pnl"]:+,.2f} USD</strong></div>'
                    f'</div></div>',
                    unsafe_allow_html=True
                )
                ec1, ec2, ec3 = st.columns(3)
                with ec1:
                    up_pre = st.text_area("Pre-Trade Thesis & Setup", value=tr["pre_trade_analysis"], key=f"ed_pre_{tr['id']}", height=115)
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
                        update_journal_entry(tr["id"], {"pre_trade_analysis": up_pre, "post_trade_review": up_post, "emotions": up_emo, "rating": float(up_rat)})
                        st.rerun()
                with b_ai:
                    if st.button("🧠 Audit This Trade in AI Analyst", key=f"ai_j_{tr['id']}", type="primary", use_container_width=True):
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
        hud_card("LIVE ACCOUNT EQUITY", f"{metrics['live_equity']:,.2f} USD", f"Peak Equity: {metrics['peak_equity']:,.2f} USD", "#F8FAFC", "EQUITY")
    with d2:
        daily_col = "#34D399" if today_p > 0 else ("#FB7185" if d_pct >= 80 else "#93C5FD")
        daily_tag = f"+{today_p:,.0f} ADDED" if today_p > 0 else f"{d_pct:.1f}% USED"
        hud_card(
            "DAILY BUFFER (DYNAMIC)",
            f"{rem_d:,.2f} USD",
            f"Base {base_d:,.2f} {today_p:+,.2f} Today P&L (Open Risk -{open_r:,.2f})",
            daily_col,
            daily_tag
        )
    with d3:
        max_col = "#34D399" if tot_p > 0 else ("#FB7185" if m_pct >= 80 else "#C4B5FD")
        max_tag = f"+{tot_p:,.0f} ADDED" if tot_p > 0 else f"{m_pct:.1f}% USED"
        hud_card(
            "MAX BUFFER (DYNAMIC)",
            f"{rem_m:,.2f} USD",
            f"Base {base_m:,.2f} {tot_p:+,.2f} Total P&L (Open Risk -{open_r:,.2f})",
            max_col,
            max_tag
        )
    with d4:
        hud_card(
            "TODAY'S P&L BUFFER IMPACT",
            f"{today_p:+,.2f} USD",
            f"Effective Day Buffer: {eff_d:,.2f} USD",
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
            f'<div class="bb-sub-box"><div class="bb-mini-lbl">1. BASE DAILY BUFFER ({global_daily_dd_limit:.1f}%)</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.35rem;font-weight:800;color:#F8FAFC;">{base_d:,.2f} USD</div><div style="color:#94A3B8;font-size:.74rem;">Starting day limit</div></div>'
            f'<div class="bb-sub-box"><div class="bb-mini-lbl">2. TODAY REALIZED P&amp;L</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.35rem;font-weight:800;color:{"#34D399" if today_p>=0 else "#FB7185"};">{today_p:+,.2f} USD</div><div style="color:#94A3B8;font-size:.74rem;">{"Added to buffer" if today_p>=0 else "Subtracted from buffer"}</div></div>'
            f'<div class="bb-sub-box"><div class="bb-mini-lbl">3. EFFECTIVE DAY BUFFER</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.35rem;font-weight:800;color:#93C5FD;">{eff_d:,.2f} USD</div><div style="color:#94A3B8;font-size:.74rem;">{base_d:,.0f} {today_p:+,.0f}</div></div>'
            f'<div class="bb-sub-box"><div class="bb-mini-lbl">4. NET AVAILABLE BUFFER</div><div style="font-family:Space Grotesk,sans-serif;font-size:1.35rem;font-weight:800;color:#34D399;">{rem_d:,.2f} USD</div><div style="color:#94A3B8;font-size:.74rem;">After -{open_r:,.2f} open risk</div></div>'
            f'</div>',
            unsafe_allow_html=True
        )

        st.markdown(f"#### Daily Drawdown Risk Consumption ({d_pct:.1f}% Consumed · {rem_d:,.2f} USD Remaining)")
        st.progress(d_pct / 100.0)
        st.caption(f"Formula: Base Daily Limit ({base_d:,.2f} USD) + Today's Realized P&L ({today_p:+,.2f} USD) = {eff_d:,.2f} USD Effective Daily Buffer | Minus Open Risk ({open_r:,.2f} USD) = {rem_d:,.2f} USD Available.")

        st.markdown(f"#### Maximum Drawdown Risk Consumption ({m_pct:.1f}% Consumed · {rem_m:,.2f} USD Remaining)")
        st.progress(m_pct / 100.0)
        st.caption(f"Formula: Base Max Limit ({base_m:,.2f} USD) + Total Realized P&L ({tot_p:+,.2f} USD) = {eff_m:,.2f} USD Effective Max Buffer | Minus Open Risk ({open_r:,.2f} USD) = {rem_m:,.2f} USD Available.")

    if eff_d <= 0 or rem_d <= 0 or eff_m <= 0 or rem_m <= 0:
        alert("danger", "HARD KILL-SWITCH TRIGGERED: Your dynamic drawdown buffer has reached 0.00 USD! Close open positions and halt trading for 24 hours.")
    elif d_pct >= 75 or m_pct >= 75:
        alert("warning", "DRAWDOWN WARNING (>75% Buffer Used): Reduce risk per trade to 0.25%–0.50% until your buffer recovers.")
    else:
        alert("success", f"GOVERNANCE STATUS GREEN: You have {rem_d:,.2f} USD in your Daily Buffer and {rem_m:,.2f} USD in your Maximum Buffer.")


# =========================================================
# 5. AI ANALYST
# =========================================================
elif page == "AI Analyst":
    st.markdown('<div class="bb-kicker">CRYPTO RISK AI · PERFORMANCE AUDITOR &amp; REAL-TIME ECONOMIC CALENDAR</div>', unsafe_allow_html=True)
    st.title("AI Analyst")

    live_events_raw = load_live_economic_events()

    ai_k1, ai_k2, ai_k3, ai_k4 = st.columns(4)
    best_pair_lbl = metrics["top_symbols"][0]["symbol"] if metrics["top_symbols"] else "BTCUSDT"
    best_sess_lbl = max(metrics["session_stats"].items(), key=lambda x: x[1]["pnl"])[0] if metrics["trades"] else "London"
    with ai_k1:
        hud_card("PORTFOLIO EXPECTANCY", f"{metrics['expectancy']:+,.2f} USD", f"Across {metrics['total_trades']} audited trades", "#34D399" if metrics["expectancy"] >= 0 else "#FB7185", "AI EDGE")
    with ai_k2:
        hud_card("ALPHA SYMBOL & SESSION", f"{best_pair_lbl}", f"Best Window: {best_sess_lbl} Session", "#93C5FD", "FOCUS")
    with ai_k3:
        hud_card(f"ACTIVE {tz_code} CLOCK", f"{clean_time_str}", f"{now_local.strftime('%d %b %Y')} · {active_tz['label']}", "#C4B5FD", f"LIVE {tz_code}", val_id="bb-ai-active-clock")
    with ai_k4:
        hud_card("LIVE MACRO DB EVENTS", f"{len(live_events_raw)} Synced", f"7-Day Rolling Schedule ({tz_code})", "#34D399", "SQLITE LIVE")

    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown(
            '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;flex-wrap:wrap;gap:8px;">'
            '<div><span style="font-family:Space Grotesk,sans-serif;font-size:1.25rem;font-weight:800;color:#F8FAFC;">🧠 1. Overall Trade Journal AI Performance Audit</span>'
            '<div style="color:#94A3B8;font-size:.80rem;">Comprehensive evaluation of your execution strengths, statistical leaks, and actionable optimization plan</div></div>'
            '<span class="bb-live-pill">FULL JOURNAL INTELLIGENCE</span></div>',
            unsafe_allow_html=True
        )
        if not metrics["trades"]:
            alert("info", "Log at least 1 completed trade in Trade to generate a full portfolio AI diagnostic.")
        else:
            worst_sess = min(metrics["session_stats"].items(), key=lambda x: x[1]["pnl"])[0]
            do_best = [
                f"Top Alpha Asset: {best_pair_lbl} is your highest-performing instrument.",
                f"Peak Liquidity Window: Generated {metrics['session_stats'][best_sess_lbl]['pnl']:+,.2f} USD ({metrics['session_stats'][best_sess_lbl]['win_rate']:.1f}% win rate) during the {best_sess_lbl} session.",
                f"Positive Expectancy Edge: Averaging {metrics['expectancy']:+,.2f} USD net return per executed trade." if metrics["expectancy"] >= 0 else f"Winner Capture Efficiency: Winning executions average +{metrics['avg_winner']:,.2f} USD."
            ]
            leaks = []
            if metrics["win_rate"] < 45:
                leaks.append(f"Low Strike Rate ({metrics['win_rate']:.1f}%): Premature entries prior to HTF confirmation are triggering avoidable stop-outs.")
            if abs(metrics["avg_loser"]) > metrics["avg_winner"] and metrics["avg_winner"] > 0:
                leaks.append(f"Asymmetric Loss Magnitude: Average loss ({metrics['avg_loser']:,.2f} USD) exceeds average winner (+{metrics['avg_winner']:,.2f} USD).")
            if metrics["session_stats"][worst_sess]["pnl"] < 0:
                leaks.append(f"Session Drawdown Leak ({worst_sess}): Net drawdown of {metrics['session_stats'][worst_sess]['pnl']:,.2f} USD concentrated in {worst_sess} hours.")
            if metrics["total_fees"] > max(metrics["gross_profit"] * 0.15, 1.0):
                leaks.append(f"Commission Erosion: Fees (-{metrics['total_fees']:,.2f} USD) are reducing net profitability.")
            if not leaks:
                leaks.append("No major statistical leaks detected — continue enforcing the 1.0% maximum risk-per-trade rule.")

            imp_plan = [
                f"1. Concentrate 70% of weekly capital deployment during the {best_sess_lbl} session on {best_pair_lbl} and top-ranked pairs.",
                "2. Run every setup through the Risk Calculator prior to entry to enforce a strict 1.0% equity risk ceiling.",
                "3. Replace market orders with Limit Post-Only entries to cut commission drag by up to 50%."
            ]

            oa1, oa2, oa3 = st.columns(3)
            with oa1:
                items_html = "".join(f'<div class="bb-ai-item">✦ {html.escape(x)}</div>' for x in do_best)
                st.markdown(f'<div class="bb-ai-pillar" style="border-top:3px solid #34D399;"><div class="bb-ai-pillar-head" style="color:#34D399;"><span>✅</span><span>Core Strengths &amp; Edge</span></div>{items_html}</div>', unsafe_allow_html=True)
            with oa2:
                items_html = "".join(f'<div class="bb-ai-item">✦ {html.escape(x)}</div>' for x in leaks)
                st.markdown(f'<div class="bb-ai-pillar" style="border-top:3px solid #FB7185;"><div class="bb-ai-pillar-head" style="color:#FB7185;"><span>⚠️</span><span>Identified Weaknesses &amp; Leaks</span></div>{items_html}</div>', unsafe_allow_html=True)
            with oa3:
                items_html = "".join(f'<div class="bb-ai-item">✦ {html.escape(x)}</div>' for x in imp_plan)
                st.markdown(f'<div class="bb-ai-pillar" style="border-top:3px solid #60A5FA;"><div class="bb-ai-pillar-head" style="color:#93C5FD;"><span>🚀</span><span>Actionable Improvement Plan</span></div>{items_html}</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown(
            '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;flex-wrap:wrap;gap:8px;">'
            '<div><span style="font-family:Space Grotesk,sans-serif;font-size:1.25rem;font-weight:800;color:#F8FAFC;">🔍 2. Personal Per-Trade AI Coach</span>'
            '<div style="color:#94A3B8;font-size:.80rem;">Granular single-trade diagnostic evaluating execution quality, mistakes, and next-setup refinements</div></div>'
            '<span class="bb-live-pill">SINGLE-TRADE DIAGNOSTICS</span></div>',
            unsafe_allow_html=True
        )
        if not metrics["trades"]:
            alert("info", "No completed trades available yet. Record a trade in Trade to inspect per-trade AI diagnostics.")
        else:
            rev_trades = list(reversed(metrics["trades"]))
            label_map = {f"Trade #{t['id']}  |  {t['trade_date']}  |  {t['asset']} ({t['direction'].upper()} · {t['session']})  |  Net P&L: {t['net_pnl']:+,.2f} USD": t for t in rev_trades}
            keys_list = list(label_map.keys())
            def_idx = next((i for i, k_s in enumerate(keys_list) if label_map[k_s]["id"] == st.session_state.selected_journal_trade_id), 0)
            chosen_lbl = st.selectbox("Select Execution from Trading History:", keys_list, index=def_idx, key="ai_single_trade_picker")
            chosen_tr = label_map[chosen_lbl]
            audit = audit_single_trade_ai(chosen_tr, metrics, capital)

            st1, st2, st3 = st.columns(3)
            with st1:
                s_html = "".join(f'<div class="bb-ai-item">✦ {html.escape(x)}</div>' for x in audit["strengths"])
                st.markdown(f'<div class="bb-ai-pillar" style="border-left:4px solid #34D399;"><div class="bb-ai-pillar-head" style="color:#34D399;"><span>✅</span><span>What Went Well</span></div>{s_html}</div>', unsafe_allow_html=True)
            with st2:
                m_html = "".join(f'<div class="bb-ai-item">✦ {html.escape(x)}</div>' for x in audit["mistakes"])
                st.markdown(f'<div class="bb-ai-pillar" style="border-left:4px solid #FB7185;"><div class="bb-ai-pillar-head" style="color:#FB7185;"><span>⚠️</span><span>Execution Mistakes</span></div>{m_html}</div>', unsafe_allow_html=True)
            with st3:
                i_html = "".join(f'<div class="bb-ai-item">✦ {html.escape(x)}</div>' for x in audit["improvements"])
                st.markdown(f'<div class="bb-ai-pillar" style="border-left:4px solid #8B5CF6;"><div class="bb-ai-pillar-head" style="color:#C4B5FD;"><span>🚀</span><span>How To Improve Next Time</span></div>{i_html}</div>', unsafe_allow_html=True)

    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        ec_top_l, ec_top_r = st.columns([7.5, 2.5], vertical_alignment="center")
        with ec_top_l:
            st.markdown(
                f'<div style="margin-bottom:8px;">'
                f'<span style="font-family:Space Grotesk,sans-serif;font-size:1.55rem;font-weight:800;color:#F8FAFC;">Economic Calendar</span>'
                f'<div style="color:#94A3B8;font-size:.82rem;">Real-Time Macro Database (Today, Tomorrow &amp; Rolling 7-Day Current Week) · Synced to <strong style="color:#93C5FD;">{active_tz["label"]} ({tz_code})</strong></div>'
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
            cntry_choice = st.selectbox("Country Filter", ["All Countries", "USD", "EUR", "JPY", "GBP", "CNY"], label_visibility="collapsed", key="ecal_country_sel")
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

        st.caption(f"{len(filtered_evs)} LIVE DATABASE EVENTS · TIMEZONE: {tz_code} ({active_tz['label']}) · CLICK 'PREDICT AI REPORT' FOR SMC HTF STRUCTURE, LIQUIDITY & ORDER BLOCK ANALYSIS")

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
            "Manage your active open positions, close trades directly into your journal, or manually log completed trades with Pre-Trade Thesis, Post-Trade Review, Psychology tags, Execution Checklist, and chart screenshots.",
            ["Manual Trade Entry", "Chart Screenshot Log", "Execution Checklist"]
        ),
        (
            "🛡", "Drawdown Monitor", "Drawdown Monitor", "Open Drawdown Monitor →",
            "Dynamic prop-firm and portfolio risk governance engine where daily profits automatically add to your daily buffer (+Profit) and losses subtract (-Loss), tracking Live Account Equity, Peak High-Water Mark, and automated kill-switch protection.",
            ["Dynamic +Profit Buffer", "Trailing Max DD", "Kill-Switch Alerts"]
        ),
        (
            "🧠", "AI Analyst & Economic Calendar", "AI Analyst", "Open AI Analyst →",
            "Combines an Overall Trade Journal AI Diagnostic and Per-Trade AI Coach with a real-time SQLite-backed Economic Calendar synced to your chosen country timezone and Smart Money Concepts (HTF Structure, Liquidity Pools, Discount/Premium Zones, Order Blocks) predictions.",
            ["Per-Trade AI Coach", "Live Macro Calendar", "SMC News Predictions"]
        ),
        (
            "💾", "Instant + 1-Second Persistent SQLite Auto-Save", "Risk Calculator", "Verify Persistent Calculator →",
            "Every Risk Calculator input, account setting, drawdown limit, timezone selection, active position, and manual journal entry is persisted immediately on change and synced every 1 second to SQLite so refreshing or reopening the browser never loses your updated values.",
            ["Instant + 1s Auto-Save", "Zero Refresh Data Loss", "Persistent SQLite DB"]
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