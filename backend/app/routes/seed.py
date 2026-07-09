import random
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import HCP, Interaction
from app.utils import list_to_str, interaction_to_dict

router = APIRouter(prefix="/seed", tags=["Seed"])

DOCTORS = [
    {"name": "Dr. Aisha Shah", "specialization": "Cardiologist", "hospital": "Lilavati Hospital", "city": "Mumbai"},
    {"name": "Dr. Rohan Mehta", "specialization": "Endocrinologist", "hospital": "Kokilaben Hospital", "city": "Mumbai"},
    {"name": "Dr. Priya Nair", "specialization": "Neurologist", "hospital": "Apollo Hospitals", "city": "Chennai"},
    {"name": "Dr. Karan Verma", "specialization": "Oncologist", "hospital": "Tata Memorial Hospital", "city": "Mumbai"},
    {"name": "Dr. Sneha Iyer", "specialization": "General Physician", "hospital": "Fortis Hospital", "city": "Bengaluru"},
]

PRODUCTS = ["CardioPlus", "NeuroCalm", "GlucoBalance", "OncoShield", "ImmunoBoost"]
INTERACTION_TYPES = ["Visit", "Call", "Meeting", "Conference"]
SENTIMENTS = ["Positive", "Neutral", "Negative"]

SUMMARIES = [
    "Discussed clinical efficacy data; doctor showed strong interest in prescribing.",
    "Reviewed dosage guidelines; doctor had concerns about pricing.",
    "Brief check-in call; doctor requested more literature on side effects.",
    "Presented new trial results at conference; positive reception overall.",
    "Follow-up visit to address prior objections; sentiment improved.",
]


@router.post("")
def seed_data(db: Session = Depends(get_db)):
    """Wipe and reseed demo data: 5 doctors + 10 interactions."""
    db.query(Interaction).delete()
    db.query(HCP).delete()
    db.commit()

    hcps = []
    for doc in DOCTORS:
        hcp = HCP(**doc)
        db.add(hcp)
        hcps.append(hcp)
    db.commit()
    for hcp in hcps:
        db.refresh(hcp)

    created = []
    for i in range(10):
        hcp = random.choice(hcps)
        products = random.sample(PRODUCTS, k=random.randint(1, 2))
        sentiment = random.choice(SENTIMENTS)
        created_at = datetime.utcnow() - timedelta(days=random.randint(0, 30))
        follow_up = (datetime.utcnow() + timedelta(days=random.randint(-5, 20))).date()

        interaction = Interaction(
            hcp_id=hcp.id,
            interaction_type=random.choice(INTERACTION_TYPES),
            raw_notes=f"Met with {hcp.name} to discuss {', '.join(products)}.",
            summary=random.choice(SUMMARIES),
            sentiment=sentiment,
            products_discussed=list_to_str(products),
            follow_up_date=follow_up,
            action_items=list_to_str(["Send product brochure", "Schedule next visit"]),
            created_at=created_at,
            updated_at=created_at,
        )
        db.add(interaction)
        created.append(interaction)

    db.commit()
    for i in created:
        db.refresh(i)

    return {
        "message": "Seed data created successfully.",
        "hcps_created": len(hcps),
        "interactions_created": len(created),
    }
