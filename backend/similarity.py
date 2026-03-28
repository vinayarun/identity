from typing import List, Dict, Any
from . import models, database

# The data structures (Entity, Feature, etc.) are now imported from
# the database and models modules, replacing the old NamedTuple definitions.

# --- Core Similarity Components ---

def content_similarity(features_a: List[database.EntityFeature], features_b: List[database.EntityFeature]) -> float:
    """
    Calculates Jaccard similarity based on the set of feature-value pairs.
    This measures the overlap in *what* the entities believe, regardless of importance.
    """
    set_a = {f"{f.feature.id}:{f.selected_option}" for f in features_a}
    set_b = {f"{f.feature.id}:{f.selected_option}" for f in features_b}

    intersection_count = len(set_a.intersection(set_b))
    union_count = len(set_a.union(set_b))

    return intersection_count / union_count if union_count > 0 else 0.0

def position_weighted_similarity(features_a: List[database.EntityFeature], features_b: List[database.EntityFeature]) -> float:
    """
    Calculates a weighted overlap score with exponential decay based on position.
    This measures if shared beliefs have similar importance to both entities.
    """
    # 1. Create weighted feature maps for efficient lookup
    weighted_a = {}
    n_a = len(features_a)
    for f in features_a:
        # Exponential decay: weight = 2^(n - position)
        # We use (n - position) so the #1 ranked item gets the highest weight.
        weight = 2 ** (n_a - f.position)
        key = f"{f.feature.id}:{f.selected_option}"
        weighted_a[key] = weight

    weighted_b = {}
    n_b = len(features_b)
    for f in features_b:
        weight = 2 ** (n_b - f.position)
        key = f"{f.feature.id}:{f.selected_option}"
        weighted_b[key] = weight

    # 2. Calculate weighted overlap
    shared_feature_keys = set(weighted_a.keys()) & set(weighted_b.keys())
    
    weighted_intersection = 0.0
    total_possible_weight = 0.0

    all_keys = set(weighted_a.keys()) | set(weighted_b.keys())
    for key in all_keys:
        weight_a = weighted_a.get(key, 0)
        weight_b = weighted_b.get(key, 0)
        
        if key in shared_feature_keys:
            weighted_intersection += min(weight_a, weight_b)
        
        total_possible_weight += max(weight_a, weight_b)

    return weighted_intersection / total_possible_weight if total_possible_weight > 0 else 0.0

def calculate_similarity(features_a: List[database.EntityFeature], features_b: List[database.EntityFeature]) -> Dict[str, float]:
    """
    Calculates the final combined similarity score.
    Weights are set to 45% content and 55% position as per the MVP plan.
    """
    content_sim = content_similarity(features_a, features_b)
    position_sim = position_weighted_similarity(features_a, features_b)

    overall_sim = (0.45 * content_sim) + (0.55 * position_sim)

    return {
        'overall': overall_sim,
        'content': content_sim,
        'position': position_sim,
    }

# --- Filtering and Search Functions ---

def calculate_similarity_by_category(entity_a: database.Entity, entity_b: database.Entity, category: str) -> Dict[str, float]:
    """
    Calculates similarity focusing only on features within a specific category.
    """
    # Filter the feature lists for the given category
    filtered_features_a_raw = [f for f in entity_a.features if f.feature.category == category]
    filtered_features_b_raw = [f for f in entity_b.features if f.feature.category == category]

    # CRITICAL: Create new objects for the calculation to avoid modifying the original entity's state.
    # Re-assign positions for the filtered lists to ensure correct weighting.
    features_a_calc = []
    for i, f in enumerate(filtered_features_a_raw):
        features_a_calc.append(database.EntityFeature(feature=f.feature, selected_option=f.selected_option, position=i + 1))

    features_b_calc = []
    for i, f in enumerate(filtered_features_b_raw):
        features_b_calc.append(database.EntityFeature(feature=f.feature, selected_option=f.selected_option, position=i + 1))
        
    # Pass the simple filtered lists to the core calculation function
    return calculate_similarity(features_a_calc, features_b_calc)

def find_similar_entities(
    target_entity: database.Entity, 
    all_entities: List[database.Entity], 
    min_char_match: float = 0.5
) -> List[Dict[str, Any]]:
    """
    Finds similar entities, applying characteristic pre-filtering first.
    """
    candidates = []
    
    # Step 1: Filter by characteristics to create a candidate pool
    target_chars = target_entity.characteristics
    if not target_chars: # Cannot filter if the target has no characteristics
        candidates = [e for e in all_entities if e.id != target_entity.id]
    else:
        for entity in all_entities:
            if entity.id == target_entity.id:
                continue

            char_matches = sum(1 for k, v in target_chars.items() if entity.characteristics.get(k) == v)
            char_similarity = char_matches / len(target_chars)

            if char_similarity >= min_char_match:
                candidates.append(entity)

    # Step 2: Calculate detailed feature similarity for the candidates
    results = []
    for candidate in candidates:
        similarity_scores = calculate_similarity(target_entity.features, candidate.features)
        results.append({
            "entity": candidate,
            "similarity": similarity_scores['overall'],
            "details": similarity_scores
        })

    # Step 3: Sort by the overall similarity score in descending order
    results.sort(key=lambda x: x['similarity'], reverse=True)
    
    return results