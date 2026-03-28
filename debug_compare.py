from backend.database import SessionLocal
from backend import crud, similarity

# This script performs a line-by-line debug of the similarity calculation
# between two specific entities.

print("--- Starting Debug for compare_two_entities ---")

db = SessionLocal()

try:
    # 1. Load the entities from the database
    print("\n[1. Loading Entities...]")
    user_a = crud.get_entity(db, "user_a")
    user_b = crud.get_entity(db, "user_b")
    print(f"  - Loaded {user_a.name} with {len(user_a.features)} features.")
    print(f"  - Loaded {user_b.name} with {len(user_b.features)} features.")

    features_a = user_a.features
    features_b = user_b.features

    # 2. Debug content_similarity
    print("\n[2. Debugging content_similarity...]")
    set_a = {f"{f.feature.id}:{f.selected_option}" for f in features_a}
    set_b = {f"{f.feature.id}:{f.selected_option}" for f in features_b}
    print(f"  - Set A: {set_a}")
    print(f"  - Set B: {set_b}")

    intersection = set_a.intersection(set_b)
    union = set_a.union(set_b)
    print(f"  - Intersection: {intersection} (Count: {len(intersection)})")
    print(f"  - Union: {union} (Count: {len(union)})")

    content_sim_result = similarity.content_similarity(features_a, features_b)
    print(f"  - FINAL Content Similarity Score: {content_sim_result}")

    # 3. Debug position_weighted_similarity
    print("\n[3. Debugging position_weighted_similarity...]")
    
    # Weights for User A
    weighted_a = {}
    n_a = len(features_a)
    for f in features_a:
        weight = 2 ** (n_a - f.position)
        key = f"{f.feature.id}:{f.selected_option}"
        weighted_a[key] = weight
    print(f"  - Weighted Map A: {weighted_a}")

    # Weights for User B
    weighted_b = {}
    n_b = len(features_b)
    for f in features_b:
        weight = 2 ** (n_b - f.position)
        key = f"{f.feature.id}:{f.selected_option}"
        weighted_b[key] = weight
    print(f"  - Weighted Map B: {weighted_b}")

    shared_keys = set(weighted_a.keys()) & set(weighted_b.keys())
    print(f"  - Shared Feature Keys: {shared_keys}")

    position_sim_result = similarity.position_weighted_similarity(features_a, features_b)
    print(f"  - FINAL Position Similarity Score: {position_sim_result}")

    # 4. Final Calculation
    print("\n[4. Debugging calculate_similarity...]")
    final_scores = similarity.calculate_similarity(features_a, features_b)
    print(f"  - Overall: {final_scores['overall']}")
    print(f"  - Content: {final_scores['content']}")
    print(f"  - Position: {final_scores['position']}")


finally:
    db.close()
    print("\n--- Debug Complete ---")