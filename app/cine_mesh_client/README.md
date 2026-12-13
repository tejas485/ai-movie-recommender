# 🎬 Cinema AI Mesh
### AI Movie Recommendation Prototype | Flutter · FastAPI · Python · TMDB

<p align="center">
  A cross-platform movie discovery interface connected to a Python recommendation backend.
</p>

> **Project Status: Prototype / Foundational Demonstration**
>
> Cinema AI Mesh is an early prototype developed as a foundation for a larger AI-powered movie recommendation and conversational discovery system. It demonstrates the frontend, backend, recommendation pipeline, and API integration before progressing toward the more advanced main project.

---

## 📌 Project Overview

Cinema AI Mesh explores how users can discover movies through an AI-oriented chat interface instead of relying entirely on traditional search filters.

The project combines a Flutter frontend with a Python FastAPI backend and a movie recommendation engine built around the TMDB 5000 dataset.

The prototype establishes the core architecture for a future system capable of understanding richer user preferences, conversational context, and more flexible movie discovery requests.

## 🎯 Project Objectives

- Build a modern, chat-oriented movie discovery interface.
- Connect a Flutter application to a Python REST API.
- Develop a movie recommendation pipeline using a structured movie dataset.
- Experiment with AI-assisted query processing and recommendation workflows.
- Explore vectorization and SQLite-based movie data storage.
- Establish a foundation for a more advanced conversational recommendation system.

## ✨ Features

### 🎨 Flutter Frontend

- Modern dark-themed cinema-inspired UI.
- Gradient branding and custom visual styling.
- Session entry screen with Gemini API key input.
- Chat-style user and assistant message presentation.
- Movie discovery through conversational-style input.
- Recommendation result display and movie carousel components.
- Modular Flutter architecture separating screens, widgets, models, and services.
- Cross-platform Flutter project structure.

### 🧠 Movie Recommendation Backend

- Python-based movie recommendation engine.
- FastAPI REST backend.
- TMDB 5000 movie dataset integration.
- CSV-based movie and credits data processing.
- Movie-title-based recommendation requests.
- Configurable recommendation result count.
- Structured JSON responses for frontend consumption.

### 🔌 API Integration

- Flutter-to-FastAPI communication.
- HTTP-based recommendation requests.
- JSON request and response handling.
- CORS support for cross-origin frontend requests.
- Backend status and health-check endpoints.
- Interactive API documentation through Swagger UI.

### 🗃️ Data & Vector Database Experiments

- TMDB movie metadata processing.
- SQLite-based movie vector database.
- Dedicated vector database generation script.
- Semantic embedding experiments using Sentence Transformers.
- Multiple vector representations for movie metadata and discovery experiments.

> The vector database generation workflow is included as part of the project's data-processing experiments. The currently demonstrated recommendation API also uses the CSV-based recommendation engine; the SQLite vector database should not be interpreted as a fully integrated production retrieval pipeline.

### 🧪 Experimental AI Integration

- Gemini API key entry through the frontend.
- Experimental AI-assisted query processing.
- Exploration of natural-language movie discovery.
- Initial groundwork for future conversational recommendation capabilities.

**Note:** Gemini integration and natural-language interpretation are experimental in this prototype and require compatible model configuration and further development. The current recommendation engine does not yet provide reliable, open-ended conversational understanding.

---

## 🖼️ Application Screenshots

Screenshots below document the prototype's UI, API communication, and development/testing process.

### 1. Application Entry Screen

<!-- Add screenshot: docs/screenshots/landing-screen.png -->

<img width="1920" height="1080" alt="Screenshot 2026-12-12 211040" src="https://github.com/user-attachments/assets/5735b791-1def-45f6-b73f-e7769901f6b9" />


*Initial application screen with the Cinema AI Mesh branding and session entry interface.*

### 2. Chat Interface

<!-- Add screenshot: docs/screenshots/chat-interface.png -->

<img width="1920" height="1080" alt="Screenshot 2026-12-13 191803" src="https://github.com/user-attachments/assets/f90ed722-1206-4a20-bb74-db1aeaa0f8c0" />


*Chat-oriented interface for entering movie discovery requests.*

### 3. Movie Discovery & Recommendation Flow

