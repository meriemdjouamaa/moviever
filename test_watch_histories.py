"""
Test Watch Histories for Stage 2 Scoring
==========================================
Each user has 10 rated films from the filtered pool (vote_avg >= 7, vote_count <= 500).
Designed to reveal hidden preferences beyond stated genre preferences.

Ratings: 1-5 (1=hated, 3=neutral, 5=loved)
"""

test_watch_histories = {

    # Stated: Sci-Fi + Thriller. Hidden pattern: gravitates toward Crime/Drama/Mystery
    "user_1_scifi_purist": [
        {"movie_id": 14139, "rating": 5},    # Timecrimes (Sci-Fi/Thriller) - loved
        {"movie_id": 10559, "rating": 5},    # Frequency (Crime/Drama/Sci-Fi/Thriller) - loved
        {"movie_id": 10514, "rating": 4},    # The Andromeda Strain (Sci-Fi/Thriller) - liked
        {"movie_id": 1051, "rating": 5},     # The French Connection (Action/Crime/Thriller) - loved
        {"movie_id": 18079, "rating": 5},    # Nine Queens (Crime/Drama/Thriller) - loved
        {"movie_id": 9702, "rating": 4},     # Bound by Honor (Action/Crime/Drama/Thriller) - liked
        {"movie_id": 4550, "rating": 4},     # Sympathy for Lady Vengeance (Drama/Thriller) - liked
        {"movie_id": 38985, "rating": 4},    # Sorcerer (Action/Thriller/Adventure) - liked
        {"movie_id": 837, "rating": 3},      # Videodrome (Horror/Mystery/Sci-Fi) - neutral
        {"movie_id": 11561, "rating": 1},    # Sleeper (Comedy/Romance/Sci-Fi) - hated
    ],

    # Stated: Drama/Comedy/Crime/Mystery. Consistent + hidden love for War/History
    "user_2_open_explorer": [
        {"movie_id": 592, "rating": 5},      # The Conversation (Crime/Drama/Mystery) - loved
        {"movie_id": 9504, "rating": 5},     # Glengarry Glen Ross (Crime/Drama/Mystery) - loved
        {"movie_id": 284, "rating": 5},      # The Apartment (Comedy/Drama/Romance) - loved classic
        {"movie_id": 3083, "rating": 4},     # Mr. Smith Goes to Washington (Comedy/Drama) - liked classic
        {"movie_id": 46738, "rating": 5},    # Incendies (Drama/War/Mystery) - loved
        {"movie_id": 11202, "rating": 5},    # Patton (Drama/History/War) - loved
        {"movie_id": 821, "rating": 4},      # Judgment at Nuremberg (Drama/History) - liked
        {"movie_id": 27322, "rating": 4},    # Love Jones (Comedy/Drama/Romance) - liked
        {"movie_id": 21334, "rating": 3},    # Children of Heaven (Drama/Comedy/Family) - neutral
        {"movie_id": 88641, "rating": 4},    # There Goes My Baby (Drama/Comedy) - liked
    ],

    # Stated: Horror/Thriller/Mystery. Confirms taste, hates campy, loves psychological
    "user_3_horror_fan": [
        {"movie_id": 36095, "rating": 5},    # Cure (Crime/Horror/Mystery/Thriller) - loved
        {"movie_id": 293670, "rating": 5},   # The Wailing (Horror/Mystery) - loved
        {"movie_id": 794, "rating": 4},      # The Omen (Horror/Thriller) - liked
        {"movie_id": 347755, "rating": 4},   # Wind Walkers (Action/Horror/Thriller) - liked
        {"movie_id": 4174, "rating": 5},     # Spellbound (Drama/Mystery/Thriller) - loved
        {"movie_id": 11644, "rating": 4},    # Blow Out (Drama/Mystery/Thriller) - liked
        {"movie_id": 11190, "rating": 5},    # The Return (Thriller/Drama/Mystery) - loved
        {"movie_id": 26791, "rating": 4},    # Brigham City (Crime/Drama/Mystery/Thriller) - liked
        {"movie_id": 14283, "rating": 3},    # The Red Violin (Drama/Thriller/Mystery/Music) - neutral
        {"movie_id": 29193, "rating": 4},    # The Spanish Prisoner (Crime/Drama/Mystery/Thriller) - liked
    ],

    # Stated: Drama/War/History. Deep love for war films, loves classics
    "user_4_classic_enthusiast": [
        {"movie_id": 11202, "rating": 5},    # Patton (Drama/History/War) - loved
        {"movie_id": 9665, "rating": 5},     # Glory (War) - loved
        {"movie_id": 46738, "rating": 5},    # Incendies (Drama/War/Mystery) - loved
        {"movie_id": 10705, "rating": 5},    # Henry V (War/Drama/History/Action) - loved
        {"movie_id": 21345, "rating": 4},    # City of Life and Death (Drama/History/War) - liked
        {"movie_id": 43418, "rating": 4},    # Beneath Hill 60 (Drama/History/War) - liked
        {"movie_id": 11658, "rating": 4},    # Tae Guk Gi (Action/Adventure/Drama/History) - liked
        {"movie_id": 11426, "rating": 5},    # From Here to Eternity (War/Drama/Romance, 1953) - loved classic
        {"movie_id": 887, "rating": 4},      # The Best Years of Our Lives (Drama/History/Romance, 1946) - liked classic
        {"movie_id": 821, "rating": 3},      # Judgment at Nuremberg (Drama/History) - neutral
    ],

    # Stated: Animation. Hidden pattern: prefers mature/action animation over kiddie stuff
    "user_5_family_viewer": [
        {"movie_id": 142061, "rating": 5},   # Batman: Dark Knight Returns Pt2 (Action/Animation) - loved
        {"movie_id": 2011, "rating": 5},     # Persepolis (Animation/Drama) - loved
        {"movie_id": 126319, "rating": 4},   # Ernest & Celestine (Animation/Comedy/Drama/Family) - liked
        {"movie_id": 52032, "rating": 4},    # My Dog Tulip (Animation/Comedy/Drama) - liked
        {"movie_id": 51942, "rating": 5},    # I Married a Strange Person! (Drama/Comedy/Animation) - loved
        {"movie_id": 9662, "rating": 4},     # Triplets of Belleville (Adventure/Animation/Comedy/Drama) - liked
        {"movie_id": 26963, "rating": 3},    # The Secret of Kells (Animation/Family/Fantasy) - neutral
        {"movie_id": 291270, "rating": 4},   # Anomalisa (Animation/Comedy/Drama/Romance) - liked
        {"movie_id": 24662, "rating": 2},    # Cats Don't Dance (Animation/Comedy/Family/Music) - disliked
        {"movie_id": 49948, "rating": 2},    # Fantasia 2000 (Animation/Family/Music) - disliked
    ],
}
