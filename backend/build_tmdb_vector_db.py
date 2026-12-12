"""
Build a multi-vector TMDB movie database from:
    tmdb_5000_movies.csv
    tmdb_5000_credits.csv

Creates:
    tmdb_movie_vector_db.db

Source columns are preserved in:
    tmdb_movies_source (all 20 movie CSV columns)
    tmdb_credits_source (all 4 credits CSV columns)

Vector tables:
    plot_vectors   - overview + tagline + title
    vibe_vectors   - genres + keywords + language + production metadata
    quotes_vectors - searchable text proxy from overview/tagline/title
                    (TMDB 5000 does NOT contain actual movie dialogue)

Embedding model:
    sentence-transformers/all-MiniLM-L6-v2 (384 dimensions)

Install:
    pip install pandas sentence-transformers torch

Run:
    python build_tmdb_vector_db.py
"""

import ast
import json
import sqlite3
from pathlib import Path

import pandas as pd
from sentence_transformers import SentenceTransformer


# ---------- Configuration ----------
BASE_DIR = Path(__file__).resolve().parent
MOVIES_CSV = BASE_DIR / "tmdb_5000_movies.csv"
CREDITS_CSV = BASE_DIR / "tmdb_5000_credits.csv"
OUTPUT_DB = BASE_DIR / "tmdb_movie_vector_db.db"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
BATCH_SIZE = 64
EMBEDDING_DIM = 384


# ---------- Helpers ----------
def parse_jsonish(value):
    """Parse TMDB CSV JSON-like fields safely into Python objects."""
    if value is None or value == "":
        return []
    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, (list, dict)) else []
    except (json.JSONDecodeError, TypeError):
        try:
            parsed = ast.literal_eval(value)
            return parsed if isinstance(parsed, (list, dict)) else []
        except (ValueError, SyntaxError):
            return []


def names_from_json(value, key="name"):
    items = parse_jsonish(value)
    if not isinstance(items, list):
        return []
    return [
        str(item.get(key, "")).strip()
        for item in items
        if isinstance(item, dict) and item.get(key)
    ]


def make_plot_text(row):
    parts = [
        f"Movie title: {row.get('title', '')}",
        f"Original title: {row.get('original_title', '')}",
        f"Tagline: {row.get('tagline', '')}",
        f"Plot overview: {row.get('overview', '')}",
    ]
    return "\n".join(p for p in parts if p.split(": ", 1)[-1].strip())


def make_vibe_text(row):
    genres = ", ".join(names_from_json(row.get("genres", "")))
    keywords = ", ".join(names_from_json(row.get("keywords", "")))
    companies = ", ".join(names_from_json(row.get("production_companies", "")))
    countries = ", ".join(names_from_json(row.get("production_countries", "")))
    languages = ", ".join(names_from_json(row.get("spoken_languages", "")))

    parts = [
        f"Title: {row.get('title', '')}",
        f"Genres: {genres}",
        f"Keywords: {keywords}",
        f"Original language: {row.get('original_language', '')}",
        f"Spoken languages: {languages}",
        f"Production companies: {companies}",
        f"Production countries: {countries}",
        f"Tagline: {row.get('tagline', '')}",
        f"Overview: {row.get('overview', '')}",
    ]
    return "\n".join(p for p in parts if p.split(": ", 1)[-1].strip())


def make_quotes_proxy_text(row, credits_row):
    """
    TMDB 5000 has no dialogue/quotes field.
    This is a searchable narrative proxy, not actual movie quotes.
    Includes title, tagline, overview, cast names, and selected crew names.
    """
    cast = names_from_json(credits_row.get("cast", ""), "name")[:12]
    crew = names_from_json(credits_row.get("crew", ""), "name")[:8]
    parts = [
        f"Movie: {row.get('title', '')}",
        f"Tagline: {row.get('tagline', '')}",
        f"Story: {row.get('overview', '')}",
        f"Cast: {', '.join(cast)}",
        f"Crew: {', '.join(crew)}",
    ]
    return "\n".join(p for p in parts if p.split(": ", 1)[-1].strip())


def quote_ident(name):
    return '"' + name.replace('"', '""') + '"'


