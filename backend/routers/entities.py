from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import random
from typing import List

from .. import crud, models, database

router = APIRouter(
    prefix="/api/entities",
    tags=["Entities"],
    responses={404: {"description": "Not found"}},
)

# Dependency to get a DB session for each request
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=models.Entity, status_code=status.HTTP_201_CREATED)
def create_new_entity(entity: models.EntityCreate, db: Session = Depends(get_db)):
    """
    Register a new entity.
    """
    db_entity = crud.get_entity(db, entity_id=entity.id)
    if db_entity:
        raise HTTPException(status_code=400, detail=f"Entity with id '{entity.id}' already registered.")
    return crud.create_entity(db=db, entity=entity)

@router.get("/", response_model=List[models.Entity])
def read_all_entities(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Retrieve a list of all entities.
    """
    entities = crud.get_entities(db, skip=skip, limit=limit)
    return entities

@router.get("/{entity_id}", response_model=models.Entity)
def read_entity_details(entity_id: str, db: Session = Depends(get_db)):
    """
    Retrieve the full details for a single entity, including its ranked features.
    """
    db_entity = crud.get_entity(db, entity_id=entity_id)
    if db_entity is None:
        raise HTTPException(status_code=404, detail="Entity not found")
    return db_entity

@router.post("/{entity_id}/features", response_model=models.EntityFeature)
def answer_feature_poll(entity_id: str, feature_answer: models.EntityFeatureCreate, db: Session = Depends(get_db)):
    """
    Submit an answer for a feature poll. The system will automatically calculate
    and assign the correct position (rank).
    """
    db_entity = crud.get_entity(db, entity_id=entity_id)
    if db_entity is None:
        raise HTTPException(status_code=404, detail="Entity not found")
    
    # Here you might add validation to ensure the feature hasn't been answered before
    
    return crud.create_entity_feature(db=db, entity_id=entity_id, feature_answer=feature_answer)

@router.get("/{entity_id}/features/groups", response_model=List[List[models.Feature]])
def get_feature_poll_groups(entity_id: str, db: Session = Depends(get_db)):
    """
    Get a list of feature groups (3 features per group) for the polling interface.
    This endpoint automatically filters out features the entity has already answered.
    """
    db_entity = crud.get_entity(db, entity_id=entity_id)
    if db_entity is None:
        raise HTTPException(status_code=404, detail="Entity not found")

    all_features = crud.get_features(db)
    answered_feature_ids = {f.feature.id for f in db_entity.features}

    unanswered_features = [f for f in all_features if f.id not in answered_feature_ids]
    random.shuffle(unanswered_features)

    # Group features into lists of 3
    grouped_features = [unanswered_features[i:i + 3] for i in range(0, len(unanswered_features), 3)]
    
    return grouped_features