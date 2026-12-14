"""Shared academic styling and author details for the whole app."""
import streamlit as st

AUTHOR = "Dr. V. Parthiban"
EMAIL = "parthiban.v@vit.ac.in"
DEPARTMENT = "Department of Mathematics"
INSTITUTE = "Vellore Institute of Technology, Chennai"

FONTS = ("https://fonts.googleapis.com/css2?family=STIX+Two+Text:ital,wght@0,400;0,600;0,700;1,400"
         "&family=Source+Sans+3:wght@400;600&display=swap")
SERIF = "'STIX Two Text', 'Times New Roman', serif"
SANS = "'Source Sans 3', 'Segoe UI', sans-serif"

APP_CSS = f"""
<style>
@import url('{FONTS}');
.stApp p, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp a p {{ font-family: {SERIF}; }}
.stApp button p, .stApp label p {{ font-family: {SANS}; }}
.block-container {{ max-width: 1240px; padding-top: 4.4rem; }}
[data-testid="stSidebar"] {{ border-right: 1px solid #D5D8DE; }}
.running-head {{ display:flex; justify-content:space-between; flex-wrap:wrap; gap:4px 24px;
  font-size:.9rem; color:#5B6475; border-bottom:3px double #7A1F2B; padding-bottom:6px; }}
.running-head span, .paper-title, .lead, .footer, .caption, .side-title, .author {{ font-family:{SERIF}; }}
.stApp h1.paper-title {{ font-size:2.1rem; font-weight:600; text-align:center; margin:1.1rem 0 .2rem; padding:0; }}
.lead {{ max-width:74ch; margin:0 auto .6rem; text-align:center; font-style:italic; color:#3C475C; }}
.caption {{ text-align:center; font-size:.95rem; color:#3C475C; margin:.2rem auto 1.4rem; max-width:80ch; }}
.footer {{ border-top:1px solid #7A1F2B; margin-top:2rem; padding-top:.7rem; text-align:center;
  font-size:.95rem; line-height:1.6; color:#3C475C; }}
.side-title {{ font-size:1.2rem; font-weight:700; line-height:1.3; border-bottom:3px double #7A1F2B; padding-bottom:8px; }}
.author {{ border-top:1px solid #7A1F2B; padding-top:10px; font-size:.9rem; line-height:1.55; }}
.st-key-subnav {{ border-left:2px solid #7A1F2B; margin-left:10px; padding-left:8px; gap:0; }}
</style>
"""

# Restyles the simulation panels, which live in their own iframe.
FRAME_CSS = f"""
<link rel="stylesheet" href="{FONTS}">
<style>
body {{ font-family:{SERIF}; color:#16243D; }}
button, select, label {{ font-family:{SANS}; }}
.toolbar, .stat-card, .status-bar, .graph-container {{ border-radius:2px; box-shadow:none; }}
.toolbar {{ background:transparent; border:0; border-top:1.5px solid #16243D; border-bottom:1px solid #D5D8DE; padding:10px 0; }}
.toolbar button {{ border-radius:2px; border:1px solid #1F3A68; background:#FFF; color:#1F3A68; }}
.toolbar button:hover {{ background:#E8ECF4; color:#1F3A68; }}
.toolbar .btn-play {{ background:#1F3A68; color:#FFF; }}
.toolbar .btn-play:hover {{ background:#16243D; color:#FFF; }}
button:focus-visible, select:focus-visible {{ outline:2px solid #7A1F2B; outline-offset:2px; }}
select {{ border-radius:2px; }}
.stats {{ gap:0; border-bottom:1px solid #16243D; }}
.stat-card {{ background:transparent; border:0; border-right:1px solid #D5D8DE; text-align:center; padding:4px 12px 10px; }}
.stat-card:last-child {{ border-right:0; }}
.stat-label {{ text-transform:none; letter-spacing:0; font-size:14px; font-style:italic; }}
.stat-value {{ font-weight:600; font-variant-numeric:tabular-nums; }}
.canvas-container {{ border-radius:2px; box-shadow:none; border:1px solid #16243D; box-sizing:border-box; }}
.graph-container {{ border:1px solid #16243D; }}
.graph-title {{ font-weight:600; }}
.status-bar {{ background:#F3F4F7; border-left:3px solid #7A1F2B; }}
</style>
<script>
/* Redraw canvas labels once the serif font has loaded. */
window.addEventListener("load", () => document.fonts.ready.then(() => {{
  if (typeof render === "function") render();
}}));
</script>
"""


def show(html: str, height: int) -> None:
    html = html.replace("-apple-system, sans-serif", SERIF)
    html = html.replace("</head>", FRAME_CSS + "</head>", 1)
    st.iframe(html, height=height)


def header(title: str, lead: str) -> None:
    st.html(APP_CSS)
    st.html(f'<div class="running-head"><span>{DEPARTMENT}, {INSTITUTE}</span>'
            f'<span>{AUTHOR} ({EMAIL})</span></div>'
            f'<h1 class="paper-title">{title}</h1><p class="lead">{lead}</p>')


def caption(text: str) -> None:
    st.html(f'<p class="caption">{text}</p>')


def footer() -> None:
    st.html(f'<div class="footer"><strong>{AUTHOR}</strong><br>'
            f'<a href="mailto:{EMAIL}">{EMAIL}</a><br>{DEPARTMENT}<br>{INSTITUTE}</div>')


def sidebar_author() -> None:
    st.sidebar.html(f'<div class="author"><strong>{AUTHOR}</strong><br>'
                    f'<a href="mailto:{EMAIL}">{EMAIL}</a><br>{DEPARTMENT}<br>{INSTITUTE}</div>')
