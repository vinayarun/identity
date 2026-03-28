from backend.database import SessionLocal, engine, Base
from backend import crud, models, database

# This script will populate the database with initial data for testing.

print("Seeding database...")

# Create all tables in the database. This is idempotent; it won't re-create tables that already exist.
Base.metadata.create_all(bind=engine)

# Create a new database session
db = SessionLocal()

# --- 1. Define Characteristics ---
characteristics_to_create = [
    models.CharacteristicsConfigBase(id="city", name="City", possible_values=["new_york", "london", "tokyo"]),
    models.CharacteristicsConfigBase(id="age_group", name="Age Group", possible_values=["18-25", "26-35", "36-50", "51+"]),
    models.CharacteristicsConfigBase(id="hobby_type", name="Hobby Type", possible_values=["creative", "sports", "technical", "outdoors"]),
]

print(f"Creating {len(characteristics_to_create)} characteristic configurations...")
for char_config in characteristics_to_create:
    # Check if it already exists
    existing = db.query(database.CharacteristicsConfig).filter_by(id=char_config.id).first()
    if not existing:
        crud.create_characteristic_config(db, char_config)


# --- 2. Define Features (Polls) ---
features_to_create = [
    # Social & Lifestyle
    models.FeatureCreate(id="social_preference", name="A perfect weekend involves:", category="lifestyle", option_a="A big party with lots of people", option_b="A quiet night in with a book or movie"),
    models.FeatureCreate(id="vacation_style", name="Ideal vacation:", category="lifestyle", option_a="Exploring a bustling city", option_b="Relaxing on a remote beach"),
    models.FeatureCreate(id="communication_style", name="I prefer to communicate via:", category="lifestyle", option_a="Text messages", option_b="Phone calls"),
    models.FeatureCreate(id="planning_style", name="When making plans:", category="lifestyle", option_a="I like to be spontaneous", option_b="I prefer to have a detailed schedule"),

    # Work & Ambition
    models.FeatureCreate(id="career_path", name="In my career, I value:", category="work", option_a="Stability and security", option_b="Growth and risk-taking"),
    models.FeatureCreate(id="work_environment", name="I work best:", category="work", option_a="In a collaborative team environment", option_b="Independently"),

    # Tastes & Hobbies
    models.FeatureCreate(id="music_genre", name="My go-to music is:", category="hobbies", option_a="Upbeat and energetic (Pop, Rock)", option_b="Calm and relaxing (Classical, Ambient)"),
    models.FeatureCreate(id="movie_genre", name="On movie night, I pick:", category="hobbies", option_a="An action-packed blockbuster", option_b="A thought-provoking drama"),
    models.FeatureCreate(id="food_preference", name="When trying a new restaurant, I choose:", category="hobbies", option_a="Something familiar and comforting", option_b="Something exotic and new"),

    # Politics & Governance
    models.FeatureCreate(id="economic_approach", name="To stimulate the economy, it's better to:", category="politics", option_a="Cut taxes to encourage private investment", option_b="Increase government spending on public projects"),
    models.FeatureCreate(id="market_regulation", name="Regarding markets, government should:", category="politics", option_a="Prioritize deregulation to foster competition", option_b="Implement strong regulations to protect consumers"),
    models.FeatureCreate(id="social_safety_nets", name="Social safety nets (like unemployment benefits) should be:", category="politics", option_a="Limited to encourage self-reliance", option_b="Expanded to provide a stronger public support system"),
    models.FeatureCreate(id="environmental_policy", name="On environmental issues, the focus should be on:", category="politics", option_a="Economic growth and innovation", option_b="Strict environmental protection laws"),
    models.FeatureCreate(id="international_relations", name="In foreign policy, a nation should be:", category="politics", option_a="Primarily focused on its own national interests", option_b="Actively engaged in international cooperation"),

    # Abstract & Philosophical
    models.FeatureCreate(id="decision_making", name="I tend to make decisions with my:", category="philosophy", option_a="Head (logic and reason)", option_b="Heart (intuition and feelings)"),
    models.FeatureCreate(id="outlook_on_life", name="I consider myself more of a:", category="philosophy", option_a="Realist", option_b="Optimist"),
    models.FeatureCreate(id="change_preference", name="When it comes to change, I see it as:", category="philosophy", option_a="An opportunity", option_b="A disruption"),

    # Ethics & Current Events
    models.FeatureCreate(id="ai_art_ethics", name="Regarding AI-generated art, it is:", category="ethics", option_a="A valid new form of creative expression", option_b="Unethical as it often uses original artists' work without consent"),
    models.FeatureCreate(id="autonomous_vehicle_dilemma", name="An autonomous car in an unavoidable crash should prioritize:", category="ethics", option_a="The safety of its passengers above all", option_b="Minimizing overall harm, even if it means sacrificing a passenger"),
    models.FeatureCreate(id="data_privacy_tradeoff", name="When it comes to personal data, I prefer:", category="ethics", option_a="More privacy, even if it means less personalized services", option_b="More personalized services, even if it means sharing more data"),
    models.FeatureCreate(id="content_moderation_approach", name="Social media platforms should:", category="ethics", option_a="Heavily moderate content to prevent the spread of misinformation", option_b="Prioritize free speech, even if it allows misinformation to be shared"),
    models.FeatureCreate(id="gene_editing_humans", name="Editing human genes to eliminate hereditary diseases is:", category="ethics", option_a="A responsible use of technology to improve human health", option_b="A dangerous path that could lead to unintended consequences"),
]

print(f"Creating {len(features_to_create)} features...")
for feature in features_to_create:
    # Check if it already exists
    existing = db.query(database.Feature).filter_by(id=feature.id).first()
    if not existing:
        crud.create_feature(db, feature)


# --- 3. (Optional) Create Dummy Entities for quick testing ---

dummy_entities_to_create = [
    models.EntityCreate(id="user_a", name="Alice", characteristics={"city": "new_york", "age_group": "26-35"}),
    models.EntityCreate(id="user_b", name="Bob", characteristics={"city": "new_york", "age_group": "26-35"}),
    models.EntityCreate(id="user_c", name="Charlie", characteristics={"city": "london", "age_group": "36-50"}),
]

print(f"Creating {len(dummy_entities_to_create)} dummy entities...")
for entity_data in dummy_entities_to_create:
    existing = db.query(database.Entity).filter_by(id=entity_data.id).first()
    if not existing:
        crud.create_entity(db, entity_data)


# Close the session
db.close()

print("Database seeding complete!")