def create_source_tables(conn, movies_df, credits_df):
    cur = conn.cursor()

    # Preserve every CSV field as TEXT; ID columns are INTEGER for joins.
    movie_defs = []
    for col in movies_df.columns:
        if col == "id":
            movie_defs.append(f'{quote_ident(col)} INTEGER PRIMARY KEY')
        else:
            movie_defs.append(f'{quote_ident(col)} TEXT')
    cur.execute(
        f'CREATE TABLE tmdb_movies_source ({", ".join(movie_defs)})'
    )

    credit_defs = []
    for col in credits_df.columns:
        if col == "movie_id":
            credit_defs.append(f'{quote_ident(col)} INTEGER PRIMARY KEY')
        else:
            credit_defs.append(f'{quote_ident(col)} TEXT')
    cur.execute(
        f'CREATE TABLE tmdb_credits_source ('
        f'{", ".join(credit_defs)}, '
        f'FOREIGN KEY ("movie_id") REFERENCES tmdb_movies_source("id"))'
    )

    movie_values = []
    for _, row in movies_df.iterrows():
        movie_values.append(tuple(
            int(row[col]) if col == "id" else str(row[col])
            for col in movies_df.columns
        ))
    cur.executemany(
        f'INSERT INTO tmdb_movies_source '
        f'({", ".join(quote_ident(c) for c in movies_df.columns)}) '
        f'VALUES ({",".join("?" for _ in movies_df.columns)})',
        movie_values,
    )

    credit_values = []
    for _, row in credits_df.iterrows():
        credit_values.append(tuple(
            int(row[col]) if col == "movie_id" else str(row[col])
            for col in credits_df.columns
        ))
    cur.executemany(
        f'INSERT INTO tmdb_credits_source '
        f'({", ".join(quote_ident(c) for c in credits_df.columns)}) '
        f'VALUES ({",".join("?" for _ in credits_df.columns)})',
        credit_values,
    )

    cur.execute("""
        CREATE VIEW movie_catalog AS
        SELECT m.*, c.cast AS cast_json, c.crew AS crew_json
        FROM tmdb_movies_source m
        LEFT JOIN tmdb_credits_source c ON c.movie_id = m.id
    """)

    cur.execute("CREATE INDEX idx_tmdb_movie_title ON tmdb_movies_source(title)")
    cur.execute("CREATE INDEX idx_tmdb_movie_release ON tmdb_movies_source(release_date)")
    conn.commit()


def create_vector_tables(conn):
    cur = conn.cursor()
    for table in ("plot_vectors", "vibe_vectors", "quotes_vectors"):
        cur.execute(f"""
            CREATE TABLE {table} (
                movie_id INTEGER PRIMARY KEY,
                vector BLOB NOT NULL,
                embedding_dim INTEGER NOT NULL,
                text_source TEXT NOT NULL,
                FOREIGN KEY (movie_id) REFERENCES tmdb_movies_source(id)
            )
        """)
    conn.commit()


def encode_and_insert(conn, model, table, movie_ids, texts):
    cur = conn.cursor()
    total = len(texts)

    for start in range(0, total, BATCH_SIZE):
        end = min(start + BATCH_SIZE, total)
        batch_texts = texts[start:end]
        batch_ids = movie_ids[start:end]

        embeddings = model.encode(
            batch_texts,
            batch_size=BATCH_SIZE,
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )

        records = []
        for movie_id, vector, source_text in zip(batch_ids, embeddings, batch_texts):
            records.append((
                int(movie_id),
                vector.astype("float32").tobytes(),
                int(vector.shape[0]),
                source_text,
            ))

        cur.executemany(
            f"INSERT INTO {table} (movie_id, vector, embedding_dim, text_source) "
            "VALUES (?, ?, ?, ?)",
            records,
        )
        conn.commit()
        print(f"{table}: embedded {end}/{total}")