<!-- Add screenshot: docs/screenshots/recommendation-flow.png -->

![Movie Recommendation Flow](docs/screenshots/recommendation-flow.png)

*Prototype interaction demonstrating user input and recommendation request handling.*

### 4. Recommendation Results

<!-- Add screenshot: docs/screenshots/recommendation-results.png -->

<img width="1882" height="441" alt="Screenshot 2026-12-12 225640" src="https://github.com/user-attachments/assets/e144126f-3e2e-4587-a03e-016efb8aa89d" /><img width="891" height="255" alt="Screenshot 2026-12-12 153127" src="https://github.com/user-attachments/assets/7738eebd-a3bf-49a0-9111-dc4a4e8692fc" />



*Example movie recommendations returned by the backend.*

### 5. Backend API Testing

<!-- Add screenshot: docs/screenshots/api-testing.png -->
![Uploading Screenshot 2026-12-12 153127.png…]()

![FastAPI API Testing](docs/screenshots/api-testing.png)

*Backend API testing and endpoint validation.*

### 6. Backend Runtime

<!-- Add screenshot: docs/screenshots/backend-runtime.png -->

![FastAPI Backend Runtime](docs/screenshots/backend-runtime.png)

*FastAPI server startup and request processing through Uvicorn.*

---

## 🏗️ Architecture

```text
┌─────────────────────────────────────────┐
│            Flutter Frontend            │
│                                         │
│  Chat Screen · Message Input · Widgets  │
│  Movie Carousel · Recommendation UI     │
└────────────────────┬────────────────────┘
                     │
                     │ HTTP / JSON
                     ▼
┌─────────────────────────────────────────┐
│            FastAPI Backend             │
│                                         │
│  REST API · Request Validation         │
│  Recommendation Endpoint · CORS         │
└────────────────────┬────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────┐
│       Movie Recommendation Engine      │
│                                         │
│  TMDB 5000 CSV Dataset                 │
│  Movie Metadata · Recommendation Logic  │
└─────────────────────────────────────────┘

Additional Data Preparation:
TMDB Metadata → Embeddings → SQLite Vector DB
```

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | Flutter |
| Programming Language | Dart |
| Backend | Python |
| API Framework | FastAPI |
| ASGI Server | Uvicorn |
| Movie Dataset | TMDB 5000 |
| Data Processing | Pandas, NumPy |
| Database Experiment | SQLite |
| Embeddings | Sentence Transformers |
| AI Integration Experiment | Google Gemini API |
| API Communication | HTTP / REST / JSON |

## 📂 Project Structure

```text
ai-movie-recommender/
│
├── app/
│   └── cine_mesh_client/
│       ├── lib/
│       │   ├── main.dart
│       │   ├── features/
│       │   │   ├── screens/
│       │   │   │   └── movie_chat_screen.dart
│       │   │   ├── services/
│       │   │   │   └── recommendation_service.dart
│       │   │   └── widgets/
│       │   │       ├── chat_bubble_widget.dart
│       │   │       ├── message_input_bar_widget.dart
│       │   │       └── movie_carousel_widget.dart
│       │   └── models/
│       │       └── movie_model.dart
│       │
│       ├── pubspec.yaml
│       └── README.md
│
├── backend/
│   ├── main.py
│   ├── recommender.py
│   ├── build_tmdb_vector_db.py
│   ├── url_generator.py
│   ├── requirements.txt
│   ├── tmdb_5000_movies.csv
│   ├── tmdb_5000_credits.csv
│   └── tmdb_movie_vector_db.db
│
├── docs/
│   └── screenshots/
│
├── .gitignore
└── README.md
```

## 🚀 Getting Started

### Prerequisites

- Python 3.10+ recommended
- Flutter SDK
- Dart SDK (bundled with Flutter)
- Git
- Google Gemini API key (for the experimental AI integration)

### 1. Clone the Repository

```powershell
git clone https://github.com/tejas485/ai-movie-recommender.git
cd ai-movie-recommender
```

### 2. Set Up the Backend

```powershell
cd backend

python -m venv venv

.\venv\Scripts\Activate.ps1

python -m pip install --upgrade pip

pip install -r requirements.txt
```

