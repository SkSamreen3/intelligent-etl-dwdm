"""
Intelligent ETL Automation System — Premium Glassmorphism UI
Light theme · Glassmorphism · Gradient · Animations
"""

import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import sys, os, time, traceback
from datetime import datetime
from io import BytesIO

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from src.etl_pipeline import IntelligentETLPipeline
    from src.missing_value_handler import MissingValueHandler
    from src.data_normalizer import DataNormalizer
    from src.outlier_detector import OutlierDetector
except Exception as e:
    st.error(f"❌ Import error: {e}")
    st.stop()

# ──────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ETL Automation System",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ──────────────────────────────────────────────────────────────────────────────
# PREMIUM GLASSMORPHISM CSS
# ──────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ━━━━━━━━━━━━━━━━━ KEYFRAME ANIMATIONS ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */
@keyframes fadeUp   { from { opacity:0; transform:translateY(18px); } to { opacity:1; transform:translateY(0); } }
@keyframes fadeIn   { from { opacity:0; }                              to { opacity:1; } }
@keyframes pulse    { 0%,100%{opacity:1} 50%{opacity:.5} }
@keyframes shimmer  { 0%{background-position:-200% center} 100%{background-position:200% center} }
@keyframes floatOrb { 0%,100%{transform:translateY(0) scale(1)} 50%{transform:translateY(-18px) scale(1.04)} }

/* ━━━━━━━━━━━━━━━━━ GLOBAL RESET ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

/* Smooth universal micro-transitions */
* { transition: background .3s ease, color .2s ease,
               box-shadow .25s ease, border-color .25s ease,
               transform .22s ease, opacity .22s ease; }

