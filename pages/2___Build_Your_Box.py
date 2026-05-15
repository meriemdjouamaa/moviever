import streamlit as st
import pandas as pd
import ast
import time
import sys
import plotly.graph_objects as go
from pathlib import Path

# Ensure project root is on path so stage2_scoring can be imported
_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))
from stage2_scoring import score_all_movies

st.set_page_config(page_title="Build Your Box — Moviever", page_icon="🎁", layout="wide")

st.markdown("""
<style>
    :root { --mint:#59C9A5; --berry:#922d50; --crimson:#501537; --cream:#FAF6F0; }

    html, body, [class*="css"] {
        font-size: 20px !important;
        font-family: Cambria, Georgia, serif !important;
    }

    .stApp { background-color: var(--cream); font-family: Cambria, serif; }
    [data-testid="stSidebar"] { background-color: var(--crimson); }
    [data-testid="stSidebar"] * { color: white !important; }

    .accent-bar {
        height: 4px;
        background: linear-gradient(90deg, var(--mint), var(--berry));
        border-radius: 2px;
        margin: 0.8rem 0 1.5rem 0;
    }
    .section-label {
        font-family: Cambria, serif;
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 3px;
        color: var(--mint);
        text-transform: uppercase;
        margin-bottom: 0.2rem;
    }

    /* ── Algorithm debug steps ── */
    .algo-step {
        background: #f9f4f6;
        border-left: 3px solid var(--mint);
        padding: 0.6rem 0.9rem;
        margin: 0.3rem 0;
        font-size: 0.95rem;
        color: #333;
        font-family: Cambria, serif;
        line-height: 1.55;
        border-radius: 0 4px 4px 0;
    }
    .score-badge {
        display: inline-block;
        background: var(--berry);
        color: white;
        padding: 0.2rem 0.7rem;
        border-radius: 12px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-left: 0.5rem;
    }

    .pipeline-note {
        background: white;
        border-left: 4px solid var(--mint);
        border-radius: 4px;
        padding: 0.9rem 1.1rem;
        font-family: Cambria, serif;
        font-size: 1rem;
        color: #333;
        line-height: 1.65;
        margin-bottom: 1rem;
    }

    .returning-banner {
        background: linear-gradient(135deg, #f5eef2, #eaf8f3);
        border: 1.5px solid var(--mint);
        border-radius: 8px;
        padding: 0.85rem 1.2rem;
        font-family: Cambria, serif;
        font-size: 0.97rem;
        color: #333;
        line-height: 1.6;
        margin-bottom: 1rem;
    }
    .returning-banner strong { color: var(--crimson); }

    p, li, div { font-size: 1rem; }
</style>
""", unsafe_allow_html=True)

# ── Constants ─────────────────────────────────────────────────────────────────
ALL_GENRES = [
    "Action","Adventure","Animation","Comedy","Crime",
    "Documentary","Drama","Family","Fantasy","History",
    "Horror","Music","Mystery","Romance","Science Fiction",
    "Thriller","War","Western"
]

ALL_AGE_RATINGS = ["U","PG","12","12A","15","18","NR"]

PAIRINGS = {
    "Horror":          {"popcorn":"Ghost Chilli Popcorn",     "drink":"Monster Energy (Zero)"},
    "Thriller":        {"popcorn":"Sea Salt and Vinegar",      "drink":"Craft Lager"},
    "Drama":           {"popcorn":"Truffle Butter Popcorn",    "drink":"Pinot Noir"},
    "Science Fiction": {"popcorn":"Blue Galaxy Popcorn",       "drink":"Blue Raspberry Slush"},
    "Comedy":          {"popcorn":"Sweet and Salty Mix",       "drink":"Session IPA"},
    "Romance":         {"popcorn":"Dark Chocolate Drizzle",    "drink":"Prosecco"},
    "Documentary":     {"popcorn":"Rosemary and Olive Oil",    "drink":"Specialty Coffee"},
    "Action":          {"popcorn":"Sriracha Lime Popcorn",     "drink":"Energy Drink"},
    "Crime":           {"popcorn":"Smoked Paprika Popcorn",    "drink":"Craft Beer"},
    "Mystery":         {"popcorn":"Black Pepper and Sea Salt", "drink":"Earl Grey Tea"},
    "Adventure":       {"popcorn":"Caramel and Sea Salt",      "drink":"Ginger Beer"},
    "Animation":       {"popcorn":"Classic Butter Popcorn",    "drink":"Fruit Smoothie"},
    "History":         {"popcorn":"Herb and Garlic Popcorn",   "drink":"Red Wine"},
    "Family":          {"popcorn":"Classic Butter Popcorn",    "drink":"Apple Juice"},
    "Fantasy":         {"popcorn":"Cinnamon Sugar Popcorn",    "drink":"Elderflower Cordial"},
    "War":             {"popcorn":"Salt and Cracked Pepper",   "drink":"Dark Beer"},
    "Western":         {"popcorn":"BBQ Popcorn",               "drink":"Bourbon"},
}

