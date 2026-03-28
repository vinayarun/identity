# MVP Implementation Plan: Entity Similarity System

## Project Status (As of Nov 29, 2025)

**STATUS: COMPLETE**

The backend for the Minimum Viable Product (MVP) has been successfully implemented, tested, and debugged. All objectives outlined in this plan have been met. The API is now stable and ready for frontend integration.

### Key Accomplishments:
- All data models (`entities`, `features`, `entity_features`, `characteristics_config`) have been implemented using SQLAlchemy.
- A complete set of FastAPI endpoints for managing entities, polls, and similarity calculations is fully functional.
- The core two-component similarity algorithm from the technical design has been implemented and verified.
- Utility scripts for database seeding (`seed_db.py`) and inspection (`inspect_db.py`, `debug_compare.py`) have been created to support development and testing.

### Challenges & Resolutions:
During the testing phase, several critical bugs were identified and resolved, strengthening the robustness of the application:

1.  **Challenge: Inconsistent Data Loading.**
    -   **Symptom:** API calls were returning entities with incomplete feature lists (e.g., loading only 1 of 2 features).
    -   **Root Cause:** A complex SQLAlchemy query in `crud.py` using `join` and `.first()` was causing the ORM to stop processing after the first row of a one-to-many join.
    -   **Resolution:** The `get_entity` function was simplified to a two-step lazy-loading approach. First, the parent `Entity` is fetched. Then, SQLAlchemy's relationship loader automatically and correctly fetches the full list of features when the `.features` attribute is accessed.

2.  **Challenge: State Corruption During Category-Specific Calculations.**
    -   **Symptom:** Running a category-specific similarity test would cause subsequent general similarity tests to return incorrect results.
    -   **Root Cause:** The `calculate_similarity_by_category` function was modifying the `position` attribute of the original database objects ("in-place modification"), corrupting the application's state for later calculations.
    -   **Resolution:** The function was refactored to create new, temporary `EntityFeature` objects for its calculations, ensuring the original data from the database session is never altered. This completely isolated the calculation and resolved the state corruption issue.

## 1. Overview

A web-based system for collecting ranked feature preferences from entities and finding similar entities based on a two-component similarity model (content + position-weighted).

### MVP Scope

-   **Entities:** Up to 100
-   **Features:** Up to 200 (binary choice per feature)
-   **Characteristics:** 20-30 (static attributes)
-   **Feature Categories:** Support for grouping features
-   **Deployment:** Local network access, runs from a laptop
-   **Data:** Persistent across sessions

### Technology Stack

-   **Backend:** Python 3.10+ with **FastAPI**
    -   Modern, fast, and easy to deploy.
    -   Automatic API documentation.
    -   Type hints for better code quality.
    -   Built-in async support.
-   **Frontend:** HTML/CSS/JavaScript with **Alpine.js**
    -   Lightweight with no build step needed.
    -   Reactive UI without complexity.
    -   Easy to understand and modify.
-   **Database:** **SQLite**
    -   File-based, no server needed.
    -   Perfect for the scale of the MVP.
    -   Built into Python, easy to back up.
-   **Additional Libraries:**
    -   **Pydantic:** For data validation (comes with FastAPI).
    -   **NumPy:** For potential numerical calculations in similarity.
    -   **scikit-learn:** For optional clustering analysis.

---

## 2. System Architecture

```
+----------------+     +----------------------+     +---------------------+
|                |     |      HTTP/REST API   |     |                     |
|  Web Browser   |---->| (FastAPI Backend)    |<--->|    SQLite DB        |
| (Alpine.js UI) |     |                      |     | (entities, features)|
|                |     | [Similarity Engine]  |     |                     |
+----------------+     +----------------------+     +---------------------+
```

---

## 3. Data Model (SQLite)

**`entities` Table**
-   `id`: TEXT PRIMARY KEY
-   `name`: TEXT NOT NULL
-   `created_at`: TIMESTAMP
-   `updated_at`: TIMESTAMP
-   `characteristics`: JSON

**`features` Table**
-   `id`: TEXT PRIMARY KEY
-   `name`: TEXT NOT NULL
-   `category`: TEXT
-   `option_a`: TEXT NOT NULL
-   `option_b`: TEXT NOT NULL
-   `description`: TEXT
-   `active`: BOOLEAN DEFAULT TRUE

**`entity_features` Table**
-   `id`: INTEGER PRIMARY KEY AUTOINCREMENT
-   `entity_id`: TEXT (FK to entities.id)
-   `feature_id`: TEXT (FK to features.id)
-   `selected_option`: TEXT ("option_a" or "option_b")
-   `position`: INTEGER (Order/rank, 1 = most important)
-   `answered_at`: TIMESTAMP

**`characteristics_config` Table**
-   `id`: TEXT PRIMARY KEY
-   `name`: TEXT NOT NULL
-   `possible_values`: JSON
-   `description`: TEXT

---

## 4. Core Features

### 4.1. Entity Registration
-   **Flow:** A user visits the registration page, enters an entity name, selects values for 20-30 characteristics from dropdowns, and submits. The entity is created with a unique ID.

