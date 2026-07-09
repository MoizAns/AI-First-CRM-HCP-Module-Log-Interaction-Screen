from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional

from app.database import get_db
from app.models import Interaction, HCP
from app.schemas import InteractionCreate, InteractionUpdate, InteractionOut
from app.utils import list_to_str, interaction_to_dict

router = APIRouter(prefix="/interactions", tags=["Interactions"])


@router.get("", response_model=List[InteractionOut])
def list_interactions(hcp_id: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Interaction).options(joinedload(Interaction.hcp))
    if hcp_id:
        query = query.filter(Interaction.hcp_id == hcp_id)
    interactions = query.order_by(Interaction.created_at.desc()).all()
    return [interaction_to_dict(i) for i in interactions]


@router.post("", response_model=InteractionOut, status_code=201)
def create_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    hcp = db.query(HCP).filter(HCP.id == payload.hcp_id).first()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")

    interaction = Interaction(
        hcp_id=payload.hcp_id,
        interaction_type=payload.interaction_type,
        raw_notes=payload.raw_notes,
        summary=payload.summary,
        sentiment=payload.sentiment,
        products_discussed=list_to_str(payload.products_discussed),
        follow_up_date=payload.follow_up_date,
        action_items=list_to_str(payload.action_items),
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction_to_dict(interaction)


@router.put("/{interaction_id}", response_model=InteractionOut)
def update_interaction(interaction_id: str, payload: InteractionUpdate, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    data = payload.model_dump(exclude_unset=True)
    if "products_discussed" in data:
        data["products_discussed"] = list_to_str(data["products_discussed"])
    if "action_items" in data:
        data["action_items"] = list_to_str(data["action_items"])

    for field, value in data.items():
        setattr(interaction, field, value)

    db.commit()
    db.refresh(interaction)
    return interaction_to_dict(interaction)


@router.get("/{interaction_id}", response_model=InteractionOut)
def get_interaction(interaction_id: str, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction_to_dict(interaction)