# ── Demo watch history (from test_watch_histories.py — user_2_open_explorer) ──
# Used when "Returning customer" is ticked. Represents a subscriber who has
# rated 10 films, giving Stage 2 full confidence. Genres: Drama/Comedy/Crime/Mystery
# with a hidden enthusiasm for War/History.
DEMO_WATCH_HISTORY = [
    {"movie_id": 592,   "rating": 5},   # The Conversation (Crime/Drama/Mystery)
    {"movie_id": 9504,  "rating": 5},   # Glengarry Glen Ross (Crime/Drama/Mystery)
    {"movie_id": 284,   "rating": 5},   # The Apartment (Comedy/Drama/Romance)
    {"movie_id": 3083,  "rating": 4},   # Mr. Smith Goes to Washington (Comedy/Drama)
    {"movie_id": 46738, "rating": 5},   # Incendies (Drama/War/Mystery)
    {"movie_id": 11202, "rating": 5},   # Patton (Drama/History/War)
    {"movie_id": 821,   "rating": 4},   # Judgment at Nuremberg (Drama/History)
    {"movie_id": 27322, "rating": 4},   # Love Jones (Comedy/Drama/Romance)
    {"movie_id": 21334, "rating": 3},   # Children of Heaven (Drama/Comedy/Family)
    {"movie_id": 88641, "rating": 4},   # There Goes My Baby (Drama/Comedy)
]
DEMO_SEEN_IDS = {entry["movie_id"] for entry in DEMO_WATCH_HISTORY}

