"""
Stage 2: Watch History Scoring
==============================
Extends Stage 1 by learning from user behaviour. Six scoring components:

  Stage 1 (stated preferences):
    1. Stated genre match
    2. Quality signal (Bayesian average)
    3. Classic modifier (stated preference)

  Stage 2 (learned from watch history):
    4. Learned genre profile
    5. Keyword profile (with rarity weighting)
    6. Learned classic affinity

Stage 2 weights ramp up gradually based on how many films the user
has rated: confidence = min(rated_films / 10, 1.0)

Usage:
    Requires: filtered_movies DataFrame, full dataset, user_prefs dict,
    and a watch_history list of {movie_id, rating} dicts.
"""

import numpy as np
import pandas as pd
from collections import Counter


# ============================================================
# WEIGHT CONFIGURATION
# ============================================================

# Weights when user has NO watch history (pure Stage 1)
WEIGHTS_COLD = {
    "stated_genre": 0.50,
    "quality": 0.35,
    "classic_stated": 0.15,
    "learned_genre": 0.00,
    "keyword": 0.00,
    "classic_learned": 0.00,
}

# Weights when user has FULL watch history (10+ rated films)
WEIGHTS_WARM = {
    "stated_genre": 0.25,
    "quality": 0.25,
    "classic_stated": 0.07,
    "learned_genre": 0.15,
    "keyword": 0.25,
    "classic_learned": 0.03,
}

# Number of rated films for full confidence
CONFIDENCE_THRESHOLD = 10

# Minimum classics rated before trusting classic affinity
CLASSIC_CONFIDENCE_MIN = 3

# Rating scale neutral point (ratings above = positive, below = negative)
NEUTRAL_RATING = 3


# ============================================================
# CLASSIC CUTOFF LOGIC (carried from Stage 1)
# ============================================================

AGE_GROUP_CLASSIC_CUTOFFS = [
    (25, 2000),
    (35, 1990),
    (45, 1980),
    (55, 1970),
    (65, 1960),
    (None, 1950),
]


def get_classic_cutoff(age):
    for max_age, cutoff_year in AGE_GROUP_CLASSIC_CUTOFFS:
        if max_age is None or age <= max_age:
            return cutoff_year
    return 1950


def is_classic(release_year, classic_cutoff):
    if pd.isna(release_year):
        return False
    return int(release_year) < classic_cutoff


# ============================================================
# WEIGHT INTERPOLATION
# ============================================================

def get_weights(num_rated_films, num_classics_rated):
    """
    Interpolate between cold and warm weights based on confidence.

    Parameters:
        num_rated_films (int): total films the user has rated
        num_classics_rated (int): how many classics the user has rated

    Returns:
        dict: interpolated weights for all six components
    """
    confidence = min(num_rated_films / CONFIDENCE_THRESHOLD, 1.0)
    classic_confidence = min(num_classics_rated / CLASSIC_CONFIDENCE_MIN, 1.0)

    weights = {}
    for key in WEIGHTS_COLD:
        cold_w = WEIGHTS_COLD[key]
        warm_w = WEIGHTS_WARM[key]

        # Classic learned has its own confidence
        if key == "classic_learned":
            weights[key] = cold_w + (warm_w - cold_w) * confidence * classic_confidence
        else:
            weights[key] = cold_w + (warm_w - cold_w) * confidence

    # Normalise so weights sum to 1.0
    total = sum(weights.values())
    if total > 0:
        weights = {k: v / total for k, v in weights.items()}

    return weights


# ============================================================
# BUILD USER TASTE PROFILES FROM WATCH HISTORY
# ============================================================

def build_keyword_idf(full_dataset):
    """
    Calculate inverse document frequency for each keyword in the catalogue.
    Rare keywords get higher IDF, common keywords get lower IDF.

    Parameters:
        full_dataset (DataFrame): full catalogue with 'extracted_keywords'

    Returns:
        dict: keyword -> IDF weight
    """
    total_films = len(full_dataset)
    keyword_doc_counts = Counter()

    for keywords in full_dataset["extracted_keywords"]:
        if isinstance(keywords, list) and keywords:
            # Count each keyword once per film
            keyword_doc_counts.update(set(keywords))

    idf = {}
    for keyword, count in keyword_doc_counts.items():
        idf[keyword] = np.log(total_films / (1 + count))

    return idf


