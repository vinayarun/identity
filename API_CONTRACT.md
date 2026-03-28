# API Contract: Identity Platform MVP

This document serves as the single source of truth for the REST API contract between the Python (FastAPI) backend and the Android (Kotlin) client.

---

## 1. Data Models

These are the JSON objects used in API requests and responses.
All timestamps are in ISO 8601 format.

### `CharacteristicsConfig`
Represents a static attribute of an entity.
```json
{
  "id": "char_type",
  "name": "Type",
  "possible_values": ["Individual", "Professional"],
  "description": "The type of entity profile."
}
```

### `Feature`
Represents a poll/question that can be answered.
```json
{
  "id": "feat_001",
  "name": "Attribute Alpha",
  "category": "Group A",
  "option_a": "Option A1",
  "option_b": "Option A2",
  "description": "Description of attribute alpha"
}
```

### `RankedFeature`
Represents a feature that an entity has answered and ranked.
```json
{
  "feature": { ... Feature object ... },
  "selected_option": "option_a",
  "position": 1
}
```

### `Entity` (Base Response Model)
The full representation of an entity.
```json
{
  "id": "entity_unique_id_123",
  "name": "John's Profile",
  "characteristics": {
    "char_type": "Individual",
    "char_region": "North America"
  },
  "ranked_features": [
    { ... RankedFeature object ... },
    { ... RankedFeature object ... }
  ]
}
```

### `SimilarityScores`
The breakdown of a similarity calculation.
```json
{
  "overall": 0.87,
  "content": 0.82,
  "position": 0.91
}
```

### `SimilarEntity`
A summary of a similar entity, used in search results.
```json
{
  "entity_summary": {
      "id": "entity_unique_id_456",
      "name": "Sarah's Profile",
      "characteristics": { ... }
  },
  "similarity": { ... SimilarityScores object ... }
}
```

### `DetailedComparison`
A detailed side-by-side comparison between two entities.
```json
{
    "target_entity": { ... Entity object ... },
    "other_entity": { ... Entity object ... },
    "similarity": { ... SimilarityScores object ... }
}
```

---

## 2. API Endpoints

All endpoints are prefixed with `/api`.

### Entity Management

#### `POST /entities`
-   **Description:** Register a new entity.
-   **Request Body:**
    ```json
    {
      "name": "John's Profile",
      "characteristics": {
        "char_type": "Individual",
        "char_region": "North America"
      }
    }
    ```
-   **Response (201 Created):** The full `Entity` object.

#### `GET /entities/{id}`
-   **Description:** Get the full details for a single entity.
-   **Response (200 OK):** The full `Entity` object.

### Feature Polling

#### `GET /features/groups`
-   **Description:** Get a list of feature groups for the user to poll. Each group contains 3 features.
-   **Query Parameters:** `?entity_id={id}` (to exclude features already answered by the entity).
-   **Response (200 OK):**
    ```json
    [
      [ { ... Feature ... }, { ... Feature ... }, { ... Feature ... } ],
      [ { ... Feature ... }, { ... Feature ... }, { ... Feature ... } ]
    ]
    ```

#### `POST /entities/{id}/features`
-   **Description:** Submit an answer for a feature poll. This will assign the next available rank.
-   **Request Body:**
    ```json
    {
      "feature_id": "feat_001",
      "selected_option": "option_a"
    }
    ```
-   **Response (200 OK):** The updated `RankedFeature` object that was just created/ranked.

### Similarity

#### `GET /entities/{id}/similar`
-   **Description:** Find entities similar to the target entity.
-   **Query Parameters:** `?category={category_name}` (optional, to filter by feature category).
-   **Response (200 OK):** A list of `SimilarEntity` objects, sorted by `overall` similarity score.
    ```json
    [
      { ... SimilarEntity object ... },
      { ... SimilarEntity object ... }
    ]
    ```

#### `GET /entities/{id}/compare/{other_id}`
-   **Description:** Get a detailed, side-by-side comparison between two specific entities.
-   **Response (200 OK):** A `DetailedComparison` object.

### Configuration

#### `GET /characteristics`
-   **Description:** Get a list of all available characteristics and their possible values for building registration forms.
-   **Response (200 OK):** A list of `Characteristic` objects.

```

### How to Use This File

1.  **Save it:** Create `API_CONTRACT.md` in your root `identity-platform/` folder.
2.  **In VS Code:** When you need to create a Pydantic model for the response of `GET /entities/{id}/similar`, you can give Gemini the content of this file and say, "Create the Pydantic models needed to represent the `SimilarEntity` object and the `GET /entities/{id}/similar` endpoint's response."
3.  **In Android Studio:** When you need to make that same API call, you can give Gemini this file's content and say, "Using Retrofit and Kotlin, create the data classes and the API service interface needed to call the `GET /entities/{id}/similar` endpoint."

This shared context will be the perfect bridge between your two development environments.

<!--
[PROMPT_SUGGESTION]Okay, let's start with the backend. Using the API_CONTRACT.md, generate the Pydantic models and save them in `backend/models.py`.[/PROMPT_SUGGESTION]
[PROMPT_SUGGESTION]Using the API_CONTRACT.md, create the Kotlin data classes needed for the Android app.[/PROMPT_SUGGESTION]