# ── Load pipeline CSV ─────────────────────────────────────────────────────────
@st.cache_data
def load_pipeline_data():
    csv_path = Path(__file__).parent.parent / "niche_movies.csv"

    if csv_path.exists():
        df = pd.read_csv(csv_path)

        def safe_parse(val):
            try:
                return ast.literal_eval(str(val))
            except Exception:
                return []

        df["genre_names"] = df["genre_names"].apply(safe_parse)
        df["keywords"] = [[] for _ in range(len(df))]

        df["decade"] = (
            pd.to_datetime(df["release_date"], errors="coerce")
              .dt.year
              .apply(lambda y: f"{(int(y)//10)*10}s" if pd.notna(y) else "Unknown")
        )
        df["roi"] = df.apply(
            lambda r: round(r["revenue"] / r["budget"], 2) if r["budget"] > 0 else 0,
            axis=1
        )
        return df

    else:
        return pd.DataFrame([
            {"id":1,  "title":"Get Out",                  "genre_names":["Horror","Mystery","Thriller"],                  "keywords":[], "vote_average":7.7,"vote_count":520000, "popularity":45.2,"release_date":"2017-02-24","budget":4500000,  "revenue":255000000,"runtime":104,"gb_age_rating":"15","decade":"2010s","roi":56.7},
            {"id":2,  "title":"Hereditary",               "genre_names":["Horror","Mystery","Drama"],                     "keywords":[], "vote_average":7.3,"vote_count":310000, "popularity":31.1,"release_date":"2018-06-07","budget":10000000, "revenue":80000000, "runtime":127,"gb_age_rating":"15","decade":"2010s","roi":8.0},
            {"id":3,  "title":"The Shining",              "genre_names":["Horror","Drama"],                               "keywords":[], "vote_average":8.4,"vote_count":980000, "popularity":52.3,"release_date":"1980-05-23","budget":19000000, "revenue":47000000, "runtime":146,"gb_age_rating":"18","decade":"1980s","roi":2.5},
            {"id":4,  "title":"A Quiet Place",            "genre_names":["Horror","Drama","Science Fiction"],             "keywords":[], "vote_average":7.5,"vote_count":445000, "popularity":48.7,"release_date":"2018-04-05","budget":17000000, "revenue":340000000,"runtime":90, "gb_age_rating":"15","decade":"2010s","roi":20.0},
            {"id":5,  "title":"Parasite",                 "genre_names":["Comedy","Drama","Thriller"],                    "keywords":[], "vote_average":8.5,"vote_count":780000, "popularity":61.5,"release_date":"2019-05-30","budget":11400000, "revenue":258773000,"runtime":132,"gb_age_rating":"15","decade":"2010s","roi":22.7},
            {"id":6,  "title":"Gone Girl",                "genre_names":["Drama","Mystery","Thriller"],                   "keywords":[], "vote_average":8.1,"vote_count":695000, "popularity":55.2,"release_date":"2014-10-02","budget":61000000, "revenue":369330000,"runtime":149,"gb_age_rating":"18","decade":"2010s","roi":6.1},
            {"id":7,  "title":"No Country for Old Men",   "genre_names":["Crime","Drama","Thriller"],                     "keywords":[], "vote_average":8.1,"vote_count":870000, "popularity":49.8,"release_date":"2007-11-08","budget":25000000, "revenue":171600000,"runtime":122,"gb_age_rating":"18","decade":"2000s","roi":6.9},
            {"id":8,  "title":"The Shawshank Redemption", "genre_names":["Drama"],                                        "keywords":[], "vote_average":9.3,"vote_count":2500000,"popularity":89.4,"release_date":"1994-09-23","budget":25000000, "revenue":58300000, "runtime":142,"gb_age_rating":"15","decade":"1990s","roi":2.3},
            {"id":9,  "title":"Whiplash",                 "genre_names":["Drama","Music"],                                "keywords":[], "vote_average":8.5,"vote_count":810000, "popularity":68.2,"release_date":"2014-10-10","budget":3300000,  "revenue":49000000, "runtime":106,"gb_age_rating":"15","decade":"2010s","roi":14.8},
            {"id":10, "title":"Interstellar",             "genre_names":["Adventure","Drama","Science Fiction"],          "keywords":[], "vote_average":8.6,"vote_count":1700000,"popularity":95.1,"release_date":"2014-11-05","budget":165000000,"revenue":773000000,"runtime":169,"gb_age_rating":"PG","decade":"2010s","roi":4.7},
            {"id":11, "title":"Moon",                     "genre_names":["Drama","Mystery","Science Fiction"],            "keywords":[], "vote_average":7.9,"vote_count":290000, "popularity":29.4,"release_date":"2009-07-17","budget":5000000,  "revenue":9770000,  "runtime":97, "gb_age_rating":"15","decade":"2000s","roi":2.0},
            {"id":12, "title":"Ex Machina",               "genre_names":["Drama","Science Fiction","Thriller"],           "keywords":[], "vote_average":7.7,"vote_count":500000, "popularity":41.6,"release_date":"2014-01-21","budget":15000000, "revenue":36869414, "runtime":108,"gb_age_rating":"15","decade":"2010s","roi":2.5},
            {"id":13, "title":"The Grand Budapest Hotel", "genre_names":["Adventure","Comedy"],                           "keywords":[], "vote_average":8.1,"vote_count":720000, "popularity":52.7,"release_date":"2014-02-26","budget":25000000, "revenue":174800000,"runtime":99, "gb_age_rating":"15","decade":"2010s","roi":7.0},
            {"id":14, "title":"Before Sunrise",           "genre_names":["Drama","Romance"],                              "keywords":[], "vote_average":8.1,"vote_count":290000, "popularity":33.5,"release_date":"1995-01-27","budget":2500000,  "revenue":5500000,  "runtime":101,"gb_age_rating":"PG","decade":"1990s","roi":2.2},
            {"id":15, "title":"Eternal Sunshine",         "genre_names":["Drama","Romance","Science Fiction"],            "keywords":[], "vote_average":8.3,"vote_count":960000, "popularity":57.3,"release_date":"2004-03-19","budget":20000000, "revenue":72258126, "runtime":108,"gb_age_rating":"15","decade":"2000s","roi":3.6},
            {"id":16, "title":"Free Solo",                "genre_names":["Documentary"],                                  "keywords":[], "vote_average":8.2,"vote_count":98000,  "popularity":24.1,"release_date":"2018-09-28","budget":6000000,  "revenue":27000000, "runtime":100,"gb_age_rating":"PG","decade":"2010s","roi":4.5},
            {"id":17, "title":"12 Angry Men",             "genre_names":["Crime","Drama"],                                "keywords":[], "vote_average":9.0,"vote_count":780000, "popularity":41.2,"release_date":"1957-04-10","budget":350000,  "revenue":1000000,  "runtime":96, "gb_age_rating":"U", "decade":"1950s","roi":2.9},
            {"id":18, "title":"Prisoners",                "genre_names":["Crime","Drama","Mystery","Thriller"],           "keywords":[], "vote_average":8.1,"vote_count":548000, "popularity":44.8,"release_date":"2013-09-19","budget":46000000, "revenue":122000000,"runtime":153,"gb_age_rating":"15","decade":"2010s","roi":2.7},
            {"id":19, "title":"Blade Runner 2049",        "genre_names":["Drama","Mystery","Science Fiction","Thriller"], "keywords":[], "vote_average":8.0,"vote_count":560000, "popularity":48.3,"release_date":"2017-10-05","budget":150000000,"revenue":260000000,"runtime":163,"gb_age_rating":"15","decade":"2010s","roi":1.7},
            {"id":20, "title":"Superbad",                 "genre_names":["Comedy","Crime"],                               "keywords":[], "vote_average":7.6,"vote_count":540000, "popularity":43.9,"release_date":"2007-08-17","budget":20000000, "revenue":170000000,"runtime":113,"gb_age_rating":"15","decade":"2000s","roi":8.5},
        ])