/* ━━━━━━━━━━━━━━━━━ BULLETPROOF LIGHT BACKGROUND ━━━━━━━━━━━━━━━━━━━━━━━━━━ */
/* Target EVERY layer Streamlit uses — dark mode cannot survive this */
html, body { background: #eef2ff !important; }

.stApp,
.stApp > div,
.stApp > div > div,
[data-testid="stAppViewContainer"],
[data-testid="stAppViewContainer"] > section,
[data-testid="stAppViewBlockContainer"],
section[data-testid="stMain"],
[data-testid="stMain"],
.main {
    background: linear-gradient(135deg,
        #eef2ff 0%, #f0f9ff 35%, #fdf4ff 70%, #f8fafc 100%) !important;
    background-color: #eef2ff !important;
    color: #0f172a !important;
    min-height: 100vh;
}

/* Kill Streamlit's default dark/grey element backgrounds */
[data-testid="stAppViewContainer"] > .main > .block-container,
.block-container {
    background: transparent !important;
}

/* Nuke any remaining dark surfaces Streamlit injects */
[data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"] {
    background: transparent !important;
}

html, body,
.stApp,
.stApp > div,
[data-testid="stAppViewContainer"],
[data-testid="stAppViewBlockContainer"],
section[data-testid="stMain"],
.main, .block-container {
    font-family: 'Inter', sans-serif !important;
    color: #0f172a !important;
}

/* Decorative orbs */
[data-testid="stAppViewContainer"]::before {
    content: '';
    position: fixed; top:-120px; left:-120px;
    width: 500px; height: 500px; border-radius: 50%;
    background: radial-gradient(circle, rgba(99,102,241,.18) 0%, transparent 65%);
    animation: floatOrb 8s ease-in-out infinite;
    pointer-events: none; z-index: 0;
}
[data-testid="stAppViewContainer"]::after {
    content: '';
    position: fixed; bottom:-100px; right:-100px;
    width: 420px; height: 420px; border-radius: 50%;
    background: radial-gradient(circle, rgba(139,92,246,.15) 0%, transparent 65%);
    animation: floatOrb 10s ease-in-out infinite reverse;
    pointer-events: none; z-index: 0;
}

.block-container {
    padding: 1.8rem 3rem 4rem !important;
    max-width: 1100px !important;
    margin: 0 auto !important;
    position: relative; z-index: 1;
    animation: fadeIn .5s ease both;
}

/* hide chrome */
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stSidebar"] { display: none !important; }

/* scrollbar */
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-thumb { background: rgba(99,102,241,.35); border-radius: 99px; }

/* ━━━━━━━━━━━━━━━━━ HIDE NAV BUTTON ROW COMPLETELY ━━━━━━━━━━━━━━━━━━━━━━━━ */
/* Hide buttons AND collapse the entire row's height/spacing */
.nav-done, .nav-active, .nav-pending {
    height: 0 !important;
    overflow: hidden !important;
    margin: 0 !important;
    padding: 0 !important;
    visibility: hidden !important;
    pointer-events: none !important;
}
.nav-done   div.stButton > button,
.nav-active div.stButton > button,
.nav-pending div.stButton > button { display: none !important; }

/* ━━━━━━━━━━━━━━━━━ GLASS UTILITY ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */
.glass {
    background: rgba(255,255,255,0.62) !important;
    backdrop-filter: blur(14px) !important;
    -webkit-backdrop-filter: blur(14px) !important;
    border: 1px solid rgba(255,255,255,0.45) !important;
    box-shadow: 0 8px 32px rgba(99,102,241,.10), 0 2px 8px rgba(0,0,0,.06) !important;
    border-radius: 18px !important;
    transition: box-shadow .25s, transform .25s;
}
.glass:hover {
    box-shadow: 0 12px 40px rgba(99,102,241,.16), 0 4px 12px rgba(0,0,0,.08) !important;
    transform: translateY(-2px);
}

/* ━━━━━━━━━━━━━━━━━ HERO ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */
.hero {
    background: linear-gradient(135deg,
        rgba(99,102,241,.92) 0%,
        rgba(124,58,237,.88) 55%,
        rgba(139,92,246,.82) 100%) !important;
    backdrop-filter: blur(20px) !important;
    border: 1px solid rgba(255,255,255,.3) !important;
    border-radius: 24px !important;
    padding: 3rem 2.5rem 2.8rem !important;
    text-align: center;
    margin-bottom: 2rem;
    position: relative; overflow: hidden;
    box-shadow: 0 20px 60px rgba(99,102,241,.35), 0 0 0 1px rgba(255,255,255,.2) !important;
    animation: fadeUp .6s ease both;
}
.hero::before {
    content:'';
    position:absolute; top:-60px; right:-60px;
    width:280px; height:280px; border-radius:50%;
    background: rgba(255,255,255,.08);
    pointer-events: none;
}
.hero::after {
    content:'';
    position:absolute; bottom:-40px; left:-40px;
    width:200px; height:200px; border-radius:50%;
    background: rgba(255,255,255,.06);
    pointer-events: none;
}
.hero-badge {
    display:inline-flex; align-items:center; gap:.4rem;
    background:rgba(255,255,255,.18);
    border:1px solid rgba(255,255,255,.35);
    backdrop-filter:blur(8px);
    color:#e0e7ff;
    font-size:.7rem; font-weight:700;
    padding:.28rem 1rem; border-radius:999px;
    letter-spacing:.1em; margin-bottom:1.1rem;
}
.hero-title {
    font-size:2.35rem; font-weight:900;
    color:#ffffff !important;
    letter-spacing:-.03em; line-height:1.1;
    margin-bottom:.6rem;
    text-shadow: 0 2px 20px rgba(0,0,0,.15);
}
.hero-sub {
    color:rgba(255,255,255,.72) !important;
    font-size:.95rem; font-weight:400;
    letter-spacing:.03em;
}
.hero-sub b { color:rgba(255,255,255,.95) !important; }

/* ━━━━━━━━━━━━━━━━━ STEP TIMELINE ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */
.stepper {
    background: rgba(255,255,255,.62);
    backdrop-filter: blur(14px);
    border: 1px solid rgba(255,255,255,.45);
    border-radius: 18px;
    padding: 1.4rem 2rem;
    display: flex; align-items: center; justify-content: center;
    gap: 0; margin: 1.5rem 0 2rem;
    box-shadow: 0 4px 20px rgba(99,102,241,.08);
    animation: fadeUp .7s .1s ease both;
}
.st-node { display:flex; align-items:center; gap:.55rem; flex:1; position:relative; }
.st-circle {
    width:38px; height:38px; border-radius:50%;
    display:flex; align-items:center; justify-content:center;
    font-size:.8rem; font-weight:800;
    flex-shrink:0; transition:all .3s;
}
.st-circle.done {
    background: linear-gradient(135deg,#10b981,#6ee7b7);
    color:#fff; box-shadow:0 0 0 4px rgba(16,185,129,.18);
}
.st-circle.active {
    background: linear-gradient(135deg,#6366f1,#8b5cf6);
    color:#fff; box-shadow:0 0 0 4px rgba(99,102,241,.22);
}
.st-circle.pending {
    background:rgba(255,255,255,.7);
    color:#94a3b8; border:2px solid #e2e8f0;
}
.st-label { font-size:.8rem; font-weight:600; }
.st-label.done   { color:#059669; }
.st-label.active { color:#4f46e5; }
.st-label.pending{ color:#94a3b8; }
.st-line { flex:1; height:2px; margin:0 .5rem; border-radius:999px; transition:background .4s; }
.st-line.done   { background:linear-gradient(90deg,#10b981,#6ee7b7); }
.st-line.pending{ background:#e2e8f0; }

/* ━━━━━━━━━━━━━━━━━ NAV BUTTON OVERRIDES ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */
.nav-done   div.stButton > button {
    background: rgba(16,185,129,.1) !important; color:#059669 !important;
    border:1px solid rgba(16,185,129,.3) !important;
    box-shadow:none !important; font-size:.8rem !important; padding:.4rem .9rem !important;
    border-radius:10px !important; font-weight:600 !important;
}
.nav-active div.stButton > button {
    background: linear-gradient(135deg,#6366f1,#8b5cf6) !important;
    color:#fff !important; border:none !important;
    box-shadow:0 4px 14px rgba(99,102,241,.32) !important;
    font-size:.8rem !important; padding:.4rem .9rem !important;
    border-radius:10px !important; font-weight:700 !important;
}
.nav-pending div.stButton > button {
    background: rgba(241,245,249,.6) !important; color:#cbd5e1 !important;
    border:1px solid #e2e8f0 !important; box-shadow:none !important;
    font-size:.8rem !important; padding:.4rem .9rem !important;
    border-radius:10px !important; cursor:not-allowed !important;
}

/* ━━━━━━━━━━━━━━━━━ SECTION LABELS ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */
.s-eye  { font-size:.67rem; font-weight:800; letter-spacing:.14em;
          text-transform:uppercase; color:#6366f1; margin-bottom:.35rem; }
.s-h   { font-size:1.35rem; font-weight:800; color:#0f172a !important;
          letter-spacing:-.02em; margin-bottom:.3rem; }
.s-sub { font-size:.83rem; color:#64748b; margin-bottom:1.3rem; font-weight:400; }

/* ━━━━━━━━━━━━━━━━━ GLASS CARDS (inner) ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */
.g-card {
    background: rgba(255,255,255,.62);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(255,255,255,.45);
    border-radius: 16px;
    padding: 1.4rem 1.3rem;
    box-shadow: 0 4px 20px rgba(99,102,241,.08), 0 1px 4px rgba(0,0,0,.04);
    transition: transform .25s, box-shadow .25s;
    animation: fadeUp .5s ease both;
}
.g-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 32px rgba(99,102,241,.14);
}

/* ━━━━━━━━━━━━━━━━━ FORMAT BADGES ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */
.fmt-row { display:flex; gap:.55rem; margin-bottom:1rem; flex-wrap:wrap; }
.fmt-b {
    display:inline-flex; align-items:center; gap:.35rem;
    background:rgba(99,102,241,.08);
    border:1px solid rgba(99,102,241,.2);
    border-radius:8px; padding:.3rem .75rem;
    font-size:.78rem; font-weight:600; color:#4f46e5;
    transition: background .2s, transform .2s;
}
.fmt-b:hover { background:rgba(99,102,241,.14); transform:translateY(-1px); }

/* ━━━━━━━━━━━━━━━━━ KPI STRIP ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */
.kpi-row { display:flex; gap:.7rem; flex-wrap:wrap; margin:1.2rem 0; }
.kpi {
    flex:1; min-width:100px;
    background:rgba(255,255,255,.7);
    backdrop-filter:blur(10px);
    border:1px solid rgba(255,255,255,.5);
    border-radius:14px; padding:.95rem .85rem;
    text-align:center;
    box-shadow:0 2px 10px rgba(99,102,241,.07);
    transition:transform .22s, box-shadow .22s;
    animation:fadeUp .5s ease both;
}
.kpi:hover { transform:translateY(-3px); box-shadow:0 8px 24px rgba(99,102,241,.14); }
.kpi .kv { font-size:1.65rem; font-weight:800; color:#4f46e5; line-height:1; }
.kpi .kl { font-size:.68rem; color:#64748b; font-weight:600;
           text-transform:uppercase; letter-spacing:.07em; margin-top:.32rem; }
.kpi.g .kv { color:#059669; }
.kpi.a .kv { color:#d97706; }
.kpi.r .kv { color:#dc2626; }

/* ━━━━━━━━━━━━━━━━━ QUALITY TILES ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */
.qt {
    background:rgba(255,255,255,.7);
    border:1px solid rgba(255,255,255,.5);
    border-radius:14px; padding:1.1rem 1rem;
    box-shadow:0 2px 10px rgba(0,0,0,.05);
    transition:transform .22s;
}
.qt:hover { transform:translateY(-2px); }
.qt .ql { font-size:.72rem; font-weight:700; color:#64748b;
          text-transform:uppercase; letter-spacing:.09em; margin-bottom:.5rem; }
.qt .qv { font-size:1.6rem; font-weight:800; margin-bottom:.5rem; }
.qt .qtrack { height:5px; background:#e2e8f0; border-radius:999px; overflow:hidden; }
.qt .qfill  { height:100%; border-radius:999px; transition:width .5s ease; }
.qt .qdesc  { font-size:.72rem; color:#94a3b8; margin-top:.4rem; }
.qg .qv { color:#059669; } .qg .qfill { background:linear-gradient(90deg,#059669,#34d399); }
.qa .qv { color:#d97706; } .qa .qfill { background:linear-gradient(90deg,#d97706,#fbbf24); }
.qr .qv { color:#dc2626; } .qr .qfill { background:linear-gradient(90deg,#dc2626,#f87171); }

/* ━━━━━━━━━━━━━━━━━ PIPELINE TABLE ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */
.ptable { width:100%; border-collapse:collapse; font-size:.84rem; }
.ptable th {
    background:rgba(99,102,241,.06); color:#64748b;
    font-weight:700; font-size:.72rem;
    text-transform:uppercase; letter-spacing:.08em;
    text-align:left; padding:.65rem .9rem;
    border-bottom:1px solid rgba(99,102,241,.12);
}
.ptable td {
    padding:.6rem .9rem;
    border-bottom:1px solid rgba(0,0,0,.04);
    color:#374151;
}
.ptable tr:hover td { background:rgba(99,102,241,.03); }
.ptable tr:last-child td { border-bottom:none; }
.bok {
    display:inline-flex; align-items:center; gap:.3rem;
    background:rgba(5,150,105,.1); color:#059669;
    padding:.12rem .5rem; border-radius:999px;
    font-size:.72rem; font-weight:700;
    border:1px solid rgba(5,150,105,.2);
}

/* ━━━━━━━━━━━━━━━━━ BANNERS ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */
.bn-i { background:rgba(99,102,241,.08); border:1px solid rgba(99,102,241,.2);
        padding:.8rem 1.1rem; border-radius:12px; color:#4338ca;
        font-size:.84rem; margin:.6rem 0; animation:fadeIn .4s ease; }
.bn-s { background:rgba(5,150,105,.08); border:1px solid rgba(5,150,105,.2);
        padding:.8rem 1.1rem; border-radius:12px; color:#065f46;
        font-size:.84rem; margin:.6rem 0; animation:fadeIn .4s ease; }
.bn-w { background:rgba(217,119,6,.08); border:1px solid rgba(217,119,6,.2);
        padding:.8rem 1.1rem; border-radius:12px; color:#92400e;
        font-size:.84rem; margin:.6rem 0; animation:fadeIn .4s ease; }
.bn-e { background:rgba(220,38,38,.08); border:1px solid rgba(220,38,38,.2);
        padding:.8rem 1.1rem; border-radius:12px; color:#991b1b;
        font-size:.84rem; margin:.6rem 0; animation:fadeIn .4s ease; }

/* ━━━━━━━━━━━━━━━━━ WAREHOUSE BAR ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */
.wh-bar {
    display:flex; align-items:center; gap:.8rem;
    background:rgba(255,255,255,.7);
    border:1px solid rgba(255,255,255,.5);
    border-radius:12px; padding:.75rem 1.1rem; margin-bottom:1rem;
    box-shadow:0 2px 8px rgba(0,0,0,.05);
}
.wh-dot { width:9px; height:9px; border-radius:50%;
          background:#10b981; flex-shrink:0;
          box-shadow:0 0 0 3px rgba(16,185,129,.2), 0 0 0 6px rgba(16,185,129,.08);
          animation:pulse 2s infinite; }
.wh-ll { font-size:.74rem; font-weight:600; color:#64748b; }
.wh-lv { font-size:.84rem; font-weight:700; color:#0f172a; }

/* ━━━━━━━━━━━━━━━━━ DIVIDER ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */
.div-line { border:none; border-top:1px solid rgba(99,102,241,.1); margin:2rem 0 !important; }

/* ━━━━━━━━━━━━━━━━━ STREAMLIT OVERRIDES ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */

/* Primary action buttons */
div.stButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: #fff !important; border: none !important;
    border-radius: 12px !important; font-weight: 700 !important;
    font-size: .9rem !important; padding: .65rem 2rem !important;
    box-shadow: 0 4px 16px rgba(99,102,241,.35) !important;
    transition: all .25s !important; letter-spacing: .01em !important;
}
div.stButton > button:hover {
    transform: translateY(-2px) scale(1.01) !important;
    box-shadow: 0 8px 24px rgba(99,102,241,.45) !important;
    opacity: .92 !important;
}
div.stButton > button:disabled {
    background: rgba(241,245,249,.8) !important;
    color: #cbd5e1 !important; border: 1px solid #e2e8f0 !important;
    box-shadow: none !important; transform: none !important;
}

/* Download buttons */
div.stDownloadButton > button {
    background: rgba(99,102,241,.1) !important;
    border: 1px solid rgba(99,102,241,.25) !important;
    color: #4338ca !important; border-radius: 12px !important;
    font-weight: 700 !important; transition: all .22s !important;
}
div.stDownloadButton > button:hover {
    background: rgba(99,102,241,.18) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 14px rgba(99,102,241,.2) !important;
}

/* Metrics */
[data-testid="stMetricValue"] {
    color: #0f172a !important; font-size: 1.5rem !important;
    font-weight: 800 !important;
}
[data-testid="stMetricLabel"] {
    color: #64748b !important; font-size: .73rem !important;
    font-weight: 600 !important; text-transform: uppercase; letter-spacing: .06em;
}

/* DataFrames */
[data-testid="stDataFrame"] {
    border-radius: 12px !important; overflow: hidden;
    border: 1px solid rgba(99,102,241,.12) !important;
    box-shadow: 0 2px 8px rgba(0,0,0,.05) !important;
}

/* Expanders */
.stExpander {
    background: rgba(255,255,255,.62) !important;
    backdrop-filter: blur(10px) !important;
    border: 1px solid rgba(255,255,255,.45) !important;
    border-radius: 14px !important;
    box-shadow: 0 2px 8px rgba(0,0,0,.05) !important;
}
.stExpander summary { color: #475569 !important; font-weight: 600 !important; }
.stExpander summary:hover { color: #4f46e5 !important; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: .3rem; background: transparent !important;
    border-bottom: 1px solid rgba(99,102,241,.15) !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: #64748b !important;
    border-radius: 10px 10px 0 0 !important;
    font-weight: 600 !important; font-size: .82rem !important;
    padding: .5rem 1.1rem !important; transition: all .2s !important;
}
.stTabs [data-baseweb="tab"]:hover { color: #4f46e5 !important; }
.stTabs [aria-selected="true"] {
    background: rgba(99,102,241,.1) !important;
    color: #4338ca !important;
    border-bottom: 2.5px solid #6366f1 !important;
}

/* Select, Slider labels */
div[data-testid="stSelectbox"] label {
    color: #475569 !important; font-size: .82rem !important;
    font-weight: 600 !important;
}
div[data-testid="stSlider"] label {
    color: #475569 !important; font-size: .82rem !important;
    font-weight: 600 !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: rgba(255,255,255,.65) !important;
    border: 2px dashed rgba(99,102,241,.35) !important;
    border-radius: 16px !important;
    transition: border-color .25s, background .25s !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: #6366f1 !important;
    background: rgba(99,102,241,.06) !important;
    box-shadow: 0 0 0 4px rgba(99,102,241,.1) !important;
}
[data-testid="stFileUploader"] label { color: #475569 !important; }

/* Progress bar */
[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, #6366f1, #8b5cf6) !important;
    border-radius: 999px !important;
    box-shadow: 0 0 8px rgba(99,102,241,.4) !important;
}

/* Selectbox interior */
[data-baseweb="select"] {
    background: rgba(255,255,255,.7) !important;
    border-radius: 10px !important;
    border: 1px solid rgba(99,102,241,.18) !important;
}

/* Text area */
textarea {
    background: rgba(255,255,255,.8) !important;
    color: #374151 !important;
    border: 1px solid rgba(99,102,241,.18) !important;
    border-radius: 10px !important;
}

/* HR */
hr { border-top: 1px solid rgba(99,102,241,.1) !important; margin: 2rem 0 !important; }
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────────────
# SESSION STATE
# ──────────────────────────────────────────────────────────────────────────────
_D = {"raw_df": None, "results": None, "processed_df": None,
      "file_name": "", "step": 1, "latest_wh_table": "etl_results"}
for _k, _v in _D.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v

# ──────────────────────────────────────────────────────────────────────────────
# HERO
# ──────────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-badge">⚡ ML-POWERED &nbsp;·&nbsp; INTELLIGENT ETL</div>
  <div class="hero-title">Intelligent ETL Automation System</div>
  <p class="hero-sub">
    <b>Clean</b> &nbsp;•&nbsp; <b>Transform</b> &nbsp;•&nbsp;
    <b>Analyze</b> &nbsp;•&nbsp; <b>Store</b> — Fully Automated
  </p>
</div>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────────────
# STEP TIMELINE — HTML visual + Streamlit clickable buttons
# ──────────────────────────────────────────────────────────────────────────────
_cur   = st.session_state.step
_STEPS = [(1,"Upload"), (2,"Process"), (3,"Results"), (4,"Download")]

def _stepper_html(cur):
    h = '<div class="stepper">'
    for i, (n, lbl) in enumerate(_STEPS):
        cc = "done" if cur > n else ("active" if cur == n else "pending")
        ic = "✓" if cur > n else str(n)
        h += f'<div class="st-node"><div class="st-circle {cc}">{ic}</div><span class="st-label {cc}">{lbl}</span></div>'
        if i < 3:
            lc = "done" if cur > n else "pending"
            h += f'<div class="st-line {lc}"></div>'
    h += '</div>'
    return h

st.markdown(_stepper_html(_cur), unsafe_allow_html=True)

# ── Hidden back-nav buttons (display:none via CSS — purely for Streamlit click logic)
st.markdown('<div style="height:0;overflow:hidden;position:absolute;">', unsafe_allow_html=True)
_nb = st.columns([2,.1,2,.1,2,.1,2])
_cm = {1:0, 2:2, 3:4, 4:6}
for _si in [1,3,5]:
    _nb[_si].markdown(" ")
for _sn, _sl in _STEPS:
    with _nb[_cm[_sn]]:
        if _cur > _sn:
            st.markdown('<div class="nav-done">', unsafe_allow_html=True)
            if st.button(f"↩ {_sl}", key=f"nav_{_sn}", use_container_width=True):
                st.session_state.step = _sn; st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
        elif _cur == _sn:
            st.markdown('<div class="nav-active">', unsafe_allow_html=True)
            st.button(_sl, key=f"nav_{_sn}", use_container_width=True, disabled=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="nav-pending">', unsafe_allow_html=True)
            st.button(_sl, key=f"nav_{_sn}", use_container_width=True, disabled=True)
            st.markdown('</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<hr class="div-line">', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# STEP 1 — UPLOAD
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="s-eye">Step 01</div>', unsafe_allow_html=True)
st.markdown('<div class="s-h">📤 Upload Dataset</div>', unsafe_allow_html=True)
st.markdown("""
<div class="fmt-row">
  <span class="fmt-b">📄 CSV</span>
  <span class="fmt-b">📊 Excel .xlsx</span>
  <span class="fmt-b">🗂 JSON</span>
</div>""", unsafe_allow_html=True)

uploaded_file = st.file_uploader(
    "Drag & drop your file here, or click to browse",
    type=["csv","xlsx","json"], label_visibility="visible"
)

if uploaded_file:
    try:
        if uploaded_file.name.endswith(".csv"):   df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith(".xlsx"): df = pd.read_excel(uploaded_file)
        else:                                       df = pd.read_json(uploaded_file)

        st.session_state.raw_df    = df
        st.session_state.file_name = uploaded_file.name
        if st.session_state.step < 2:
            st.session_state.step = 2; st.rerun()

        miss = int(df.isna().sum().sum())
        dups = int(df.duplicated().sum())
        st.markdown(f'<div class="bn-s">✅ <b>{uploaded_file.name}</b> loaded — {df.shape[0]:,} rows × {df.shape[1]} columns</div>',
                    unsafe_allow_html=True)
        _c1,_c2,_c3,_c4,_c5 = st.columns(5)
        _c1.metric("Rows",        f"{df.shape[0]:,}")
        _c2.metric("Columns",     df.shape[1])
        _c3.metric("Missing",     miss)
        _c4.metric("Duplicates",  dups)
        _c5.metric("Memory MB",   f"{df.memory_usage(deep=True).sum()/1024/1024:.1f}")

        st.markdown("**Preview — first 5 rows**")
        st.dataframe(df.head(), use_container_width=True)

        with st.expander("📋 Column Details"):
            _inf = pd.DataFrame({"Type":df.dtypes.astype(str),"Non-Null":df.notna().sum(),
                                 "Nulls":df.isna().sum(),"Null %":(df.isna().sum()/len(df)*100).round(2),
                                 "Unique":df.nunique()})
            st.dataframe(_inf, use_container_width=True)
        with st.expander("📈 Statistics"):
            st.dataframe(df.describe().round(3), use_container_width=True)

    except Exception as e:
        st.markdown(f'<div class="bn-e">❌ {e}</div>', unsafe_allow_html=True)

elif st.session_state.raw_df is None:
    st.markdown("""<div class="bn-i">ℹ️ Upload a CSV, Excel, or JSON file to begin.
    The pipeline handles <b>ML imputation</b>, <b>anomaly detection</b>,
    <b>quality scoring</b>, and <b>warehouse loading</b> — fully automated.</div>""",
    unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# STEP 2 — CONFIGURE & RUN
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.step >= 2 and st.session_state.raw_df is not None:
    st.markdown('<hr class="div-line">', unsafe_allow_html=True)
    st.markdown('<div class="s-eye">Step 02</div>', unsafe_allow_html=True)
    st.markdown('<div class="s-h">⚙️ Configure Pipeline</div>', unsafe_allow_html=True)
    st.markdown('<div class="s-sub">Select ML strategies — the pipeline runs end-to-end automatically.</div>',
                unsafe_allow_html=True)

    _a,_b,_c = st.columns(3)
    with _a:
        imputation_method = st.selectbox("Missing Value Imputation",
            ["knn","iterative","simple"], help="KNN & Iterative use ML. Simple uses mean/median.")
    with _b:
        outlier_method    = st.selectbox("Anomaly Detection",
            ["isolation_forest","iqr","zscore"], help="Isolation Forest is best for high-dim data.")
    with _c:
        normalize_method  = st.selectbox("Normalization",
            ["auto","standard","robust","minmax"], help="Applied internally; output is inverse-transformed.")

    st.markdown("""<div class="bn-i" style="font-size:.81rem">
    <b>Auto-pipeline:</b> Extract → Profile → Clean → ML Impute →
    Anomaly Detection → Normalize → Quality Score → Load to Warehouse</div>""",
    unsafe_allow_html=True)

    st.write("")
    if st.button("▶  Run ETL Pipeline", use_container_width=True):
        _pb = st.progress(0, text="Initializing pipeline…")
        _ms = st.empty()
        try:
            _tmp = "temp_etl_input.csv"
            st.session_state.raw_df.to_csv(_tmp, index=False)
            _pb.progress(10, text="📥 Extracting data…")

            pipeline = IntelligentETLPipeline("config/config.yaml")
            pipeline.config.set("missing_values.method",    imputation_method)
            pipeline.config.set("outlier_detection.method", outlier_method)
            pipeline.config.set("normalization.method",     normalize_method)
            _disc = pipeline.config.get("discrete_data.columns", {})
            pipeline.missing_handler  = MissingValueHandler(
                method=imputation_method,
                knn_neighbors=pipeline.config.get("missing_values.knn_neighbors",5),
                discrete_columns=_disc)
            pipeline.normalizer       = DataNormalizer(method=normalize_method)
            pipeline.outlier_detector = OutlierDetector(
                method=outlier_method,
                contamination=pipeline.config.get("outlier_detection.contamination",0.05))

            _pb.progress(35, text="🔬 Running ML imputation & anomaly detection…")
            _result = pipeline.run(input_path=_tmp, output_path="data/processed/",
                                   warehouse_table="etl_results")
            _pb.progress(100, text="✅ Complete!")

            if _result.get("status") == "completed":
                st.session_state.results         = _result
                st.session_state.processed_df    = _result.get("processed_data")
                st.session_state.latest_wh_table = "etl_results"
                st.session_state.pop("wh_sel", None)
                _ms.markdown('<div class="bn-s">🎉 Pipeline completed! Loading results…</div>',
                             unsafe_allow_html=True)
                if os.path.exists(_tmp): os.remove(_tmp)
                time.sleep(0.7)
                st.session_state.step = 3; st.rerun()
            else:
                _ms.markdown(f'<div class="bn-e">❌ {_result.get("error")}</div>',
                             unsafe_allow_html=True)
        except Exception as _e:
            _pb.progress(100)
            st.markdown(f'<div class="bn-e">❌ {_e}</div>', unsafe_allow_html=True)
            with st.expander("Full traceback"):
                st.code(traceback.format_exc())


# ══════════════════════════════════════════════════════════════════════════════
# STEP 3 — RESULTS
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.step >= 3 and st.session_state.results is not None:
    st.markdown('<hr class="div-line">', unsafe_allow_html=True)
    st.markdown('<div class="s-eye">Step 03</div>', unsafe_allow_html=True)
    st.markdown('<div class="s-h">📊 Results Dashboard</div>', unsafe_allow_html=True)

    _res  = st.session_state.results
    _pdf  = st.session_state.processed_df
    _rdf  = st.session_state.raw_df
    _stps = _res.get("steps", {})

    _qs   = _stps.get("quality",{}).get("quality_metrics",{}).get("overall",0)
    _mfix = _stps.get("imputation",{}).get("total_missing_cells",0)
    _nout = _stps.get("outliers",{}).get("total_outliers",0)
    _opct = _stps.get("outliers",{}).get("outlier_percentage",0)
    _tt   = _res.get("total_time_seconds",0)
    _ors  = len(_pdf) if _pdf is not None else 0
    _qc   = "g" if _qs>=85 else ("a" if _qs>=70 else "r")

    st.markdown(f"""
    <div class="kpi-row">
      <div class="kpi {_qc}"><div class="kv">{_qs:.1f}%</div><div class="kl">Quality Score</div></div>
      <div class="kpi"><div class="kv">{len(_rdf):,}</div><div class="kl">Input Rows</div></div>
      <div class="kpi"><div class="kv">{_ors:,}</div><div class="kl">Output Rows</div></div>
      <div class="kpi g"><div class="kv">{_mfix}</div><div class="kl">Cells Fixed</div></div>
      <div class="kpi {'r' if _nout>0 else ''}"><div class="kv">{_nout}</div><div class="kl">Anomalies</div></div>
      <div class="kpi"><div class="kv">{_tt:.1f}s</div><div class="kl">Runtime</div></div>
    </div>""", unsafe_allow_html=True)

    if _ors == len(_rdf):
        st.markdown('<div class="bn-s">✅ Row integrity confirmed — output matches input row count.</div>',
                    unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="bn-w">⚠️ {len(_rdf)-_ors} rows removed (duplicates / high-null).</div>',
                    unsafe_allow_html=True)

    _t1,_t2,_t3,_t4 = st.tabs(["🔄 Pipeline Summary","🏆 Quality","⚠️ Anomalies","📋 Preview"])

    # Tab 1 — Pipeline Summary
    with _t1:
        def _dur(k):
            d = _stps.get(k,{}).get("duration_s")
            return f"{d:.3f}s" if isinstance(d,(int,float)) else "—"
        _ri  = _stps.get("extraction",{}).get("rows","—")
        _ci  = _stps.get("extraction",{}).get("columns","—")
        _dr  = _stps.get("cleaning",{}).get("operations_performed",{}).get("duplicates_removed","—")
        _ic  = _stps.get("imputation",{}).get("total_missing_cells","—")
        _icl = _stps.get("imputation",{}).get("columns_imputed","—")
        _nc  = _stps.get("normalization",{}).get("columns_normalized","—")
        _nm  = _stps.get("normalization",{}).get("method","—")
        _qo  = _stps.get("quality",{}).get("quality_metrics",{}).get("overall","—")
        _wrl = _stps.get("warehouse_loading",{}).get("rows_loaded","—")
        _rows= [
            ("01","📥","Extraction",  _dur("extraction"), f"{_ri:,}r × {_ci}c" if isinstance(_ri,int) else "—"),
            ("02","🔬","Profiling",   _dur("profiling"),  "Schema & distribution analysed"),
            ("03","🧹","Cleaning",    _dur("cleaning"),   f"{_dr} duplicates removed"),
            ("04","🔧","Imputation",  _dur("imputation"), f"{_ic} cells across {_icl} columns"),
            ("05","🎯","Anomaly Det.",_dur("outliers"),   f"{_nout} flagged ({_opct:.1f}%)"),
            ("06","📏","Normalize",   "internal",          f"{_nc} cols ({_nm}) — inverse-transformed"),
            ("07","🏆","Quality",     "—",                 f"Score: {_qo:.1f}%" if isinstance(_qo,float) else "—"),
            ("08","💾","Warehouse",   "—",                 f"{_wrl} rows → SQLite"),
        ]
        _h = '<table class="ptable"><tr><th>#</th><th>Step</th><th>Duration</th><th>Detail</th></tr>'
        for _n,_ico,_nm2,_d,_det in _rows:
            _h += f'<tr><td style="color:#94a3b8;font-size:.74rem">{_n}</td><td>{_ico} <b>{_nm2}</b></td><td><span class="bok">✓ {_d}</span></td><td style="color:#64748b;font-size:.8rem">{_det}</td></tr>'
        _h += "</table>"
        st.markdown(_h, unsafe_allow_html=True)

    # Tab 2 — Quality
    with _t2:
        _mets = _stps.get("quality",{}).get("quality_metrics",{})
        def _qt(lbl, val, desc, ic):
            p = float(val) if isinstance(val,(int,float)) else 0
            c = "qg" if p>=85 else ("qa" if p>=70 else "qr")
            return f"""<div class="qt {c}">
              <div class="ql">{ic} {lbl}</div>
              <div class="qv">{p:.1f}%</div>
              <div class="qtrack"><div class="qfill" style="width:{min(p,100):.1f}%"></div></div>
              <div class="qdesc">{desc}</div>
            </div>"""
        _qa,_qb = st.columns(2)
        with _qa:
            st.markdown(_qt("Completeness",_mets.get("completeness",0),"% non-null cells","✅"), unsafe_allow_html=True)
            st.write("")
            st.markdown(_qt("Validity",_mets.get("validity",0),"Values in expected format","🔍"), unsafe_allow_html=True)
        with _qb:
            st.markdown(_qt("Consistency",_mets.get("consistency",0),"No conflicting values","🔄"), unsafe_allow_html=True)
            st.write("")
            st.markdown(_qt("Uniqueness",_mets.get("uniqueness",0),"Non-duplicate records","🔑"), unsafe_allow_html=True)
        st.write("")
        _ov = _mets.get("overall",0)
        _oc = "qg" if _ov>=85 else ("qa" if _ov>=70 else "qr")
        st.markdown(f"""<div class="qt {_oc}" style="text-align:center;padding:1.6rem">
          <div class="ql" style="font-size:.85rem;justify-content:center">📊 Overall Data Quality</div>
          <div class="qv" style="font-size:3rem;margin:.4rem 0">{_ov:.1f}%</div>
          <div class="qtrack" style="max-width:260px;margin:0 auto">
            <div class="qfill" style="width:{min(_ov,100):.1f}%"></div>
          </div>
        </div>""", unsafe_allow_html=True)
        if _pdf is not None:
            st.write("")
            with st.expander("📋 Per-Column Report"):
                _cr = pd.DataFrame({"Type":_pdf.dtypes.astype(str),"Non-Null":_pdf.notna().sum(),
                                    "Null %":(_pdf.isna().sum()/len(_pdf)*100).round(2),"Unique":_pdf.nunique()})
                st.dataframe(_cr, use_container_width=True)

    # Tab 3 — Anomalies
    with _t3:
        _oi   = _stps.get("outliers",{})
        _mu   = _oi.get("method","Unknown")
        _to   = _oi.get("total_outliers",0)
        _op   = _oi.get("outlier_percentage",0)
        _asmp = _oi.get("anomaly_sample",[])
        _aa,_ab,_ac = st.columns(3)
        _aa.metric("Method",  _mu.replace("_"," ").title())
        _ab.metric("Flagged", _to)
        _ac.metric("Rate",    f"{_op:.2f}%")
        if _to == 0:
            st.markdown('<div class="bn-s">✅ No anomalies — dataset appears clean.</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="bn-w">⚠️ <b>{_to}</b> anomalous rows flagged via <b>{_mu.replace("_"," ").title()}</b>. Marked but not removed.</div>',
                        unsafe_allow_html=True)
            if _asmp:
                try: st.dataframe(pd.DataFrame(_asmp), use_container_width=True)
                except: pass
        with st.expander("ℹ️ Method Reference"):
            st.markdown("""
| Method | Use Case | How It Works |
|---|---|---|
| **Isolation Forest** | Complex multi-dim | Fewer splits → anomalies isolated faster |
| **IQR** | Numeric outliers | Flags values outside Q1−1.5×IQR ↔ Q3+1.5×IQR |
| **Z-Score** | Normal distributions | Flags values > 3 std devs from mean |""")

    # Tab 4 — Data Preview
    with _t4:
        if _pdf is not None:
            st.markdown("**Cleaned Dataset (first 10 rows)**")
            st.dataframe(_pdf.head(10), use_container_width=True)
            st.markdown("**Summary Statistics**")
            st.dataframe(_pdf.describe().round(3), use_container_width=True)
            with st.expander("🔍 Before vs After"):
                _ba,_bb = st.columns(2)
                with _ba:
                    st.markdown("**🔴 Original**")
                    st.dataframe(_rdf.head(), use_container_width=True)
                with _bb:
                    st.markdown("**🟢 Cleaned**")
                    st.dataframe(_pdf.head(), use_container_width=True)

    with st.expander("📄 ETL Log"):
        _lp = "logs/etl.log"
        if os.path.exists(_lp):
            with open(_lp) as _f:
                st.text_area("", "".join(_f.readlines()[-100:]), height=250, disabled=True)
        else:
            st.info("No log file found.")

    st.markdown('<hr class="div-line">', unsafe_allow_html=True)
    if st.button("Continue to Download →", use_container_width=True):
        st.session_state.step = 4; st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# STEP 4 — DOWNLOAD
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.step >= 4 and st.session_state.processed_df is not None:
    st.markdown('<hr class="div-line">', unsafe_allow_html=True)
    st.markdown('<div class="s-eye">Step 04</div>', unsafe_allow_html=True)
    st.markdown('<div class="s-h">💾 Download Cleaned Dataset</div>', unsafe_allow_html=True)
    st.markdown('<div class="s-sub">Cleaned · Imputed · Quality-validated · Ready to use.</div>',
                unsafe_allow_html=True)

    _pdf2 = st.session_state.processed_df
    _ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
    _d1,_d2,_d3 = st.columns(3)
    with _d1:
        st.download_button("📥 Download CSV",
            _pdf2.to_csv(index=False).encode(), f"cleaned_{_ts}.csv","text/csv",
            use_container_width=True)
    with _d2:
        _xb = BytesIO(); _pdf2.to_excel(_xb, index=False, engine="openpyxl")
        st.download_button("📥 Download Excel", _xb.getvalue(), f"cleaned_{_ts}.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True)
    with _d3:
        st.download_button("📥 Download JSON",
            _pdf2.to_json(orient="records", indent=2), f"cleaned_{_ts}.json","application/json",
            use_container_width=True)

    st.markdown('<hr class="div-line">', unsafe_allow_html=True)
    _ns = st.slider("Preview rows", 5, min(500, len(_pdf2)), 20)
    st.dataframe(_pdf2.head(_ns), use_container_width=True)
    st.markdown('<hr class="div-line">', unsafe_allow_html=True)
    if st.button("🔄 Start Over", use_container_width=True):
        for _k in ["raw_df","results","processed_df","file_name"]:
            st.session_state[_k] = None
        st.session_state.step = 1; st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# WAREHOUSE VIEWER
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<hr class="div-line">', unsafe_allow_html=True)
st.markdown('<div class="s-eye">Data Warehouse</div>', unsafe_allow_html=True)
st.markdown('<div class="s-h">🗄️ Warehouse Viewer</div>', unsafe_allow_html=True)
st.markdown('<div class="s-sub">Live view of your SQLite warehouse — every pipeline run is stored here.</div>',
            unsafe_allow_html=True)

_wdb = "warehouse/warehouse.db"
if not os.path.exists(_wdb):
    st.markdown('<div class="bn-i">ℹ️ No warehouse yet. Run the pipeline once to create it.</div>',
                unsafe_allow_html=True)
else:
    try:
        _cx = sqlite3.connect(_wdb)
        _tbls = [r[0] for r in _cx.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()]

        if not _tbls:
            st.markdown('<div class="bn-i">Warehouse found but no tables yet.</div>',
                        unsafe_allow_html=True)
        else:
            _sz = os.path.getsize(_wdb)/1024/1024
            st.markdown(f"""
            <div class="wh-bar">
              <div class="wh-dot"></div>
              <div>
                <div class="wh-ll">SQLite · Connected</div>
                <div class="wh-lv">warehouse/warehouse.db &nbsp;·&nbsp; {len(_tbls)} table(s) &nbsp;·&nbsp; {_sz:.2f} MB</div>
              </div>
            </div>""", unsafe_allow_html=True)

            _latest = st.session_state.get("latest_wh_table","etl_results")
            _didx = _tbls.index(_latest) if _latest in _tbls else (
                _tbls.index(next((t for t in _tbls if "etl_result" in t.lower()),_tbls[-1])))
            _tbl = st.selectbox("Select table", _tbls, index=_didx, key="wh_sel",
                                help="Auto-selects the most recent pipeline output")

            if _tbl:
                _rc  = _cx.execute(f"SELECT COUNT(*) FROM [{_tbl}]").fetchone()[0]
                _ci2 = _cx.execute(f"PRAGMA table_info([{_tbl}])").fetchall()
                _cn  = [x[1] for x in _ci2]; _ct = {x[1]:x[2] for x in _ci2}
                _w1,_w2,_w3 = st.columns(3)
                _w1.metric("Table",   _tbl)
                _w2.metric("Rows",    f"{_rc:,}")
                _w3.metric("Columns", len(_cn))
                _nr = st.slider("Rows to display", 5, min(1000,max(_rc,5)),
                                min(50,max(_rc,5)), step=5, key="wh_nr")
                with st.expander("🔍 Filter Columns"):
                    _sc = st.multiselect("Show:", _cn, default=_cn, key="wh_cols")
                    if not _sc: _sc = _cn
                _csql = ", ".join(f'"{c}"' for c in _sc)
                _df   = pd.read_sql(f'SELECT {_csql} FROM [{_tbl}] LIMIT {_nr}', _cx)
                st.dataframe(_df, use_container_width=True)
                st.download_button(f"📥 Download '{_tbl}' as CSV",
                    _df.to_csv(index=False).encode(), f"{_tbl}.csv","text/csv",
                    key=f"wh_dl_{_tbl}", use_container_width=True)
                with st.expander("📋 Column Schema"):
                    st.dataframe(pd.DataFrame([{"Column":k,"Type":v} for k,v in _ct.items()]),
                                 use_container_width=True)
        _cx.close()
    except Exception as _ex:
        st.markdown(f'<div class="bn-e">❌ Warehouse error: {_ex}</div>', unsafe_allow_html=True)