def build_taste_profiles(watch_history, full_dataset, classic_cutoff):
    """
    Build genre, keyword, and classic taste profiles from watch history.

    Parameters:
        watch_history (list): list of dicts with 'movie_id' and 'rating' (1-5)
        full_dataset (DataFrame): full catalogue for looking up movie metadata
        classic_cutoff (int): year below which films are classics

    Returns:
        dict: contains 'genre_profile', 'keyword_profile', 'classic_affinity',
              'num_rated', 'num_classics_rated'
    """
    if not watch_history:
        return {
            "genre_profile": {},
            "keyword_profile": {},
            "classic_affinity": 0.0,
            "num_rated": 0,
            "num_classics_rated": 0,
        }

    # Build keyword IDF from full dataset
    keyword_idf = build_keyword_idf(full_dataset)

    genre_scores = {}
    keyword_scores = {}
    classic_ratings = []
    non_classic_ratings = []

    # Index the dataset by movie ID for fast lookup
    movie_lookup = full_dataset.set_index("id")

    for entry in watch_history:
        movie_id = entry["movie_id"]
        rating = entry["rating"]

        # Deviation from neutral: +2 to -2
        deviation = rating - NEUTRAL_RATING

        if movie_id not in movie_lookup.index:
            continue

        movie = movie_lookup.loc[movie_id]

        # --- Genre profile ---
        genres = movie["extracted_genres"]
        if isinstance(genres, list):
            for genre in genres:
                g = genre.lower()
                genre_scores[g] = genre_scores.get(g, 0) + deviation

        # --- Keyword profile (with IDF weighting) ---
        keywords = movie["extracted_keywords"]
        if isinstance(keywords, list):
            for keyword in keywords:
                k = keyword.lower()
                idf_weight = keyword_idf.get(k, 1.0)
                keyword_scores[k] = keyword_scores.get(k, 0) + deviation * idf_weight

        # --- Classic affinity ---
        release_year = movie.get("release_year", None)
        if not pd.isna(release_year):
            if is_classic(release_year, classic_cutoff):
                classic_ratings.append(rating)
            else:
                non_classic_ratings.append(rating)

    # Calculate classic affinity: difference between avg classic rating and avg non-classic
    classic_affinity = 0.0
    if classic_ratings and non_classic_ratings:
        classic_affinity = np.mean(classic_ratings) - np.mean(non_classic_ratings)
    elif classic_ratings:
        classic_affinity = np.mean(classic_ratings) - NEUTRAL_RATING
    # If no classics rated, affinity stays at 0

    return {
        "genre_profile": genre_scores,
        "keyword_profile": keyword_scores,
        "classic_affinity": classic_affinity,
        "num_rated": len(watch_history),
        "num_classics_rated": len(classic_ratings),
    }


# ============================================================
# 1. STATED GENRE MATCH SCORE (from Stage 1)
# ============================================================

def stated_genre_score(movie_genres, liked_genres):
    if not liked_genres or not movie_genres:
        return 0.0
    liked_set = {g.lower() for g in liked_genres}
    movie_set = {g.lower() for g in movie_genres}
    matches = liked_set & movie_set
    return len(matches) / len(liked_set)


# ============================================================
# 2. QUALITY SIGNAL SCORE (from Stage 1)
# ============================================================

def calculate_c_and_m(full_dataset):
    C = full_dataset["vote_average"].mean()
    m = full_dataset["vote_count"].median()
    return C, m


def quality_score(vote_average, vote_count, C, m):
    R = vote_average
    v = vote_count
    if v + m == 0:
        return 0.0
    raw_score = (v / (v + m)) * R + (m / (v + m)) * C
    return raw_score / 10.0


# ============================================================
# 3. CLASSIC MODIFIER SCORE (stated, from Stage 1)
# ============================================================

def classic_stated_score(release_year, classic_cutoff, open_to_classics):
    if not is_classic(release_year, classic_cutoff):
        return 0.0
    return 1.0 if open_to_classics else -1.0