# ── Algorithm ─────────────────────────────────────────────────────────────────
def run_algorithm(df: pd.DataFrame, prefs: dict):
    """
    Filters and scores the pipeline DataFrame against user preferences.
    Returns (top_film, counts, full_scored_df) so we can show the top-10 chart.
    """
    full = df.copy()
    full = full.rename(columns={"genre_names": "extracted_genres", "keywords": "extracted_keywords"})
    full["release_year"] = (
        pd.to_datetime(full["release_date"], errors="coerce").dt.year.fillna(0).astype(int)
    )

    candidates = full.copy()
    counts = {}

    # Hard filter: exclude seen films (returning customer)
    seen_ids = set(prefs.get("seen_movie_ids", []))
    if seen_ids:
        candidates = candidates[~candidates["id"].isin(seen_ids)]
    counts["after_seen_filter"] = len(candidates)

    if prefs.get("disliked_genres"):
        candidates = candidates[
            candidates["extracted_genres"].apply(
                lambda g: not any(x in prefs["disliked_genres"] for x in g)
            )
        ]
    counts["after_dislike_filter"] = len(candidates)

    if prefs.get("liked_genres"):
        candidates = candidates[
            candidates["extracted_genres"].apply(
                lambda g: any(x in prefs["liked_genres"] for x in g)
            )
        ]
    counts["after_genre_filter"] = len(candidates)

    if prefs.get("age_ratings"):
        candidates = candidates[candidates["gb_age_rating"].isin(prefs["age_ratings"])]
    counts["after_rating_filter"] = len(candidates)

    if prefs.get("decades") and "No preference" not in prefs["decades"]:
        candidates = candidates[candidates["decade"].isin(prefs["decades"])]
    counts["after_decade_filter"] = len(candidates)

    candidates = candidates[candidates["vote_average"] >= prefs["min_rating"]]
    counts["after_quality_filter"] = len(candidates)

    if candidates.empty:
        return None, counts, pd.DataFrame()

    watch_history = prefs.get("watch_history", [])
    scored = score_all_movies(candidates, full, prefs, watch_history=watch_history)
    top = scored.iloc[0]
    return top, counts, scored

# ── Session state ─────────────────────────────────────────────────────────────
for key, default in [
    ("box_generated", False),
    ("box_result", None),
    ("algo_counts", {}),
    ("user_prefs", {}),
    ("scored_df", None),
]:
    if key not in st.session_state:
        st.session_state[key] = default

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    logo_path = Path(__file__).parent.parent / "moviever_logo.png"
    if logo_path.exists():
        st.image(str(logo_path), width=140)
    st.markdown("---")
    st.markdown("Fill in your preferences and we will generate your personalised Moviever Box.")
    st.markdown("---")
    st.markdown("**What the algorithm does**")
    st.markdown("1. Exclude previously seen films")
    st.markdown("2. Remove films containing any disliked genre")
    st.markdown("3. Filter by allowed age ratings")
    st.markdown("4. Apply minimum rating threshold")
    st.markdown("5. Score via algorithm")
    st.markdown("6. Return the highest-scoring film")
    st.markdown("---")
    st.caption("Powered by the Moviever Prefect pipeline. Updated hourly from TMDB API.")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown('<div class="section-label">Demo</div>', unsafe_allow_html=True)
