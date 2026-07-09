"""
The 5 required agent tools for the AI-First CRM.

Each tool is a plain Python function that accepts a SQLAlchemy `Session`
plus tool-specific arguments, and returns a JSON-serializable dict.
They are invoked directly by the LangGraph nodes (kept simple/deterministic
on purpose rather than wrapped as opaque @tool-decorated black boxes, so the
graph's tool-selection + tool-execution flow stays easy to follow and debug).
"""

from datetime import datetime, date
from typing import Optional, List
from difflib import get_close_matches

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models import HCP, Interaction
from app.utils import list_to_str, str_to_list, interaction_to_dict


# ---------------------------------------------------------------------------
# TOOL 1: Log Interaction
# ---------------------------------------------------------------------------
def tool_log_interaction(
    db: Session,
    hcp_name: Optional[str] = None,
    hcp_id: Optional[str] = None,
    interaction_type: str = "Visit",
    raw_notes: str = "",
    summary: str = "",
    sentiment: str = "Neutral",
    products_discussed: Optional[List[str]] = None,
    follow_up_date: Optional[date] = None,
    action_items: Optional[List[str]] = None,
) -> dict:
    """Create a new interaction record. Resolves hcp_id from hcp_name via fuzzy match if needed."""
    resolved_hcp = None
    if hcp_id:
        resolved_hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
    if not resolved_hcp and hcp_name:
        resolved_hcp = _resolve_hcp_by_name(db, hcp_name)
    if not resolved_hcp:
        # Auto-create a lightweight HCP record so the interaction is never lost
        resolved_hcp = HCP(name=hcp_name or "Unknown HCP")
        db.add(resolved_hcp)
        db.flush()

    interaction = Interaction(
        hcp_id=resolved_hcp.id,
        interaction_type=interaction_type or "Visit",
        raw_notes=raw_notes,
        summary=summary,
        sentiment=sentiment or "Neutral",
        products_discussed=list_to_str(products_discussed),
        follow_up_date=follow_up_date,
        action_items=list_to_str(action_items),
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction_to_dict(interaction)


# ---------------------------------------------------------------------------
# TOOL 2: Edit Interaction
# ---------------------------------------------------------------------------
def tool_edit_interaction(db: Session, interaction_id: str, changes: dict) -> Optional[dict]:
    """Update an existing interaction record with the provided field changes."""
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        return None

    if "interaction_type" in changes and changes["interaction_type"] is not None:
        interaction.interaction_type = changes["interaction_type"]
    if "raw_notes" in changes and changes["raw_notes"] is not None:
        interaction.raw_notes = changes["raw_notes"]
    if "summary" in changes and changes["summary"] is not None:
        interaction.summary = changes["summary"]
    if "sentiment" in changes and changes["sentiment"] is not None:
        interaction.sentiment = changes["sentiment"]
    if "products_discussed" in changes and changes["products_discussed"] is not None:
        interaction.products_discussed = list_to_str(changes["products_discussed"])
    if "follow_up_date" in changes and changes["follow_up_date"] is not None:
        interaction.follow_up_date = changes["follow_up_date"]
    if "action_items" in changes and changes["action_items"] is not None:
        interaction.action_items = list_to_str(changes["action_items"])

    interaction.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(interaction)
    return interaction_to_dict(interaction)


# ---------------------------------------------------------------------------
# TOOL 3: Get HCP Profile
# ---------------------------------------------------------------------------
def tool_get_hcp_profile(db: Session, hcp_name: Optional[str] = None, hcp_id: Optional[str] = None) -> Optional[dict]:
    """Retrieve HCP details plus a short interaction history."""
    hcp = None
    if hcp_id:
        hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
    if not hcp and hcp_name:
        hcp = _resolve_hcp_by_name(db, hcp_name)
    if not hcp:
        return None

    recent_interactions = (
        db.query(Interaction)
        .filter(Interaction.hcp_id == hcp.id)
        .order_by(Interaction.created_at.desc())
        .limit(5)
        .all()
    )

    return {
        "id": hcp.id,
        "name": hcp.name,
        "specialization": hcp.specialization,
        "hospital": hcp.hospital,
        "city": hcp.city,
        "total_interactions": len(hcp.interactions),
        "recent_interactions": [interaction_to_dict(i) for i in recent_interactions],
    }


# ---------------------------------------------------------------------------
# TOOL 4: Generate Follow-Up Recommendation
# ---------------------------------------------------------------------------
def tool_generate_follow_up(llm_invoke_fn, summary: str, sentiment: str, products: List[str]) -> dict:
    """Use the LLM to suggest the next best follow-up action."""
    from app.ai.prompts import FOLLOW_UP_PROMPT
    from app.ai.llm_service import llm_service

    prompt = FOLLOW_UP_PROMPT.format(
        summary=summary or "N/A",
        sentiment=sentiment or "Neutral",
        products=", ".join(products) if products else "N/A",
    )
    raw = llm_invoke_fn(prompt)
    parsed = llm_service.parse_json(raw)
    return {"follow_up_recommendation": parsed.get("follow_up_recommendation", raw.strip())}


# ---------------------------------------------------------------------------
# TOOL 5: Interaction Analytics
# ---------------------------------------------------------------------------
def tool_interaction_analytics(db: Session) -> dict:
    """Compute quick CRM metrics: totals, sentiment breakdown, top products, upcoming follow-ups."""
    total_hcps = db.query(func.count(HCP.id)).scalar() or 0
    total_interactions = db.query(func.count(Interaction.id)).scalar() or 0

    positive = db.query(func.count(Interaction.id)).filter(Interaction.sentiment == "Positive").scalar() or 0
    negative = db.query(func.count(Interaction.id)).filter(Interaction.sentiment == "Negative").scalar() or 0
    neutral = db.query(func.count(Interaction.id)).filter(Interaction.sentiment == "Neutral").scalar() or 0

    today = date.today()
    upcoming_follow_ups = (
        db.query(func.count(Interaction.id))
        .filter(Interaction.follow_up_date != None)  # noqa: E711
        .filter(Interaction.follow_up_date >= today)
        .scalar()
        or 0
    )

    product_counter = {}
    for (products_str,) in db.query(Interaction.products_discussed).all():
        for p in str_to_list(products_str):
            product_counter[p] = product_counter.get(p, 0) + 1
    most_discussed = sorted(
        [{"product": k, "count": v} for k, v in product_counter.items()],
        key=lambda x: x["count"],
        reverse=True,
    )[:5]

    return {
        "total_hcps": total_hcps,
        "total_interactions": total_interactions,
        "positive_sentiment_count": positive,
        "negative_sentiment_count": negative,
        "neutral_sentiment_count": neutral,
        "upcoming_follow_ups": upcoming_follow_ups,
        "most_discussed_products": most_discussed,
    }


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _resolve_hcp_by_name(db: Session, hcp_name: str) -> Optional[HCP]:
    """Fuzzy-resolve an HCP by (partial) name, tolerating 'Dr Shah' vs 'Dr. Shah' etc."""
    all_hcps = db.query(HCP).all()
    if not all_hcps:
        return None

    clean_query = hcp_name.lower().replace("dr.", "").replace("dr", "").strip()

    for hcp in all_hcps:
        clean_name = hcp.name.lower().replace("dr.", "").replace("dr", "").strip()
        if clean_query in clean_name or clean_name in clean_query:
            return hcp

    names = [h.name for h in all_hcps]
    matches = get_close_matches(hcp_name, names, n=1, cutoff=0.5)
    if matches:
        return next((h for h in all_hcps if h.name == matches[0]), None)

    return None