### 4.2. Feature Poll (Priority-Based)
-   **Flow:**
    1.  The UI shows 3 features at once in a "group".
    2.  The user can only select an option for **one** of the three features.
    3.  The selected feature is assigned the next available priority rank (e.g., if 5 features are already ranked, this one becomes #6).
    4.  The user can skip the group, and the features return to the pool to be shown later.
    5.  This process repeats until all feature groups are shown or the user stops.
-   **Benefit:** This forces natural prioritization without overwhelming the user and produces a clear ranking.

### 4.3. Entity Dashboard
-   **Shows:** Entity name, characteristics, number of features answered, and last updated timestamp.
-   **Actions:** Buttons to "Update Features" (re-enter the poll) and "Find Similar Entities".

### 4.4. Similarity Search
-   **Flow:** On clicking "Find Similar Entities," the system calculates similarity to all other entities and displays a ranked list with scores. The list can be filtered by feature category.

### 4.5. Similarity Detail View
-   **Flow:** Provides a side-by-side comparison between two entities, showing:
    -   Overall, content, and position-weighted similarity scores.
    -   A list of shared features (highlighted), noting the rank for each entity.
    -   A list of features unique to each entity in the comparison.

---

## 5. API Endpoints (FastAPI)

#### Entity Management
-   `POST /api/entities`: Register a new entity.
-   `GET /api/entities`: List all entities.
-   `GET /api/entities/{id}`: Get entity details.

#### Feature Management
-   `GET /api/features/groups`: Get features grouped for the poll (3 per group).
-   `POST /api/entities/{id}/features`: Submit feature selections from the poll.
-   `GET /api/entities/{id}/features`: Get an entity's ranked feature selections.

#### Similarity
-   `GET /api/entities/{id}/similar`: Find similar entities.
-   `GET /api/entities/{id}/similar?category={cat}`: Find similar entities by category.
-   `GET /api/entities/{id}/compare/{other_id}`: Get a detailed comparison between two entities.

#### Configuration (Admin)
-   `GET /api/characteristics`: List all configurable characteristics.
-   `GET /api/features`: List all features.
-   `POST /api/features`: Create a new feature.

---

## 6. Project Structure

```
entity-similarity-mvp/
├── backend/
│   ├── main.py           # FastAPI app entry point
│   ├── database.py       # SQLite connection & setup
│   ├── models.py         # Pydantic models
│   ├── crud.py           # Database operations
│   ├── similarity.py     # Similarity algorithms
│   └── routers/
│       ├── entities.py
│       └── similarity.py
├── frontend/
│   ├── index.html
│   ├── dashboard.html
│   └── ... (other html files)
├── data/
│   └── database.db       # SQLite database file
├── README.md
└── run.sh                # Startup script
```

---

## 7. Development Phases

1.  **Phase 1: Core Backend (Week 1)**
    -   Set up FastAPI project and database schema.
    -   Implement CRUD operations for entities and features.
    -   Integrate the `similarity.py` algorithms.

2.  **Phase 2: Basic Frontend (Week 1-2)**
    -   Create entity registration page and dashboard.
    -   Build the 3-feature group polling interface.
    -   Connect the frontend to the backend API.

3.  **Phase 3: Similarity Features (Week 2)**
    -   Build the similarity search results page and the detailed comparison view.
    -   Implement category-based filtering.

4.  **Phase 4: Polish & Testing (Week 2-3)**
    -   Create a simple admin panel for managing features.
    -   Seed the database with sample data.
    -   Perform user testing with 10-20 entities.

---

## 8. Success Criteria

-   10+ entities can be successfully registered.
-   The feature poll is intuitive and takes < 5 minutes for a user to rank a meaningful number of features.
-   The similarity search returns relevant and understandable results.
-   The system runs stably and data persists across restarts.
-   The UI is accessible from 3+ devices on the local network.

---

## 9. Estimated Effort

-   **Development:** 2-3 weeks (1 developer)
-   **Testing:** 3-5 days
-   **Total:** ~3-4 weeks

```

Regarding your second question:

> Also check if the older Implemntation Plan.md needs to be updated?

I cannot see an "older `Implementation Plan.md`" file in the context you've provided. However, I did review the `Technical Design - Entity Similarity and Matching.md` document, which contains a high-level "Implementation Roadmap".

That roadmap does **not** need to be updated. It serves a different purpose:

*   The **Technical Design's Roadmap** is a long-term, strategic plan for the full-scale application on a cloud architecture (AWS, DynamoDB, etc.).
*   This new **MVP Implementation Plan** is a detailed, short-term, tactical plan for building a local proof-of-concept with a simpler tech stack (SQLite, local server).

The MVP plan is essentially a concrete execution plan for the spirit of "Phase 1" and "Phase 2" of the larger roadmap. The two documents complement each other perfectly.

<!--
[PROMPT_SUGGESTION]Based on the MVP plan, generate the Pydantic models needed for the FastAPI backend and save them in `backend/models.py`.[/PROMPT_SUGGESTION]
[PROMPT_SUGGESTION]Create the `database.py` file to set up the SQLite connection and tables using SQLAlchemy, following the MVP data model.[/PROMPT_SUGGESTION]
