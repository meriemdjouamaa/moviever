import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="Moviever Box",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Brand colours: #59C9A5 mint | #922d50 berry | #501537 crimson ─────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Crimson+Text:ital,wght@0,400;0,600;1,400&display=swap');

    :root {
        --mint:    #59C9A5;
        --berry:   #922d50;
        --crimson: #501537;
        --cream:   #FAF6F0;
        --dark:    #1a0a0f;
    }

    /* Latha is a system font on Windows; fall back to Georgia for Mac/Linux */
    .latha { font-family: Latha, Georgia, serif; }

    .stApp {
        background-color: var(--cream);
        font-family: Cambria, Georgia, serif;
    }
    [data-testid="stSidebar"] {
        background-color: var(--crimson) !important;
    }
    [data-testid="stSidebar"] * { color: #FAF6F0 !important; }
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stMarkdown { color: #FAF6F0 !important; }

    h1, h2, h3 {
        font-family: Latha, Georgia, serif !important;
        color: var(--crimson) !important;
    }

    .accent-bar {
        height: 4px;
        background: linear-gradient(90deg, var(--mint), var(--berry));
        border-radius: 2px;
        margin: 0.4rem 0 1.4rem 0;
    }

    .hero-title {
        font-family: Latha, Georgia, serif;
        font-size: 3.2rem;
        font-weight: bold;
        color: var(--crimson);
        line-height: 1.1;
        margin: 0;
    }
    .hero-sub {
        font-family: Cambria, Georgia, serif;
        font-size: 1.2rem;
        font-style: italic;
        color: var(--berry);
        margin-top: 0.4rem;
    }

    .card {
        background: white;
        border-left: 4px solid var(--mint);
        border-radius: 6px;
        padding: 1.1rem 1.3rem;
        margin-bottom: 0.8rem;
        box-shadow: 0 2px 8px rgba(80,21,55,0.07);
        font-family: Cambria, Georgia, serif;
    }
    .card h4 {
        font-family: Latha, Georgia, serif;
        color: var(--crimson);
        margin: 0 0 0.3rem 0;
        font-size: 1rem;
    }
    .card p { margin: 0; color: #444; font-size: 0.95rem; line-height: 1.55; }

    .seg-card {
        background: white;
        border-left: 4px solid var(--berry);
        border-radius: 6px;
        padding: 1.1rem 1.3rem;
        margin-bottom: 0.8rem;
        box-shadow: 0 2px 8px rgba(80,21,55,0.07);
        font-family: Cambria, Georgia, serif;
        height: 100%;
    }
    .seg-card h4 {
        font-family: Latha, Georgia, serif;
        color: var(--berry);
        margin: 0 0 0.3rem 0;
        font-size: 1rem;
    }
    .seg-card p { margin: 0; color: #444; font-size: 0.95rem; line-height: 1.55; }


    html, body, [class*="css"] {
    font-size: 18px !important;
}
.hero-title {
    font-size: 4.5rem !important;
}
.hero-sub {
    font-size: 1.4rem !important;
}
.info-card p, .seg-card p, .body-text {
    font-size: 1.1rem !important;
    line-height: 1.8 !important;
}
</style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    logo_path = Path(__file__).parent / "moviever_logo.png"
    if logo_path.exists():
        st.image(str(logo_path), width=140)
    st.markdown("---")
    st.markdown("**Moviever Box**")
    st.markdown("A data-driven physical rental experience.")
    st.markdown("---")
    st.caption("Proof of Concept Demo 2026")

# ── Hero ──────────────────────────────────────────────────────────────────────
logo_col, title_col = st.columns([1, 3])
with logo_col:
    logo_path = Path(__file__).parent / "moviever_logo.png"
    if logo_path.exists():
        st.image(str(logo_path), width=220)
with title_col:
    st.markdown("<div class='hero-title'>Moviever Box</div>", unsafe_allow_html=True)
    st.markdown("<div class='hero-sub'>A data-driven physical rental experience.</div>", unsafe_allow_html=True)

st.markdown("<div class='accent-bar'></div>", unsafe_allow_html=True)

# ── Intro ─────────────────────────────────────────────────────────────────────
left, right = st.columns([2, 1])
with left:
    st.markdown("""
    <div style='font-family:Cambria,Georgia,serif;font-size:1.1rem;color:#333;line-height:1.75;'>
    <p>Streaming gave us infinite choice and killed the joy of discovery.
    No ritual. No anticipation. No curation. Just a scroll that never ends.</p>
    <p><strong>Moviever Box</strong> is the answer. Every month, a curated box arrives at your door:
    a data-picked DVD, branded popcorn, a paired drink, and a prepaid return envelope.
    Chosen by our algorithm. Matched to your taste. Never sent twice.</p>
    <p>This app is our Proof of Concept, showing how live movie data, a recommendation
    algorithm, and a simple interface can power a completely new kind of rental experience.</p>
    </div>
    """, unsafe_allow_html=True)

with right:
    st.metric("Monthly price", "20 GBP")
    st.metric("Films in pipeline", "4,800+")
    st.metric("Quality threshold", "7.0 / 10")

# ── How it works ──────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("<h2>How it works</h2>", unsafe_allow_html=True)
st.markdown("<div class='accent-bar'></div>", unsafe_allow_html=True)

steps = [
    ("01  Tell us your taste",
     "Fill in a quick profile: favourite genres, decades, age rating preferences, and snack needs. Takes 60 seconds."),
    ("02  Algorithm picks your film",
     "We filter thousands of films by genre, a 7.0+ rating, and 500+ votes. We then score by ROI to keep costs low."),
    ("03  Your box is assembled",
     "DVD plus branded popcorn plus paired drink plus prepaid return envelope. Shipped to your door."),
    ("04  Watch, return, repeat",
     "Post the DVD back in the prepaid envelope. Next month's box ships as soon as we receive it."),
]

cols = st.columns(4)
for col, (title, desc) in zip(cols, steps):
    with col:
        st.markdown(f"<div class='card'><h4>{title}</h4><p>{desc}</p></div>", unsafe_allow_html=True)

# ── Customer segments ─────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("<h2>Who this is for</h2>", unsafe_allow_html=True)
st.markdown("<div class='accent-bar'></div>", unsafe_allow_html=True)

sc1, sc2, sc3 = st.columns(3)
segs = [
    ("The Curators",
     "Film archivists and collectors hunting rare, niche, or lost-to-time titles. Our algorithm surfaces hidden gems with high ratings and low vote counts."),
    ("The Nostalgists",
     "Customers who miss the video shop experience. Pre-2000 films rate just as well as modern releases. Our data proves the classics hold up."),
    ("The Collectionists",
     "Younger audiences who love the vinyl-era aesthetic. Boxes can be extended to include collectibles, signed prints, or limited-run extras."),
]
for col, (title, desc) in zip([sc1, sc2, sc3], segs):
    with col:
        st.markdown(f"<div class='seg-card'><h4>{title}</h4><p>{desc}</p></div>", unsafe_allow_html=True)

# ── Pipeline diagram ──────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("<h2>Data Pipeline</h2>", unsafe_allow_html=True)
st.markdown("<div class='accent-bar'></div>", unsafe_allow_html=True)
st.markdown("""
<div style='font-family:Cambria,Georgia,serif;font-size:1rem;color:#444;line-height:1.65;margin-bottom:1rem;'>
Our Prefect pipeline runs hourly, pulling fresh data from the TMDB API and cleaning it into
the dataset that powers the box recommendation algorithm.
</div>
""", unsafe_allow_html=True)

diag_path = Path(__file__).parent / "pipeline_diagram.png"
if diag_path.exists():
    diag_col, _ = st.columns([2, 1])
    with diag_col:
        st.image(str(diag_path), use_container_width=True)

st.markdown("<br><p style='text-align:center;color:#aaa;font-size:0.82rem;font-family:Cambria,serif;'>Moviever Box  Proof of Concept  2026</p>", unsafe_allow_html=True)