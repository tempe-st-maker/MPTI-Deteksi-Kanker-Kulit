"""Komponen tampilan (CSS dan potongan HTML). Tidak berisi logika aplikasi."""
import html

import streamlit as st

PRIMARY = "#0E4D64"
PRIMARY_DARK = "#0A3747"
ACCENT = "#1F8A8A"
RISK = "#B42318"
RISK_BG = "#FEF3F2"
SAFE = "#067647"
SAFE_BG = "#ECFDF3"
INK = "#14232B"
MUTED = "#5B6B73"
LINE = "#E3E8EB"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp, .stMarkdown, button, input, textarea, select {{
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif !important;
}}
.stApp {{ background: #F5F7F8; color: {INK}; }}
#MainMenu, footer, header [data-testid="stToolbar"], [data-testid="stDecoration"] {{ visibility: hidden; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1180px; }}

h1, h2, h3 {{ color: {INK}; letter-spacing: -0.02em; }}

/* Sidebar */
section[data-testid="stSidebar"] {{ background: {PRIMARY_DARK}; border-right: none; }}
section[data-testid="stSidebar"] * {{ color: #DCE9EE; }}
section[data-testid="stSidebar"] .stRadio > label {{ display: none; }}
section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] {{ gap: 4px; flex-direction: column; width: 100%; }}
section[data-testid="stSidebar"] [data-testid="stRadioOption"] {{
    padding: 10px 14px; border-radius: 10px; margin: 0; width: 100%; box-sizing: border-box;
    transition: background .15s ease;
}}
section[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover {{ background: rgba(255,255,255,.07); }}
section[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) {{
    background: rgba(255,255,255,.13);
}}
section[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child:not([data-testid]) {{ display: none; }}
section[data-testid="stSidebar"] .stRadio p {{ font-weight: 500; font-size: 0.95rem; }}
section[data-testid="stSidebar"] hr {{ border-color: rgba(255,255,255,.12); }}
section[data-testid="stSidebar"] .stButton button {{
    background: transparent; border: 1px solid rgba(255,255,255,.25); color: #fff; width: 100%;
}}
section[data-testid="stSidebar"] .stButton button:hover {{ background: rgba(255,255,255,.08); border-color: #fff; color:#fff; }}

/* Buttons */
.stButton button, .stFormSubmitButton button {{
    border-radius: 10px; font-weight: 600; padding: 0.55rem 1.2rem; border: 1px solid {LINE};
}}
.stButton button[kind="primary"], .stFormSubmitButton button[kind="primaryFormSubmit"] {{
    background: {PRIMARY}; border-color: {PRIMARY};
}}
.stButton button[kind="primary"]:hover, .stFormSubmitButton button[kind="primaryFormSubmit"]:hover {{
    background: {PRIMARY_DARK}; border-color: {PRIMARY_DARK};
}}

/* Inputs & cards */
.stTextInput input, .stDateInput input {{ border-radius: 10px; }}
[data-testid="stForm"] {{ background: #fff; border: 1px solid {LINE}; border-radius: 16px; padding: 1.6rem 1.6rem 1.2rem; }}
[data-testid="stFileUploaderDropzone"] {{ background: #fff; border: 1.5px dashed #B9C7CD; border-radius: 14px; padding: 1.6rem; }}
[data-testid="stDataFrame"] {{ border: 1px solid {LINE}; border-radius: 12px; overflow: hidden; }}
.stTabs [data-baseweb="tab-list"] {{ gap: 18px; }}
.stTabs [data-baseweb="tab"] {{ font-weight: 600; }}

.card {{ background:#fff; border:1px solid {LINE}; border-radius:16px; padding:1.4rem 1.5rem; }}
.eyebrow {{ font-size:.75rem; font-weight:700; letter-spacing:.12em; text-transform:uppercase; color:{ACCENT}; margin-bottom:.35rem; }}
.page-title {{ font-size:2rem; font-weight:800; color:{INK}; letter-spacing:-0.025em; margin:0 0 .3rem; line-height:1.2; }}
.page-sub {{ color:{MUTED}; font-size:1rem; margin-bottom:1.6rem; max-width:720px; }}

.hero {{
    background: linear-gradient(135deg, {PRIMARY} 0%, {PRIMARY_DARK} 60%, #082A36 100%);
    border-radius: 20px; padding: 2.4rem 2.6rem; color:#fff; position:relative; overflow:hidden;
}}
.hero::after {{
    content:""; position:absolute; right:-80px; top:-80px; width:320px; height:320px; border-radius:50%;
    background: radial-gradient(circle, rgba(79,209,197,.28), transparent 70%);
}}
.hero h1 {{ color:#fff; font-size:2.3rem; font-weight:800; margin:.2rem 0 .7rem; line-height:1.15; }}
.hero p {{ color:#CFE3EA; font-size:1.02rem; max-width:620px; margin:0; }}
.hero .eyebrow {{ color:#7FD6D0; }}
.stats {{ display:flex; gap:2.4rem; margin-top:1.8rem; flex-wrap:wrap; position:relative; z-index:1; }}
.stat b {{ display:block; font-size:1.6rem; font-weight:800; color:#fff; }}
.stat span {{ font-size:.82rem; color:#A9C8D2; }}

.steps {{ display:grid; grid-template-columns:repeat(3,1fr); gap:16px; margin:1.4rem 0; }}
.step {{ background:#fff; border:1px solid {LINE}; border-radius:16px; padding:1.3rem 1.4rem; }}
.step .num {{ width:34px; height:34px; border-radius:10px; background:#E6F2F4; color:{PRIMARY};
             display:flex; align-items:center; justify-content:center; font-weight:800; margin-bottom:.8rem; }}
.step h4 {{ margin:0 0 .3rem; font-size:1rem; color:{INK}; }}
.step p {{ margin:0; font-size:.9rem; color:{MUTED}; }}

.lesions {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(250px,1fr)); gap:12px; }}
.lesion {{ background:#fff; border:1px solid {LINE}; border-radius:14px; padding:1rem 1.1rem; display:flex; gap:12px; align-items:flex-start; }}
.code {{ font-weight:800; font-size:.78rem; letter-spacing:.06em; padding:.35rem .5rem; border-radius:8px;
         background:#EEF3F5; color:{PRIMARY}; min-width:60px; text-align:center; white-space:nowrap; }}
.lesion .name {{ font-weight:600; font-size:.92rem; color:{INK}; line-height:1.3; }}
.badge {{ display:inline-block; font-size:.72rem; font-weight:700; padding:.18rem .55rem; border-radius:999px; margin-top:.4rem; }}
.badge.risk {{ background:{RISK_BG}; color:{RISK}; }}
.badge.safe {{ background:{SAFE_BG}; color:{SAFE}; }}

.note {{ border-left:3px solid {ACCENT}; background:#fff; border-radius:0 12px 12px 0; padding:.9rem 1.1rem;
         color:{MUTED}; font-size:.88rem; border-top:1px solid {LINE}; border-right:1px solid {LINE}; border-bottom:1px solid {LINE}; }}
.note b {{ color:{INK}; }}

.guide {{ list-style:none; padding:0; margin:0; }}
.guide li {{ padding:.55rem 0; border-bottom:1px solid {LINE}; font-size:.9rem; color:{MUTED}; display:flex; gap:10px; }}
.guide li:last-child {{ border-bottom:none; }}
.guide li::before {{ content:""; width:7px; height:7px; border-radius:50%; background:{ACCENT}; margin-top:.45rem; flex:none; }}
.empty {{ border:1.5px dashed #C9D4D9; border-radius:16px; height:100%; min-height:300px; display:flex; align-items:center;
          justify-content:center; color:#8A9AA1; font-size:.92rem; text-align:center; padding:1rem; background:#FBFCFC; }}

.verdict {{ border-radius:16px; padding:1.3rem 1.5rem; margin-bottom:14px; }}
.verdict.risk {{ background:{RISK_BG}; border:1px solid #FECDCA; }}
.verdict.safe {{ background:{SAFE_BG}; border:1px solid #ABEFC6; }}
.verdict .label {{ font-size:.75rem; font-weight:700; letter-spacing:.1em; text-transform:uppercase; }}
.verdict.risk .label, .verdict.risk h3 {{ color:{RISK}; }}
.verdict.safe .label, .verdict.safe h3 {{ color:{SAFE}; }}
.verdict h3 {{ margin:.25rem 0 0; font-size:1.45rem; font-weight:800; }}
.kpis {{ display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-bottom:14px; }}
.kpi {{ background:#fff; border:1px solid {LINE}; border-radius:14px; padding:1rem 1.1rem; }}
.kpi span {{ font-size:.78rem; color:{MUTED}; font-weight:600; }}
.kpi b {{ display:block; font-size:1.15rem; color:{INK}; margin-top:.25rem; line-height:1.3; }}
.kpi.wide {{ grid-column: 1 / -1; }}

.bars {{ background:#fff; border:1px solid {LINE}; border-radius:16px; padding:1.2rem 1.4rem; }}
.bar-row {{ display:grid; grid-template-columns: 220px 1fr 64px; gap:14px; align-items:center; padding:.45rem 0; }}
.bar-row .lbl {{ font-size:.88rem; color:{INK}; font-weight:500; }}
.bar-row .lbl small {{ color:{MUTED}; font-weight:700; margin-right:6px; }}
.track {{ height:10px; background:#EEF2F4; border-radius:999px; overflow:hidden; }}
.fill {{ height:100%; border-radius:999px; background:#9FB7C0; }}
.bar-row.top .fill {{ background:{PRIMARY}; }}
.bar-row.top .lbl {{ font-weight:700; }}
.pct {{ text-align:right; font-variant-numeric: tabular-nums; font-size:.88rem; color:{MUTED}; font-weight:600; }}

.brand {{ display:flex; align-items:center; gap:10px; padding:.3rem 0 1.2rem; }}
.brand .logo {{ width:36px; height:36px; border-radius:10px; background:linear-gradient(135deg,#2BB0A8,#0E4D64);
               display:flex; align-items:center; justify-content:center; }}
.brand b {{ color:#fff !important; font-size:1rem; display:block; line-height:1.2; }}
.brand span {{ color:#8FB3BF !important; font-size:.75rem; }}
.user {{ background:rgba(255,255,255,.06); border-radius:12px; padding:.75rem .9rem; margin-bottom:1rem; display:flex; gap:10px; align-items:center; }}
.avatar {{ width:34px; height:34px; border-radius:50%; background:#2BB0A8; color:#fff !important; font-weight:700;
           display:flex; align-items:center; justify-content:center; text-transform:uppercase; }}
.user small {{ color:#8FB3BF !important; display:block; font-size:.72rem; }}
.navlabel {{ font-size:.7rem; letter-spacing:.12em; text-transform:uppercase; color:#7FA3AF !important; font-weight:700; margin:.4rem 0 .3rem; }}

@media (max-width: 800px) {{
  .steps {{ grid-template-columns:1fr; }}
  .bar-row {{ grid-template-columns: 1fr 60px; }}
  .bar-row .track {{ grid-column: 1 / -1; grid-row: 2; }}
}}
</style>
"""

LOGO_SVG = (
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/>'
    '<circle cx="12" cy="12" r="3.5"/><path d="M12 3v2.5M12 18.5V21M3 12h2.5M18.5 12H21"/></svg>'
)


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def md(s: str):
    st.markdown(s, unsafe_allow_html=True)


def esc(s) -> str:
    return html.escape(str(s))


def page_header(eyebrow: str, title: str, sub: str = ""):
    md(f'<div class="eyebrow">{esc(eyebrow)}</div><div class="page-title">{esc(title)}</div>'
       + (f'<div class="page-sub">{sub}</div>' if sub else ""))


def brand(dark: bool = True):
    md(f'<div class="brand"><div class="logo">{LOGO_SVG}</div>'
       f'<div><b>DermaScan</b><span>Klasifikasi Lesi Kulit</span></div></div>')


def user_box(username: str):
    md(f'<div class="user"><div class="avatar">{esc(username[:1])}</div>'
       f'<div><b>{esc(username)}</b><small>Pengguna</small></div></div>')


def note(text: str):
    md(f'<div class="note">{text}</div>')


def lesion_grid(items):
    cards = "".join(
        f'<div class="lesion"><div class="code">{esc(code.upper())}</div><div>'
        f'<div class="name">{esc(name)}</div>'
        f'<span class="badge {"risk" if risk else "safe"}">{"Berpotensi kanker" if risk else "Jinak"}</span>'
        f'</div></div>'
        for code, name, risk in items
    )
    md(f'<div class="lesions">{cards}</div>')


def verdict(risk: bool):
    if risk:
        md('<div class="verdict risk"><div class="label">Hasil skrining</div>'
           '<h3>Berpotensi Kanker Kulit</h3></div>')
    else:
        md('<div class="verdict safe"><div class="label">Hasil skrining</div>'
           '<h3>Tidak Berpotensi Kanker</h3></div>')


def kpis(items):
    """items: list of (label, value, wide)."""
    md('<div class="kpis">' + "".join(
        f'<div class="kpi{" wide" if wide else ""}"><span>{esc(l)}</span><b>{esc(v)}</b></div>'
        for l, v, wide in items) + "</div>")


def prob_bars(rows):
    """rows: list of (code, name, prob) sorted desc."""
    out = []
    for i, (code, name, p) in enumerate(rows):
        out.append(
            f'<div class="bar-row{" top" if i == 0 else ""}">'
            f'<div class="lbl"><small>{esc(code.upper())}</small>{esc(name)}</div>'
            f'<div class="track"><div class="fill" style="width:{max(p * 100, 0.6):.2f}%"></div></div>'
            f'<div class="pct">{p * 100:.2f}%</div></div>'
        )
    md('<div class="bars">' + "".join(out) + "</div>")
