# ==============================================================================
# AI Movie Recommender API - Flutter-compatible backend
# ==============================================================================

from typing import Any, Dict, List
import sys

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from recommender import MovieRecommender
import uvicorn


app = FastAPI(title="AI Movie Recommender API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ai_engine = None

try:
    print("\n[STARTUP] Loading 5K Recommender System Datasets... Please wait.")
    ai_engine = MovieRecommender(
        "tmdb_5000_movies.csv",
        "tmdb_5000_credits.csv",
    )
    print("[SUCCESS] 5K Engine instantiated flawlessly and ready for queries.\n")
except Exception as e:
    print(f"\n[ERROR] The recommender failed to boot: {e}")
    sys.exit(1)


class RecommendationRequest(BaseModel):
    history: List[Dict[str, str]] = Field(default_factory=list)
    user_query: str = Field(..., min_length=1)
    top_n: int = Field(default=10, ge=1, le=50)


@app.get("/")
def root():
    return {
        "service": "AI Movie Recommender API",
        "status": "running",
        "endpoints": ["/health", "/status", "/recommend", "/api/recommendations"],
    }


@app.get("/health")
def health():
    return {
        "status": "healthy" if ai_engine is not None else "unavailable",
        "ready": ai_engine is not None,
    }


@app.get("/status")
def get_status():
    return {"ready": ai_engine is not None}


@app.get("/recommend")
def recommend(title: str, top_n: int = 5):
    if ai_engine is None:
        raise HTTPException(status_code=503, detail="Recommender engine is not initialized.")
    if not title.strip():
        raise HTTPException(status_code=400, detail="Title parameter is required.")

    results = ai_engine.get_recommendations(title.strip(), top_n=top_n)
    if isinstance(results, str):
        raise HTTPException(status_code=404, detail=results)
    return results


@app.post("/api/recommendations")
def api_recommendations(request: RecommendationRequest):
    if ai_engine is None:
        raise HTTPException(status_code=503, detail="Recommender engine is not initialized.")

    query = request.user_query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="user_query must not be empty.")

    # This CSV recommender accepts a movie title/query, not conversational context.
    # The history field is accepted for Flutter compatibility but is not used here.
    results = ai_engine.get_recommendations(query, top_n=request.top_n)

    if isinstance(results, str):
        raise HTTPException(status_code=404, detail=results)

    if results is None:
        return []

    if isinstance(results, list):
        return results

    # Keep the response JSON-compatible if the recommender returns another
    # iterable/container type.
    try:
        return list(results)
    except TypeError:
        return results


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)
