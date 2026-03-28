# Technical Design: Entity Similarity and Matching

## 1. Problem Statement

We need to compare and group entities (e.g., users, products, profiles) where each entity has the following properties:

1.  **Ordered Features**: A sequence of feature-value pairs. The sequence is meaningful, as features appearing earlier are more important to that entity.
2.  **Variable Quantity**: Different entities can have different numbers of features.
3.  **Variable Composition**: Entities do not necessarily share the same set of features.
4.  **Categorical Grouping**: Features can belong to categories for targeted analysis.
5.  **String Values**: Feature values can be short or long strings/sentences.

### Example Data Structure

**Entity A:**
`[("color_preference", "light tone"), ("size", "large"), ("material", "cotton")]`

**Entity B:**
`[("material", "cotton"), ("size", "large"), ("color_preference", "dark tone"), ("texture", "smooth")]`

**Entity C:**
`[("style", "modern minimalist design"), ("price_range", "budget")]`

### Goals

1.  Measure how similar two entities are to each other.
2.  Group or cluster entities that are alike.
3.  Perform category-specific comparisons and grouping.
4.  Handle entities with different feature counts, compositions, and orderings.

---

## 2. Recommended Approach: Two-Component Similarity

The final similarity score is a weighted combination of two distinct components: Content Similarity and Position-Weighted Similarity.

`Final Similarity = (W_content * Content Similarity) + (W_position * Position-Weighted Similarity)`

Recommended weights:
- **Priority Matters More (Default):** 45% Content / 55% Position
- **Content Matters More:** 60% Content / 40% Position
- **Equal Importance:** 50% Content / 50% Position

### Component 1: Content Similarity

-   **What it measures:** Do the entities share the same feature-value pairs, regardless of order?
-   **Method:** Jaccard Similarity.
-   **Calculation:**
   1.  Convert each entity's feature list into a set of `"feature:value"` strings.
   2.  Calculate `Jaccard = |Set A ∩ Set B| / |Set A ∪ Set B|`.

**Example:**
-   Entity A Set: `{"color:light", "size:large", "material:cotton"}`
-   Entity B Set: `{"material:cotton", "size:large", "color:dark", "texture:smooth"}`
-   Intersection: `{"size:large", "material:cotton"}` (2 items)
-   Union: `{"color:light", "size:large", "material:cotton", "color:dark", "texture:smooth"}` (5 items)
-   **Content Similarity:** 2 / 5 = **0.40**

### Component 2: Position-Weighted Similarity

-   **What it measures:** When entities share features, do those features have similar importance (rank)?
-   **Method:** Weighted overlap with exponential decay.
-   **Calculation:**
   1.  Assign a weight to each feature based on its position. The recommended scheme is **exponential decay**: `weight = 2^(total_features - position - 1)`.
   2.  For each feature-value pair shared between two entities, find the minimum of their weights.
   3.  Sum these minimum weights to get the `Total Weighted Match Score`.
   4.  Normalize this score by the maximum possible weight (the sum of all weights from both entities for the shared features).

**Example:**
-   Entity A: `[color:light (w=4), size:large (w=2), material:cotton (w=1)]`
-   Entity B: `[material:cotton (w=8), size:large (w=4), color:dark (w=2), texture:smooth (w=1)]`
-   Shared features and their weights:
   -   `size:large`: `min(weight_A, weight_B)` = `min(2, 4)` = **2**
   -   `material:cotton`: `min(weight_A, weight_B)` = `min(1, 8)` = **1**
-   Total Weighted Match Score: 2 + 1 = **3**
-   Maximum Possible Weight (sum of weights for shared features): `(2+1) + (8+4)` = **15**
-   **Position-Weighted Similarity:** 3 / 15 = **0.20**

### Combined Similarity Score

**Implementation Note:** This two-component model has been successfully implemented in the MVP backend. During testing, it was confirmed that the normalization logic for `Position-Weighted Similarity` must correctly handle both single-item and multi-item comparisons to produce accurate scores across all scenarios. The final implementation normalizes the sum of minimum weights by the sum of the maximum weights for all features under consideration (shared and non-shared).

Using a 45/55 split:
`Final Similarity = (0.45 * 0.40) + (0.55 * 0.20) = 0.18 + 0.11 = 0.29`

### Alternative Weighting Schemes

-   **Linear Decay:** `weight = total_features - position`. Gentle preference for early items.
-   **Inverse Rank:** `weight = 1 / (position + 1)`. A moderate middle ground.

---

## 3. Clustering and Category-Specific Analysis

### Clustering Similar Entities

1.  Calculate the pairwise similarity for all entity pairs.
2.  Convert similarity to distance: `distance = 1 - similarity`.
3.  Build a distance matrix from the results.
4.  Apply a standard clustering algorithm:
    -   **Hierarchical Clustering:** Creates a tree of similarities.
    -   **DBSCAN:** Finds dense groups of entities automatically.
    -   **K-Means:** Useful when the number of desired groups is known.