# ============================================================
# 4. LEARNED GENRE PROFILE SCORE
# ============================================================

def learned_genre_score(movie_genres, genre_profile):
    """
    Score a movie based on the user's learned genre preferences.

    Sums the profile weights for each of the movie's genres,
    then normalises to roughly 0-1 range.

    Parameters:
        movie_genres (list): genres tagged on the movie
        genre_profile (dict): genre -> accumulated weight from watch history

    Returns:
        float: normalised score, centred around 0.5
    """
    if not movie_genres or not genre_profile:
        return 0.5  # neutral when no data

    total = 0.0
    for genre in movie_genres:
        g = genre.lower()
        total += genre_profile.get(g, 0)

    # Average across the movie's genres
    avg = total / len(movie_genres)

    # Normalise: map from roughly [-2, +2] range to [0, 1]
    # Using sigmoid-like scaling
    normalised = 1 / (1 + np.exp(-avg))

    return normalised


# ============================================================
# 5. KEYWORD PROFILE SCORE
# ============================================================

def keyword_profile_score(movie_keywords, keyword_profile):
    """
    Score a movie based on the user's learned keyword preferences.

    Sums the profile weights for each of the movie's keywords,
    then normalises to roughly 0-1 range.

    Parameters:
        movie_keywords (list): keywords tagged on the movie
        keyword_profile (dict): keyword -> accumulated IDF-weighted score

    Returns:
        float: normalised score, centred around 0.5
    """
    if not movie_keywords or not keyword_profile:
        return 0.5  # neutral when no data

    total = 0.0
    matched = 0
    for keyword in movie_keywords:
        k = keyword.lower()
        if k in keyword_profile:
            total += keyword_profile[k]
            matched += 1

    if matched == 0:
        return 0.5  # no keywords overlap, neutral

    avg = total / matched

    # Normalise using sigmoid — keyword scores can be larger due to IDF
    # so we scale down before applying sigmoid
    max_profile_val = max(abs(v) for v in keyword_profile.values()) if keyword_profile else 1
    scale_factor = max_profile_val * 0.5 if max_profile_val > 0 else 1
    normalised = 1 / (1 + np.exp(-avg / scale_factor))

    return normalised


# ============================================================
# 6. LEARNED CLASSIC AFFINITY SCORE
# ============================================================

def classic_learned_score(release_year, classic_cutoff, classic_affinity):
    """
    Score based on whether the user's behaviour shows they like/dislike classics.

    Parameters:
        release_year (int or float): the movie's release year
        classic_cutoff (int): year below which films are classics
        classic_affinity (float): positive = likes classics, negative = dislikes

    Returns:
        float: -1.0 to 1.0
    """
    if not is_classic(release_year, classic_cutoff):
        return 0.0

    # Clamp affinity to [-2, +2] range then normalise to [-1, +1]
    clamped = max(-2, min(2, classic_affinity))
    return clamped / 2.0


# ============================================================
# COMBINED SCORING
# ============================================================

def score_movie(row, liked_genres, C, m, classic_cutoff, open_to_classics,
                taste_profiles, weights):
    """
    Calculate the combined score for a single movie using all six components.
    """
    # Stage 1 scores
    s1_genre = stated_genre_score(row["extracted_genres"], liked_genres)
    s1_quality = quality_score(row["vote_average"], row["vote_count"], C, m)
    s1_classic = classic_stated_score(row["release_year"], classic_cutoff, open_to_classics)

    # Stage 2 scores
    s2_genre = learned_genre_score(row["extracted_genres"], taste_profiles["genre_profile"])
    s2_keyword = keyword_profile_score(row["extracted_keywords"], taste_profiles["keyword_profile"])
    s2_classic = classic_learned_score(row["release_year"], classic_cutoff, taste_profiles["classic_affinity"])

    # Weighted combination
    final = (
        weights["stated_genre"] * s1_genre
        + weights["quality"] * s1_quality
        + weights["classic_stated"] * s1_classic
        + weights["learned_genre"] * s2_genre
        + weights["keyword"] * s2_keyword
        + weights["classic_learned"] * s2_classic
    )

    return {
        "stated_genre_score": round(s1_genre, 4),
        "quality_score": round(s1_quality, 4),
        "classic_stated_score": round(s1_classic, 4),
        "learned_genre_score": round(s2_genre, 4),
        "keyword_score": round(s2_keyword, 4),
        "classic_learned_score": round(s2_classic, 4),
        "is_classic": is_classic(row["release_year"], classic_cutoff),
        "final_score": round(final, 4),
    }


