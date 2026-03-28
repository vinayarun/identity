from backend.database import SessionLocal, EntityFeature

# This script connects to the database and prints the contents of the
# entity_features table to verify what has been stored.

print("--- Inspecting Database ---")

db = SessionLocal()

try:
    print("\n[Querying for user_a...]")
    user_a_features = db.query(EntityFeature).filter(EntityFeature.entity_id == "user_a").order_by(EntityFeature.position).all()
    if not user_a_features:
        print("No features found for user_a.")
    for f in user_a_features:
        print(f"  - Position: {f.position}, Feature: {f.feature_id}, Selection: {f.selected_option}")

    print("\n[Querying for user_b...]")
    user_b_features = db.query(EntityFeature).filter(EntityFeature.entity_id == "user_b").order_by(EntityFeature.position).all()
    if not user_b_features:
        print("No features found for user_b.")
    for f in user_b_features:
        print(f"  - Position: {f.position}, Feature: {f.feature_id}, Selection: {f.selected_option}")

finally:
    db.close()
    print("\n--- Inspection Complete ---")