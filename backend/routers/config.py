from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from .. import crud, models
from .entities import get_db # Re-use the get_db dependency from the entities router

router = APIRouter(
    prefix="/api",
    tags=["Configuration"],
    responses={404: {"description": "Not found"}},
)

@router.get("/characteristics", response_model=List[models.CharacteristicsConfig])
def read_characteristics_config(db: Session = Depends(get_db)):
    """
    Get a list of all available characteristics and their possible values
    for building registration forms.
    """
    return crud.get_characteristics_configs(db=db)