### 3. Start the FastAPI Server

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8080
```

The backend should now be available at:

- API Root: http://127.0.0.1:8080/
- Health Check: http://127.0.0.1:8080/health
- Status: http://127.0.0.1:8080/status
- Swagger API Documentation: http://127.0.0.1:8080/docs

### 4. Set Up the Flutter Application

Open a second PowerShell terminal:

```powershell
cd app/cine_mesh_client

flutter pub get

flutter run
```

For Flutter Web:

```powershell
flutter run -d chrome
```

### 5. Configure the Backend URL

Depending on the environment, the frontend may need a different backend address.

| Environment | Backend URL |
|---|---|
| Flutter Web / Desktop on same PC | `http://127.0.0.1:8080` |
| Android Emulator | `http://10.0.2.2:8080` |
| Physical Android Device | `http://YOUR_PC_IP:8080` |

Ensure the backend is running and accessible before sending recommendation requests.

---

## 🔗 API Overview

### Health Check

```http
GET /health
```

### Backend Status

```http
GET /status
```

### Movie Recommendation

```http
GET /recommend?title=Avatar
```

### Recommendation Request

```http
POST /api/recommendations
Content-Type: application/json
```

Example request:

```json
{
  "history": [],
  "user_query": "Avatar",
  "top_n": 10
}
```

The backend processes the request and returns recommendation results in JSON format for the frontend.

---

## 🧭 Prototype vs. Main Project

Cinema AI Mesh represents an initial implementation and architectural experiment rather than the final recommendation system.

| Area | Prototype | Intended Main Project |
|---|---|---|
| User Interface | Chat-style Flutter interface | More advanced conversational experience |
| Recommendation | Dataset-driven movie recommendations | Richer preference-aware recommendation |
| Query Understanding | Basic movie query handling; experimental Gemini integration | Deeper natural-language interpretation |
| Context | Basic request structure | Meaningful conversation context and history |
| Data | TMDB 5000 dataset | Expanded and refined recommendation knowledge |
| Retrieval | CSV recommendation engine; separate vector DB experiment | More integrated semantic retrieval |
| AI Interaction | Experimental | More reliable multi-turn interaction |

The prototype provides the groundwork for exploring how movie metadata, semantic representations, API-based recommendations, and conversational interfaces can be combined into a more capable AI movie discovery system.

## ⚠️ Current Limitations

- The recommendation engine is primarily dataset-driven.
- Movie-title queries are more reliable than unrestricted mood or genre prompts.
- The system may fail when the requested input is not recognized as a movie title.
- Gemini model configuration may need updating to match currently supported API models.
- The experimental AI query-processing path is not yet robust.
- The SQLite vector database generation workflow is not necessarily used by the current recommendation API.
- This project is a prototype and is not intended as a production-ready recommendation service.

These limitations are part of the development journey and help define the next stage of the main project.

## 🔮 Future Development

- Integrate semantic retrieval into the active recommendation pipeline.
- Improve natural-language query understanding.
- Support movie discovery by mood, theme, narrative, and user preferences.
- Implement meaningful multi-turn conversational memory.
- Improve recommendation ranking and relevance.
- Expand movie metadata and vector representations.
- Strengthen API error handling and frontend feedback.
- Add automated tests and deployment configuration.
- Develop a more advanced successor recommendation engine.

## 🎓 Project Purpose

This project demonstrates an early-stage implementation of an AI-oriented movie recommendation application using Flutter, Python, FastAPI, and structured movie data.

It represents the foundational prototype and experimentation phase of a larger AI movie recommendation project, with an emphasis on frontend/backend integration, recommendation logic, data preparation, and future conversational AI capabilities.

## 👨‍💻 Developer

**Tejas Mali**

AI & Data Science | Flutter | Python | FastAPI | Machine Learning | AI Applications

GitHub: [@tejas485](https://github.com/tejas485)

## 📄 Dataset Attribution

This project uses the TMDB 5000 Movie Dataset for movie metadata and recommendation experiments.

Dataset source: [The Movie Database (TMDB)](https://www.themoviedb.org/)

This project is an educational and experimental prototype and is not affiliated with or endorsed by TMDB.

---

*Cinema AI Mesh — A prototype on the path toward more conversational and context-aware AI movie discovery.*