### Category-Specific Analysis

To compare entities within a specific domain (e.g., "Appearance"):
1.  Filter each entity's feature list to only include those in the target category.
2.  Apply the same two-component similarity algorithm on the filtered feature lists.
3.  Cluster based on these category-specific similarity scores.

---

## 4. Scalability and Performance

### Scale Requirements

-   **Entities:** 100,000 to 250,000
-   **Features per entity:** 1,500 to 2,500
-   **Updates:** Features can change frequently.

A naive pairwise comparison of 250,000 entities would require **~31.25 billion comparisons**, which is not feasible for real-time queries.

### Solutions for Real-Time Performance

#### 4.1. Two-Stage Filtering

Entities have two types of attributes:
1.  **Characteristics:** Static, rarely changing attributes (e.g., `entity_type`, `region`, `age_group`). Used as a primary filter.
2.  **Features:** Dynamic, ordered preferences used for detailed similarity.

**Workflow:**
1.  **Stage 1 (Filter):** Filter the 250,000 entities down to a smaller subset (~5,000) that share key characteristics with the target entity. This achieves a ~98% reduction.
2.  **Stage 2 (Compare):** Run the detailed similarity comparison only within the filtered set.

#### 4.2. Approximate Nearest Neighbor (ANN) Search

-   **Concept:** Use algorithms like **Locality-Sensitive Hashing (LSH)** to hash similar entities into the same "buckets."
-   **Process:** Instead of comparing an entity to all others, only compare it to entities within the same bucket.
-   **Benefit:** Reduces comparisons from billions to thousands, achieving 95-99% accuracy in milliseconds.
-   **Libraries:** FAISS, Datasketch.

#### 4.3. Inverted Index by Features

-   **Structure:** Create an index mapping each feature-value pair to a list of entities that have it.
    -   `"color:light": [Entity1, Entity5, Entity89, ...]`
    -   `"size:large": [Entity1, Entity12, Entity45, ...]`
-   **Query Process:**
    1.  Take the top 5-10 most important features of the target entity.
    2.  Look up these features in the index to retrieve a list of candidate entities.
    3.  Run the detailed similarity comparison only against this candidate set.

#### 4.4. Dimensionality Reduction

Reduce the 2,500 features to ~100-200 feature groups or dimensions.

-   **Statistical Methods:** Use co-occurrence matrices or mutual information to find and group correlated features.
-   **LLM-based Grouping (Recommended):**
    1.  **Semantic Grouping:** Prompt an LLM to group feature names into semantically related categories (e.g., group `color_preference` and `style` into "Appearance").
    2.  **Feature Embeddings:** Generate vector embeddings for each feature name and cluster them.
    3.  **LLM as Analyzer:** Ask an LLM to assign a category to each feature-value pair.

#### 4.5. Entity Embeddings

-   **Concept:** Transform each entity's sparse 2,500-feature list into a single, dense vector representation (~256 dimensions).
-   **Creation Methods:**
    1.  **Feature Aggregation:** Get an embedding for each feature-value pair and compute a weighted average based on position.
    2.  **Neural Network:** Train a network where the input is the sparse features and the hidden layer representation becomes the entity embedding.
-   **Benefits:** Compact storage and extremely fast similarity calculations (e.g., cosine similarity) using vector databases.

---

## 5. System Architecture: Hybrid Real-Time + Batch

A two-tier system is proposed to balance responsiveness, accuracy, and cost.

### Tier 1: Real-Time Layer (Fast & Approximate)

-   **Goal:** Provide immediate results for user-facing queries.
-   **Response Time:** 50-200ms.
-   **Accuracy:** 90-95%.
-   **Methods:**
    1.  Characteristic-based filtering.
    2.  Inverted index lookup on top-K features.
    3.  LSH for approximate matching.
    4.  Heavy use of caching.

### Tier 2: Background Layer (Thorough & Exact)

-   **Goal:** Calculate precise similarity scores and refine real-time results.
-   **Accuracy:** 99-100%.
-   **Method:** A **Priority-Based Processing** queue system.

#### Priority-Based Processing

Jobs are added to queues based on urgency, ensuring that compute resources are focused on what matters most.

-   **Priority 1 (Process within 1 minute):**
    -   Newly created entities.
    -   Entities with >50% feature changes.
    -   Entities actively being queried by a user.
-   **Priority 2 (Process within 10 minutes):**
    -   Entities with 10-50% feature changes.
    -   Entities in active clusters.
-   **Priority 3 (Process within 1 hour):**
    -   Entities with minor (<10%) feature changes.
-   **Priority 4 (Process during nightly batch):**
    -   Unchanged or rarely queried entities.

### Detailed Workflow Example

*A user searches for entities similar to Entity X.*

