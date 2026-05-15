"""
Test Users for Stage 1 Scoring
===============================
5 users with deliberately different preference profiles to test
how the scoring system behaves across varied scenarios.
"""

test_users = {

    # User 1: Young sci-fi fan, not interested in classics
    "user_1_scifi_purist": {
        "liked_genres": ["Science Fiction", "Thriller"],
        "disliked_genres": ["Romance", "Music"],
        "allowed_age_ratings": ["12A", "12", "15", "18"],
        "age": 22,
        "open_to_classics": False,
        "seen_movie_ids": [],
    },

    # User 2: Middle-aged, broad tastes, open to everything
    "user_2_open_explorer": {
        "liked_genres": ["Drama", "Comedy", "Crime", "Mystery"],
        "disliked_genres": ["Horror"],
        "allowed_age_ratings": ["U", "PG", "12A", "12", "15", "18"],
        "age": 42,
        "open_to_classics": True,
        "seen_movie_ids": [],
    },

    # User 3: Young horror fan, modern films only
    "user_3_horror_fan": {
        "liked_genres": ["Horror", "Thriller", "Mystery"],
        "disliked_genres": ["Animation", "Family", "Comedy"],
        "allowed_age_ratings": ["15", "18"],
        "age": 19,
        "open_to_classics": False,
        "seen_movie_ids": [],
    },

    # User 4: Older classic film enthusiast
    "user_4_classic_enthusiast": {
        "liked_genres": ["Drama", "War", "History"],
        "disliked_genres": ["Science Fiction", "Fantasy", "Animation"],
        "allowed_age_ratings": ["U", "PG", "12A", "12", "15", "18"],
        "age": 58,
        "open_to_classics": True,
        "seen_movie_ids": [],
    },

    # User 5: Young parent, family-friendly only
    "user_5_family_viewer": {
        "liked_genres": ["Animation"],
        "disliked_genres": ["Horror", "Crime", "War"],
        "allowed_age_ratings": ["U", "PG"],
        "age": 30,
        "open_to_classics": False,
        "seen_movie_ids": [],
    },
}
