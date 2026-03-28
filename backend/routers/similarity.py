from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional

from .. import crud, models, similarity
from .entities import get_db

router = APIRouter(
    prefix="/api/entities",
    tags=["Similarity"],
    responses={404: {"description": "Not found"}},
)

class SimilarityResult(models.BaseModel):
    entity: models.Entity
    similarity: float
    details: Dict[str, float]

@router.get("/{entity_id}/similar", response_model=List[SimilarityResult])
def get_similar_entities(
    entity_id: str,
    category: Optional[str] = Query(None, description="Filter similarity calculation by a specific feature category."),
    db: Session = Depends(get_db)
):
    """
    Finds and ranks other entities based on their similarity to the target entity.
    An optional `category` query parameter can be used to perform the comparison
    on a specific subset of features.
    """
    target_entity = crud.get_entity(db, entity_id=entity_id)
    if not target_entity:
        raise HTTPException(status_code=404, detail="Target entity not found")

    all_entities = crud.get_entities(db)

    if category:
        # Category-specific similarity search
        results = []
        for entity in all_entities:
            if entity.id == target_entity.id:
                continue
            sim_scores = similarity.calculate_similarity_by_category(target_entity, entity, category)
            results.append({"entity": entity, "similarity": sim_scores['overall'], "details": sim_scores})
        results.sort(key=lambda x: x['similarity'], reverse=True)
        return results
    else:
        # General similarity search (uses pre-filtering by characteristics)
        return similarity.find_similar_entities(target_entity, all_entities)

@router.get("/{entity_id}/compare/{other_id}", response_model=Dict[str, float])
def compare_two_entities(entity_id: str, other_id: str, db: Session = Depends(get_db)):
    """
    Provides a detailed similarity score breakdown (overall, content, position)
    between two specific entities.
    """
    entity_a = crud.get_entity(db, entity_id=entity_id)
    entity_b = crud.get_entity(db, entity_id=other_id)
    if not entity_a or not entity_b:
        raise HTTPException(status_code=404, detail="One or both entities not found")
    
    return similarity.calculate_similarity(entity_a.features, entity_b.features)