def score_all_movies(filtered_df, full_dataset, user_prefs, watch_history=None):
    """
    Score every movie in the filtered DataFrame for a given user,
    combining Stage 1 and Stage 2 signals.

    Parameters:
        filtered_df (DataFrame): movies after user-specific filtering
                                 (must have 'extracted_genres', 'extracted_keywords',
                                  'vote_average', 'vote_count', 'release_year')
        full_dataset (DataFrame): full catalogue after vote count cap but
                                  before user filtering (for C, m, and IDF)
        user_prefs (dict): must contain 'liked_genres', 'age', 'open_to_classics'
        watch_history (list or None): list of {'movie_id': int, 'rating': int}

    Returns:
        DataFrame: filtered_df with added score columns, sorted by final_score
    """
    if watch_history is None:
        watch_history = []

    # Stage 1 parameters
    C, m = calculate_c_and_m(full_dataset)
    liked_genres = user_prefs.get("liked_genres", [])
    age = user_prefs.get("age", 30)
    open_to_classics = user_prefs.get("open_to_classics", True)
    classic_cutoff = get_classic_cutoff(age)

    # Build taste profiles from watch history
    taste_profiles = build_taste_profiles(watch_history, full_dataset, classic_cutoff)

    # Calculate weights based on confidence
    num_rated = taste_profiles["num_rated"]
    num_classics_rated = taste_profiles["num_classics_rated"]
    weights = get_weights(num_rated, num_classics_rated)

    # Print summary
    confidence = min(num_rated / CONFIDENCE_THRESHOLD, 1.0)
    print(f"Quality signal: C = {C:.2f}, m = {m:.0f}")
    print(f"Classic cutoff: before {classic_cutoff} (age: {age}, open: {open_to_classics})")
    print(f"Watch history: {num_rated} films rated ({num_classics_rated} classics)")
    print(f"Confidence: {confidence:.0%}")
    print(f"Weights: " + ", ".join(f"{k}={v:.3f}" for k, v in weights.items()))

    if taste_profiles["genre_profile"]:
        top_genres = sorted(taste_profiles["genre_profile"].items(), key=lambda x: x[1], reverse=True)[:5]
        print(f"Top learned genres: {', '.join(f'{g} ({s:+.1f})' for g, s in top_genres)}")

    if taste_profiles["keyword_profile"]:
        top_kw = sorted(taste_profiles["keyword_profile"].items(), key=lambda x: x[1], reverse=True)[:5]
        print(f"Top learned keywords: {', '.join(f'{k} ({s:+.1f})' for k, s in top_kw)}")

    if num_classics_rated > 0:
        print(f"Classic affinity: {taste_profiles['classic_affinity']:+.2f}")

    # Score each movie
    scores = filtered_df.apply(
        lambda row: score_movie(
            row, liked_genres, C, m, classic_cutoff, open_to_classics,
            taste_profiles, weights
        ),
        axis=1,
    )

    # Unpack scores into columns
    scores_df = pd.DataFrame(scores.tolist(), index=filtered_df.index)
    result = filtered_df.copy()
    for col in scores_df.columns:
        result[col] = scores_df[col]

    result = result.sort_values("final_score", ascending=False).reset_index(drop=True)
    print(f"Scored {len(result)} movies.\n")

    return result


# ============================================================
# QUICK PREVIEW HELPER
# ============================================================

def show_top_recommendations(scored_df, n=15):
    """
    Display the top n recommendations with their scores.
    """
    cols = ["title", "release_year", "is_classic",
            "stated_genre_score", "quality_score", "classic_stated_score",
            "learned_genre_score", "keyword_score", "classic_learned_score",
            "final_score"]

    display_df = scored_df[cols].head(n)
    print(f"Top {n} Recommendations:")
    print("=" * 80)
    return display_df