st.markdown('<h1 style="font-family:Cambria,serif;color:#501537;margin-top:0.2rem;">Build Your Box</h1>', unsafe_allow_html=True)
st.markdown('<div class="accent-bar"></div>', unsafe_allow_html=True)

csv_path   = Path(__file__).parent.parent / "niche_movies.csv"
using_live = csv_path.exists()

if using_live:
    st.success(f"Live pipeline data loaded: {len(pd.read_csv(csv_path))} films available.")
else:
    st.info("Pipeline CSV not found. Running on demo data (20 films). Drop niche_movies.csv in the app folder to use live data.")

st.markdown("""
<div class="pipeline-note">
<strong>How this works:</strong> The film list comes from <code>niche_movies.csv</code>, produced by
<code>tmdb-pipeline.py</code>. The pipeline fetches films from TMDB with a 7.0+ rating, 20–500 votes,
and English original language, then adds UK age ratings. When you submit your
preferences below, the algorithm scores the entire catalogue against your profile
and returns the top pick.
</div>
""", unsafe_allow_html=True)

df = load_pipeline_data()

# ── Form ──────────────────────────────────────────────────────────────────────
form_col, _ = st.columns([2, 1])
with form_col:
    with st.form("preference_form"):
        st.markdown('<h3 style="font-family:Cambria,serif;color:#922d50;margin-bottom:1rem;">Your Profile</h3>', unsafe_allow_html=True)

        name      = st.text_input("Your name", placeholder="e.g. Sarah")
        age_group = st.selectbox("Age group", ["Under 25","25-34","35-44","45-54","55+"])
        age       = st.number_input("Age", min_value=18, max_value=80, value=30, step=1,
                                    help="Used to set your personal classic cutoff year in the scoring algorithm.")
        open_to_classics = st.checkbox("Open to classics", value=True,
                                       help="Classic films (defined by your age group) will receive a score boost when ticked, or a penalty when unticked.")

        # ── Returning customer toggle ─────────────────────────────────────────
        returning = st.checkbox(
            "Returning customer (demo mode)",
            value=False,
            help="Loads a demo rental history of 10 rated films. Scoring becomes fully active, "
                 "films already seen are excluded, and the algorithm uses learned preferences alongside "
                 "of stated ones alone."
        )

        st.markdown("---")
        st.markdown('<h4 style="font-family:Cambria,serif;color:#501537;">Film Preferences</h4>', unsafe_allow_html=True)

        liked_genres = st.multiselect(
            "Genres you enjoy (pick up to 5)",
            ALL_GENRES, default=["Drama","Crime"], max_selections=5,
            help="The algorithm uses these for genre match scoring."
        )
        disliked_genres = st.multiselect(
            "Genres to avoid",
            ALL_GENRES, default=[],
            help="Any film containing one of these genres is excluded entirely before scoring begins."
        )


        min_rating = st.slider(
            "Minimum film rating",
            min_value=7.0, max_value=9.0, value=7.0, step=0.1,
            help="Only films rated at or above this score will pass into the scoring stage."
        )

        st.markdown("---")
        st.markdown('<h4 style="font-family:Cambria,serif;color:#501537;">Box Preferences</h4>', unsafe_allow_html=True)

        st.markdown("**Age ratings you are happy to receive**")
        st.caption("Tick all that apply.")
        rating_cols      = st.columns(len(ALL_AGE_RATINGS))
        selected_ratings = []
        defaults         = {"U","PG","12","12A","15"}
        for col, r in zip(rating_cols, ALL_AGE_RATINGS):
            with col:
                if st.checkbox(r, value=(r in defaults)):
                    selected_ratings.append(r)

        st.markdown("<br>", unsafe_allow_html=True)
        ba, bb = st.columns(2)
        with ba:
            include_drink   = st.checkbox("Include paired drink",    value=True)
            include_popcorn = st.checkbox("Include branded popcorn", value=True)
        with bb:
            dietary = st.selectbox("Dietary requirements",
                                   ["None","Vegetarian","Vegan","Gluten-free","Nut allergy"])

        submitted = st.form_submit_button("Generate My Box", use_container_width=True, type="primary")

