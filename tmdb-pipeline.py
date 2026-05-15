import os
import time
from datetime import timedelta

import pandas as pd
import requests
from dotenv import load_dotenv
from prefect import flow, task
from prefect.tasks import task_input_hash

# --- INITIAL SETUP ---
load_dotenv()
BASE_URL = "https://api.themoviedb.org/3"
READ_ACCESS_TOKEN = os.getenv("READ_ACCESS_TOKEN")
headers = {"accept": "application/json", "Authorization": f"Bearer {READ_ACCESS_TOKEN}"}
params = {
    "vote_average.gte": 7,
    "vote_count.gte": 20,
    "vote_count.lte": 500,
    "with_original_language": "en",
    "sort_by": "vote_average.desc",
    "include_adult": "false",
    "page": 1,
}  # set up parameters to filter to our needs


# --- UTILITY TASKS ---
@task  # checks connection to API
def is_api_ok(response):
    """
    Returns True if 200, otherwise logs the error.
    """
    if response.status_code == 200:
        return True
    else:
        print(f"API Error: {response.status_code} - {response.text}")


# --- PREFECT TASKS ---
@task(
    cache_key_fn=task_input_hash, cache_expiration=timedelta(hours=24)
)  # cache data to speed up load time on future processing
def gather_movies(headers, params):
    """
    Connects to TMDB API and returns all results that match with the given parameters
    """
    all_results = []
    movie_url = f"{BASE_URL}/discover/movie"
    response = requests.get(movie_url, headers=headers, params=params)

    if is_api_ok(response):
        data = response.json()
        total_pages = data.get(
            "total_pages", 1
        )  # once the first request has been made, the total pages info becomes available
        max_pages = min(
            total_pages, 100
        )  # hard max of 500 pages within the database, actual max likely to be less

        for p in range(
            1, max_pages
        ):  # repeat the movie gathering process for all available pages
            params["page"] = p
            res = requests.get(movie_url, headers=headers, params=params)

            if is_api_ok(res):
                page_data = res.json()
                page_results = page_data.get("results", [])

                # strict filter for fuzzy data - Only keep if the individual movie record confirms 'en'
                english_only = [
                    m for m in page_results if m.get("original_language") == "en"
                ]
                all_results.extend(english_only)

                print(f"Collected page {p}/{max_pages}")
                if p % 40 == 0:  # small wait time to not overload the TMDB API
                    time.sleep(1)
    return all_results


@task(cache_key_fn=task_input_hash, cache_expiration=timedelta(hours=24))
def fetch_movie_detail(id, headers):
    """
    Connects to the individual movie information for each movie within a DataFrame
    """
    url = f"{BASE_URL}/movie/{id}?append_to_response=release_dates"
    response = requests.get(url, headers=headers)
    if is_api_ok(response):
        return response.json()
    return None


@task
def process_details_list(movie_ids, headers):
    """
    Processes each individual movie and collects extra details:
    budget, revenue, runtime and age rating
    """
    details_list = []
    for id in movie_ids:
        details = fetch_movie_detail(id, headers)
        if details:
            release_results = details.get("release_dates", {}).get("results", [])
            certification = (
                "NR"  # "No Rating" - for if the movie rating information is missing
            )

            for (
                country
            ) in (
                release_results
            ):  # age ratings appear within the release dates information
                if (
                    country.get("iso_3166_1") == "GB"
                ):  # make sure that the GB age ratings are being used
                    releases = country.get("release_dates", [])
                    if releases:
                        certification = releases[0].get("certification") or "NR"
                    break

            details_list.append(
                {
                    "id": id,
                    "budget": details.get("budget"),
                    "revenue": details.get("revenue"),
                    "runtime": details.get("runtime"),
                    "gb_age_rating": certification,
                }
            )  # append each entry to the details list

            print(f"Details collected for movie: {id}")
        time.sleep(0.05)  # avoid overload on API
    return details_list


@task(cache_key_fn=task_input_hash, cache_expiration=timedelta(hours=24))
def get_genre_map(headers):
    """Fetches the master genre list and returns a mapping dictionary."""
    genre_url = f"{BASE_URL}/genre/movie/list"
    genre_res = requests.get(genre_url, headers=headers)

    if is_api_ok(genre_res):
        genres_list = genre_res.json().get("genres", [])
        # Returns a 'decoder ring' e.g., {28: "Action"}
        return {g["id"]: g["name"] for g in genres_list}
    return {}


@task
def apply_genre_mapping(df_final, genre_map):
    """Translates ID lists to Name lists and cleans the DataFrame."""

    def translate_genres(ids):
        # Using .get to safely handle any unknown IDs
        return [genre_map.get(gid) for gid in ids if gid in genre_map]

    # Create the new column and drop the old ID column
    df_final["genre_names"] = df_final["genre_ids"].apply(translate_genres)
    return df_final.drop(columns=["genre_ids"])


@task
def final_clean_and_export(df_final, filename="niche_movies.csv"):
    """Performs the final genre filter, reindexing, and CSV export."""
    # remove soley music genre films (Live music concerts)
    df_final = df_final[df_final["genre_names"].apply(lambda x: x != ["Music"])]

    # reindex columns to specific order
    columns = [
        "id",
        "title",
        "genre_names",
        "vote_average",
        "vote_count",
        "popularity",
        "release_date",
        "budget",
        "revenue",
        "runtime",
        "gb_age_rating",
    ]
    df_final = df_final.reindex(columns=columns)

    # export to CSV (temp)
    df_final.to_csv(filename, index=False, encoding="utf-8")
    print(f"Export Complete: {filename}")

    return df_final  # return final DataFrame


# --- MAIN FLOW ---
@flow(log_prints=True)
def tmdb_niche_films():
    # --- Scrape discovery data ---
    all_results = gather_movies(headers, params)
    df = pd.DataFrame(all_results)

    # --- Collect individual details ---
    movie_ids = df["id"].tolist()
    details_list = process_details_list(movie_ids, headers)

    # --- Join and Filter ---
    df_details = pd.DataFrame(details_list)
    df_final = pd.merge(df, df_details, on="id", how="left")
    df_final[["budget", "revenue", "runtime"]] = df_final[
        ["budget", "revenue", "runtime"]
    ].fillna(
        0
    )  # set numerical nulls to 0
    df_final = df_final[df_final["runtime"] >= 70]  # remove short films from the data

    # --- Genre Mapping ---
    genre_map = get_genre_map(headers)
    df_final = apply_genre_mapping(df_final, genre_map)

    # --- Final Cleaning and Export
    df_final = final_clean_and_export(df_final)
    return df_final


if __name__ == "__main__":
    tmdb_niche_films()