1.  **Real-Time Response (50-200ms):**
    a.  Check the cache for pre-computed exact results. If hit, return them.
    b.  If miss, perform a quick filter by characteristics.
    c.  Use an inverted index on Entity X's top 10 features to get ~1,000 candidates.
    d.  Calculate approximate similarity on the candidates (e.g., using only the top 50 features).
    e.  Return the top 20 approximate results to the user.
    f.  Trigger a background job to compute the exact similarity for Entity X.

2.  **Background Processing (1-10 minutes):**
    a.  A worker picks up the job for Entity X.
    b.  It computes the full, two-component similarity against all entities in the same characteristic group (~5,000).
    c.  The exact results are stored in the similarity cache.
    d.  Cluster assignments and search indexes are updated.

3.  **Periodic Deep Analysis (Nightly):**
    a.  A full re-clustering of all entities is performed.
    b.  System parameters are tuned and quality metrics are calculated.
    c.  Indexes are rebuilt and caches are pruned.

### Cache Strategy

-   **L1 Cache (In-Memory, e.g., Redis):** "Hot" entities. Stores exact similarities for the most frequently accessed entities. TTL: 1 hour.
-   **L2 Cache (e.g., Redis/Memcached):** "Warm" entities. Recently accessed entities. TTL: 24 hours.
-   **L3 Cache (Database):** "Cold" storage. All computed similarities. TTL: 7 days.

---

## 6. Proposed Technology Stack (AWS)

### Compute & Processing
-   **Real-time API:** AWS Lambda or ECS/EKS for containerized services.
-   **Batch Processing:** AWS Batch, orchestrated with AWS Step Functions.

### Storage & Databases
-   **Primary Database:** Amazon DynamoDB (NoSQL) or RDS PostgreSQL.
-   **Caching:** Amazon ElastiCache for Redis.
-   **Object Storage:** Amazon S3 for batch results and backups.

### Search & Indexing
-   **Inverted/Vector Search:** Amazon OpenSearch (with k-NN plugin for vector search).

### Queue & Messaging
-   **Event Processing:** Amazon SQS (supports priority queues) and Amazon EventBridge.

### Machine Learning
-   **Embeddings & Models:** Amazon SageMaker for custom models and Amazon Bedrock for managed LLMs.

### Recommended Architecture

1.  **Real-time Flow:**
    -   `API Gateway` -> `Lambda` for the main API.
    -   The Lambda checks `ElastiCache (Redis)` for cached results.
    -   On a cache miss, it queries `DynamoDB` (for characteristics) and `OpenSearch` (for feature indexes) to get approximate results.
    -   It returns the approximate results and sends a message to `SQS` to trigger a background job.
2.  **Background Flow:**
    -   `SQS` queues trigger `Lambda` or `ECS` workers.
    -   Workers perform the exact similarity computation.
    -   Results are written back to `DynamoDB` and the `ElastiCache` is updated.
3.  **Nightly Batch Flow:**
    -   `EventBridge` triggers an `AWS Step Functions` workflow.
    -   The workflow orchestrates `AWS Batch` or `EMR` jobs for full re-clustering and index optimization.
    -   Results are stored in `S3` and `DynamoDB`.

---

## 7. Implementation Roadmap

### Phase 1: Foundation
1.  Set up the entity data model in a database (e.g., DynamoDB).
2.  Implement the core two-component similarity algorithm in a standalone script.
3.  Build the characteristic-based filtering logic.
4.  Create the feature-based inverted index in a search service (e.g., OpenSearch).

### Phase 2: Real-Time Layer
1.  Implement the approximate similarity logic (using top-K features).
2.  Set up Redis caching (L1/L2).
3.  Build the user-facing API to serve real-time results.

### Phase 3: Background Processing
1.  Set up SQS priority queues.
2.  Implement background workers (e.g., Lambda) for exact similarity calculation.
3.  Build the priority scoring system and cache invalidation logic.

### Phase 4: Optimization
1.  Use an LLM (e.g., via Bedrock) for semantic feature grouping to reduce dimensionality.
2.  Generate entity embeddings and implement vector search (e.g., OpenSearch k-NN).
3.  Add nightly batch jobs for full re-clustering.

### Phase 5: Monitoring & Tuning
1.  Set up CloudWatch metrics and alarms for queue depths, processing lag, and cache hit rates.
2.  Track the accuracy delta between real-time and batch results.
3.  Tune similarity weights and system thresholds based on performance and quality metrics.

---

## 8. Trade-offs

-   **Complexity:** This architecture has more moving parts (queues, caches, workers) than a monolithic approach, increasing monitoring and debugging complexity.
-   **Consistency:** Results are eventually consistent. The UI may need to subtly indicate that results are being refined over time.
-   **Cost:** While cost-effective, it requires careful management of multiple services. Using serverless components and spot instances for batch jobs can mitigate costs.