def validate_database(conn, expected_rows):
    cur = conn.cursor()
    print("\n--- Validation ---")

    print("Integrity:", cur.execute("PRAGMA integrity_check").fetchone()[0])

    fk_errors = cur.execute("PRAGMA foreign_key_check").fetchall()
    print("Foreign-key errors:", len(fk_errors))

    for table in (
        "tmdb_movies_source",
        "tmdb_credits_source",
        "plot_vectors",
        "vibe_vectors",
        "quotes_vectors",
    ):
        count = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table}: {count} rows")

    for table in ("plot_vectors", "vibe_vectors", "quotes_vectors"):
        missing = cur.execute(f"""
            SELECT COUNT(*)
            FROM tmdb_movies_source m
            LEFT JOIN {table} v ON v.movie_id = m.id
            WHERE v.movie_id IS NULL
        """).fetchone()[0]

        orphan = cur.execute(f"""
            SELECT COUNT(*)
            FROM {table} v
            LEFT JOIN tmdb_movies_source m ON m.id = v.movie_id
            WHERE m.id IS NULL
        """).fetchone()[0]

        dims = cur.execute(
            f"SELECT COUNT(*) FROM {table} WHERE embedding_dim != ?",
            (EMBEDDING_DIM,),
        ).fetchone()[0]

        print(f"{table}: missing movie vectors={missing}, orphan vectors={orphan}, "
              f"wrong dimensions={dims}")

    print("Expected source rows:", expected_rows)


def main():
    if not MOVIES_CSV.exists():
        raise FileNotFoundError(f"Missing source file: {MOVIES_CSV}")
    if not CREDITS_CSV.exists():
        raise FileNotFoundError(f"Missing source file: {CREDITS_CSV}")

    print("Reading source CSVs...")
    movies_df = pd.read_csv(MOVIES_CSV, dtype=str, keep_default_na=False)
    credits_df = pd.read_csv(CREDITS_CSV, dtype=str, keep_default_na=False)

    required_movie_cols = {"id", "title", "overview"}
    required_credit_cols = {"movie_id", "cast", "crew"}

    if not required_movie_cols.issubset(movies_df.columns):
        raise ValueError(f"Movies CSV missing columns: {required_movie_cols - set(movies_df.columns)}")
    if not required_credit_cols.issubset(credits_df.columns):
        raise ValueError(f"Credits CSV missing columns: {required_credit_cols - set(credits_df.columns)}")

    movies_df["id"] = movies_df["id"].astype(int)
    credits_df["movie_id"] = credits_df["movie_id"].astype(int)

    if movies_df["id"].duplicated().any():
        raise ValueError("Duplicate movie IDs in movies CSV. Resolve before building.")
    if credits_df["movie_id"].duplicated().any():
        raise ValueError("Duplicate movie_id values in credits CSV. Resolve before building.")

    movie_id_set = set(movies_df["id"])
    credits_id_set = set(credits_df["movie_id"])
    if movie_id_set != credits_id_set:
        print("Warning: source ID sets differ.")
        print("Movies without credits:", len(movie_id_set - credits_id_set))
        print("Credits without movies:", len(credits_id_set - movie_id_set))

    credits_by_id = credits_df.set_index("movie_id").to_dict(orient="index")
    movie_ids = movies_df["id"].tolist()

    plot_texts = [make_plot_text(row) for _, row in movies_df.iterrows()]
    vibe_texts = [make_vibe_text(row) for _, row in movies_df.iterrows()]
    quote_texts = [
        make_quotes_proxy_text(row, credits_by_id.get(int(row["id"]), {}))
        for _, row in movies_df.iterrows()
    ]

    if OUTPUT_DB.exists():
        OUTPUT_DB.unlink()
    conn = sqlite3.connect(OUTPUT_DB)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")

    try:
        print("Creating source tables and preserving CSV columns...")
        create_source_tables(conn, movies_df, credits_df)
        create_vector_tables(conn)

        print(f"Loading embedding model: {MODEL_NAME}")
        model = SentenceTransformer(MODEL_NAME)

        encode_and_insert(conn, model, "plot_vectors", movie_ids, plot_texts)
        encode_and_insert(conn, model, "vibe_vectors", movie_ids, vibe_texts)
        encode_and_insert(conn, model, "quotes_vectors", movie_ids, quote_texts)

        validate_database(conn, len(movies_df))
    finally:
        conn.close()

    print(f"\nFinished database: {OUTPUT_DB}")


if __name__ == "__main__":
    main()
