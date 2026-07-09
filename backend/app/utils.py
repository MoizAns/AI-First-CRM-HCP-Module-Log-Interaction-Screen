from typing import List, Optional

from app.models import Interaction


def list_to_str(items: Optional[List[str]]) -> Optional[str]:
    if not items:
        return None
    return ", ".join([str(i).strip() for i in items if str(i).strip()])


def str_to_list(value: Optional[str]) -> List[str]:
    if not value:
        return []
    return [v.strip() for v in value.split(",") if v.strip()]


def interaction_to_dict(interaction: Interaction) -> dict:
    return {
        "id": interaction.id,
        "hcp_id": interaction.hcp_id,
        "interaction_type": interaction.interaction_type,
        "raw_notes": interaction.raw_notes,
        "summary": interaction.summary,
        "sentiment": interaction.sentiment,
        "products_discussed": str_to_list(interaction.products_discussed),
        "follow_up_date": interaction.follow_up_date,
        "action_items": str_to_list(interaction.action_items),
        "created_at": interaction.created_at,
        "updated_at": interaction.updated_at,
        "hcp_name": interaction.hcp.name if interaction.hcp else None,
    }