# ── Handle submission ─────────────────────────────────────────────────────────
if submitted:
    errors = []
    if not liked_genres:
        errors.append("Please select at least one genre you enjoy.")
    if not selected_ratings:
        errors.append("Please tick at least one age rating.")
    overlap = set(liked_genres) & set(disliked_genres)
    if overlap:
        errors.append(f"These genres are in both liked and disliked: {', '.join(overlap)}. Remove them from one list.")

    if errors:
        for e in errors:
            st.error(e)
    else:
        # Build watch history and seen IDs based on returning customer toggle
        watch_history  = DEMO_WATCH_HISTORY if returning else []
        seen_movie_ids = list(DEMO_SEEN_IDS) if returning else []

        st.session_state.user_prefs = {
            "name":             name or "Film Lover",
            "age_group":        age_group,
            "age":              int(age),
            "open_to_classics": open_to_classics,
            "returning":        returning,
            "watch_history":    watch_history,
            "seen_movie_ids":   seen_movie_ids,
            "liked_genres":     liked_genres,
            "disliked_genres":  disliked_genres,
            "min_rating":       min_rating,
            "age_ratings":      selected_ratings,
            "include_drink":    include_drink,
            "include_popcorn":  include_popcorn,
            "dietary":          dietary,
        }
        with st.spinner("Running the algorithm..."):
            time.sleep(1.2)
            result, counts, scored_df = run_algorithm(df, st.session_state.user_prefs)

        st.session_state.box_result    = result
        st.session_state.algo_counts   = counts
        st.session_state.scored_df     = scored_df
        st.session_state.box_generated = True

