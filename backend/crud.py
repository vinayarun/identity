from sqlalchemy.orm import Session, contains_eager
from . import models, database, similarity

# This file contains functions for database operations (Create, Read, Update, Delete).
# These functions are called by the API endpoints to interact with the database.

# --- Entity CRUD Functions ---

def get_entity(db: Session, entity_id: str) -> database.Entity | None:
    """
    Retrieve a single entity by its ID, including its related features.
    Using joinedload eagerly loads the features in the same query to prevent
    separate database calls later (the "N+1 problem").
    """
    # A more robust two-step query to avoid ORM complexities with joins and groups.
    # 1. Get the entity itself.
    entity = db.query(database.Entity).filter(database.Entity.id == entity_id).first()
    if not entity:
        return None
    # 2. The relationship loader will now correctly fetch all features.
    return entity

def get_entities(db: Session, skip: int = 0, limit: int = 100) -> list[database.Entity]:
    """Retrieve all entities with pagination."""
    # We use an outerjoin here because we want to include entities that have no features yet.
    return db.query(database.Entity).outerjoin(database.Entity.features).outerjoin(database.EntityFeature.feature).options(
        contains_eager(database.Entity.features).contains_eager(database.EntityFeature.feature)
    ).order_by(database.Entity.id, database.EntityFeature.position).offset(skip).limit(limit).all()

def create_entity(db: Session, entity: models.EntityCreate) -> database.Entity:
    """Create a new entity and save it to the database."""
    db_entity = database.Entity(
        id=entity.id,
        name=entity.name,
        characteristics=entity.characteristics
    )
    db.add(db_entity)
    db.commit()
    db.refresh(db_entity)
    return db_entity

# --- Feature CRUD Functions ---

def get_features(db: Session, skip: int = 0, limit: int = 200) -> list[database.Feature]:
    """Retrieve all active features with pagination."""
    return db.query(database.Feature).filter(database.Feature.active == True).offset(skip).limit(limit).all()

def create_feature(db: Session, feature: models.FeatureCreate) -> database.Feature:
    """Create a new feature (for admin use)."""
    db_feature = database.Feature(**feature.model_dump())
    db.add(db_feature)
    db.commit()
    db.refresh(db_feature)
    return db_feature

# --- EntityFeature CRUD Functions ---

def create_entity_feature(db: Session, entity_id: str, feature_answer: models.EntityFeatureCreate) -> database.EntityFeature:
    """
    Records an entity's answer to a feature poll.
    This function contains the critical logic for assigning the position/rank.
    """
    # 1. Determine the next position by counting existing features for this entity.
    current_feature_count = db.query(database.EntityFeature).filter(database.EntityFeature.entity_id == entity_id).count()
    next_position = current_feature_count + 1

    # 2. Create the new EntityFeature record.
    db_entity_feature = database.EntityFeature(
        entity_id=entity_id,
        feature_id=feature_answer.feature_id,
        selected_option=feature_answer.selected_option,
        position=next_position
    )
    db.add(db_entity_feature)
    db.commit()
    db.refresh(db_entity_feature)
    return db_entity_feature

# --- CharacteristicsConfig CRUD Functions ---

def get_characteristics_configs(db: Session) -> list[database.CharacteristicsConfig]:
    """Retrieve all characteristic configurations."""
    return db.query(database.CharacteristicsConfig).all()

def create_characteristic_config(db: Session, char_config: models.CharacteristicsConfigBase) -> database.CharacteristicsConfig:
    """Create a new characteristic configuration (for admin/seeding use)."""
    db_char_config = database.CharacteristicsConfig(**char_config.model_dump())
    db.add(db_char_config)
    db.commit()
    db.refresh(db_char_config)
    return db_char_config