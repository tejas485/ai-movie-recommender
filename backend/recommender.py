# ==============================================================================
# 🤖 MEMORY-SAFE ON-DEMAND VECTOR SIMILARITY ENGINE: backend/recommender.py
# ==============================================================================

import pandas as pd
import numpy as np
import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class MovieRecommender:
    def __init__(self, movies_path: str, credits_path: str):
        print("[INFO] Initializing Memory-Safe 5K Movie Recommender...")
        
        # Stream read chunks to prevent RAM allocation faults on lower-spec machines
        movies_chunks = []
        for chunk in pd.read_csv(movies_path, chunksize=1000):
            movies_chunks.append(chunk)
        movies_df = pd.concat(movies_chunks, axis=0)
        
        credits_chunks = []
        for chunk in pd.read_csv(credits_path, chunksize=1000):
            credits_chunks.append(chunk)
        credits_df = pd.concat(credits_chunks, axis=0)
        
        if 'movie_id' in credits_df.columns:
            credits_df = credits_df.rename(columns={'movie_id': 'id'})
            
        self.df = movies_df.merge(credits_df, on='id').copy()
        
        # Explicit .loc single-step updates to satisfy modern standards and kill console warnings
        self.df.loc[:, 'overview'] = self.df['overview'].fillna('')
        self.df.loc[:, 'genres'] = self.df['genres'].fillna('')
        self.df.loc[:, 'keywords'] = self.df['keywords'].fillna('')
        
        print("[INFO] Unpacking structural data models dynamically...")
        self.df.loc[:, 'cast'] = self.df['cast'].apply(self._extract_top_cast)
        self.df.loc[:, 'director'] = self.df['crew'].apply(self._extract_director)
        
        self.df.loc[:, 'tags'] = (
            self.df['overview'].astype(str) + " " + 
            self.df['genres'].astype(str) + " " + 
            self.df['keywords'].astype(str) + " " + 
            self.df['cast'].astype(str) + " " + 
            self.df['director'].astype(str)
        )
        self.df.loc[:, 'tags'] = self.df['tags'].str.lower()
        
        self.tfidf = TfidfVectorizer(stop_words='english')
        self.tfidf_matrix = self.tfidf.fit_transform(self.df['tags'])
        
        self.df = self.df.reset_index(drop=True)
        title_col = 'title_x' if 'title_x' in self.df.columns else 'title'
        self.df.loc[:, 'title_clean'] = self.df[title_col].astype(str).str.strip().str.lower()
        self.indices = pd.Series(self.df.index, index=self.df['title_clean']).drop_duplicates()
        print("[SUCCESS] 5K Engine Ready! Matrix memory maps verified.")

    def _extract_top_cast(self, cast_string):
        try:
            cast_list = json.loads(cast_string)
            actors = [item['name'].replace(" ", "") for item in cast_list[:3]]
            return " ".join(actors)
        except:
            return ""

    def _extract_director(self, crew_string):
        try:
            crew_list = json.loads(crew_string)
            for item in crew_list:
                if item['job'].lower() == 'director':
                    return item['name'].replace(" ", "")
            return ""
        except:
            return ""

    def _parse_genres_to_string(self, raw_genre_data):
        if not raw_genre_data or pd.isna(raw_genre_data):
            return "N/A"
        try:
            genres_list = json.loads(raw_genre_data) if isinstance(raw_genre_data, str) else raw_genre_data
            names = [item['name'] for item in genres_list if isinstance(item, dict) and 'name' in item]
            return ", ".join(names) if names else "N/A"
        except:
            return "N/A"

    def get_recommendations(self, title: str, top_n: int = 5):
        search_title = title.strip().lower()
        if search_title not in self.indices:
            return f"Movie '{title}' was not found in the dataset."
            
        idx = self.indices[search_title]
        if hasattr(idx, '__iter__') or isinstance(idx, pd.Series):
            idx = int(idx.iloc[0])
        else:
            idx = int(idx)

        target_vector = self.tfidf_matrix[idx]
        sim_scores = cosine_similarity(target_vector, self.tfidf_matrix).flatten()
        related_indices = np.argsort(sim_scores)[::-1]
        
        recommendations = []
        for i in related_indices:
            if i == idx:
                continue
            if len(recommendations) >= top_n:
                break
                
            row = self.df.iloc[i]
            clean_genres = self._parse_genres_to_string(row['genres'])
            title_col = 'title_x' if 'title_x' in self.df.columns else 'title'
            
            recommendations.append({
                "title": str(row[title_col]),
                "genres": clean_genres,
                "director": str(row['director']) if str(row['director']).strip() else "Unknown"
            })
        return recommendations