# ── Box reveal ────────────────────────────────────────────────────────────────
if st.session_state.box_generated:
    prefs     = st.session_state.user_prefs
    film      = st.session_state.box_result
    counts    = st.session_state.algo_counts
    scored_df = st.session_state.scored_df

    st.markdown("---")

    if film is None:
        st.warning(
            "No films matched your preferences. "
            "Try lowering the minimum rating, adding more liked genres, or ticking more age ratings."
        )
    else:
        genres_for_display = film.get("extracted_genres", film.get("genre_names", []))
        final_score        = float(film.get("final_score", film.get("score", 0)))

        st.success(f"Box generated for {prefs['name']}!")
        st.balloons()

        # ── Returning customer context banner ─────────────────────────────────
        if prefs.get("returning"):
            st.markdown(f"""
            <div class="returning-banner">
            🎬 <strong>Returning subscriber mode:</strong> Demo rental history loaded (10 rated films).
            Scoring is fully active. The algorithm has learned from your past ratings.
            Previously seen films have been excluded from consideration.
            </div>
            """, unsafe_allow_html=True)

        # ── Two columns: graph left, filter steps right ───────────────────────
        chart_col, debug_col = st.columns([3, 2])

        with chart_col:
            st.markdown('<h3 style="font-family:Cambria,serif;color:#501537;">Top films scored for your profile</h3>', unsafe_allow_html=True)
            st.markdown("""
            <div style='font-family:Cambria,serif;font-size:0.95rem;color:#555;margin-bottom:0.8rem;line-height:1.6;'>
            Every film that passed your filters was scored by the algorithm.
            Your selected film is highlighted in <span style='color:#501537;font-weight:bold;'>crimson</span>.
            </div>
            """, unsafe_allow_html=True)

            top10        = scored_df.head(10).copy()
            winner_title = film["title"]

            colours = [
                "#501537" if row["title"] == winner_title else "#59C9A5"
                for _, row in top10.iterrows()
            ]

            hover_texts = []
            for _, row in top10.iterrows():
                genres_str = ", ".join(row.get("extracted_genres", [])[:3])
                score_str  = f"Final score: {row['final_score']:.3f}"
                q_str      = f"Quality: {row.get('quality_score', 0):.3f}"
                g_str      = f"Genre match: {row.get('stated_genre_score', row.get('genre_score', 0)):.3f}"
                hover_texts.append(f"<b>{row['title']}</b><br>{genres_str}<br>{score_str}<br>{q_str}<br>{g_str}")

            fig = go.Figure(go.Bar(
                x=top10["final_score"].tolist(),
                y=top10["title"].tolist(),
                orientation="h",
                marker_color=colours,
                marker_line_width=0,
                hovertext=hover_texts,
                hoverinfo="text",
                text=[f"{s:.3f}" for s in top10["final_score"]],
                textposition="outside",
                textfont=dict(family="Cambria, Georgia, serif", size=13, color="#333"),
            ))

            fig.update_layout(
                template="simple_white",
                font=dict(family="Cambria, Georgia, serif", size=14),
                xaxis=dict(
                    title="Algorithm score",
                    title_font=dict(size=13),
                    range=[0, top10["final_score"].max() * 1.22],
                    showgrid=True,
                    gridcolor="#f0e8e8",
                ),
                yaxis=dict(autorange="reversed", tickfont=dict(size=13)),
                margin=dict(l=20, r=70, t=20, b=40),
                height=420,
                plot_bgcolor="white",
                paper_bgcolor="white",
                hoverlabel=dict(
                    bgcolor="white",
                    font_size=13,
                    font_family="Cambria, Georgia, serif",
                    bordercolor="#922d50",
                ),
            )

            # Arrow annotation on winner bar
            if winner_title in top10["title"].values:
                winner_score = float(top10.loc[top10["title"] == winner_title, "final_score"].iloc[0])
                rank         = top10["title"].tolist().index(winner_title)
                fig.add_annotation(
                    x=winner_score + (top10["final_score"].max() * 0.06),
                    y=rank,
                    text="📦 Your pick",
                    showarrow=True,
                    arrowhead=2,
                    arrowcolor="#501537",
                    arrowwidth=1.5,
                    ax=55, ay=0,
                    font=dict(size=12, color="#501537", family="Cambria, Georgia, serif"),
                    bgcolor="white",
                    bordercolor="#501537",
                    borderwidth=1,
                    borderpad=4,
                )

            st.plotly_chart(fig, use_container_width=True)

        with debug_col:
            st.markdown('<h3 style="font-family:Cambria,serif;color:#501537;">How the algorithm picked this</h3>', unsafe_allow_html=True)
            st.markdown('<div style="font-family:Cambria,serif;font-size:0.95rem;color:#555;margin-bottom:0.8rem;">Hard filters applied first, then scoring ranked what remained.</div>', unsafe_allow_html=True)

            steps_display = []
            if prefs.get("returning"):
                steps_display.append(("Excluded previously seen films", counts.get("after_seen_filter","?")))
            steps_display += [
                ("Removed disliked genres",        counts.get("after_dislike_filter","?")),
                ("Filtered by age rating",          counts.get("after_rating_filter","?")),
                (f"Rating ≥ {prefs['min_rating']}", counts.get("after_quality_filter","?")),
            ]
            for label, count in steps_display:
                st.markdown(
                    f'<div class="algo-step">{label}<br><strong>{count} films</strong> remained</div>',
                    unsafe_allow_html=True
                )
            st.markdown(
                f'<div class="algo-step">Scoring<br>'
                f'<strong>{film["title"]}</strong> ranked highest'
                f'<span class="score-badge">{final_score:.3f}</span></div>',
                unsafe_allow_html=True
            )

            st.markdown("<br>", unsafe_allow_html=True)
            st.metric("Film rating",     f"{film['vote_average']} / 10")
            st.metric("Film ROI",        f"{film['roi']}×")
            st.metric("Algorithm score", f"{final_score:.3f}")
            if prefs.get("returning"):
                st.metric("History used", f"{len(DEMO_WATCH_HISTORY)} rated films")
            st.metric("Data source", "Live pipeline CSV" if using_live else "Demo data")

        # ── Start over button ──────────────────────────────────────────────────
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Start over and build a new box"):
            st.session_state.box_generated = False
            st.session_state.box_result    = None
            st.session_state.user_prefs    = {}
            st.session_state.algo_counts   = {}
            st.session_state.scored_df     = None
            st.rerun()

st.markdown("<br>", unsafe_allow_html=True)
st.markdown('<p style="text-align:center;color:#999;font-size:0.85rem;font-family:Cambria,serif;">Moviever Box | Proof of Concept | 2026</p>', unsafe_allow_html=True)