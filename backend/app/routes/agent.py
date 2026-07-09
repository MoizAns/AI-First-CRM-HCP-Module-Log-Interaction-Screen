from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ChatRequest, ChatResponse
from app.ai.graph import run_agent
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import date

router = APIRouter(prefix="/agent", tags=["AI Agent"])


@router.post("/chat", response_model=ChatResponse)
def agent_chat(payload: ChatRequest, db: Session = Depends(get_db)):
    final_state = run_agent(db=db, user_input=payload.message, hcp_id=payload.hcp_id)

    return ChatResponse(
        response=final_state.get("response", ""),
        summary=final_state.get("summary"),
        sentiment=final_state.get("sentiment"),
        products_discussed=final_state.get("products", []) or [],
        action_items=final_state.get("action_items", []) or [],
        follow_up_recommendation=final_state.get("next_action"),
        interaction_id=final_state.get("interaction_id"),
        tool_used=final_state.get("tool_selected"),
    )

"""
Agent routes — AI-assisted CRM actions.
"""
import logging

from fastapi import APIRouter, HTTPException, status

from app.schemas import (
    ExtractInteractionRequest,
    ExtractInteractionResponse,
)
from app.ai.extraction import extract_interaction as ai_extract_interaction

logger = logging.getLogger(__name__)

@router.post(
    "/extract-interaction",
    response_model=ExtractInteractionResponse,
    status_code=status.HTTP_200_OK,
    summary="Extract structured interaction data from free-text chat message",
)
async def extract_interaction(payload: ExtractInteractionRequest) -> ExtractInteractionResponse:
    """
    Takes a free-text note typed into the AI Assistant chat panel and
    returns structured JSON that the frontend uses to auto-populate
    the interaction logging form.
    """
    try:
        result = extract_interaction(payload.message)
        
    except Exception as exc:
        logger.exception("Unexpected failure in extraction graph")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI extraction service is currently unavailable. Please try again.",
        ) from exc

    if result_state.get("result") is None:
        # Graph exhausted retries without producing valid structured JSON
        error_detail = result_state.get("error", "Unknown extraction error")
        logger.warning("Extraction failed after retries: %s", error_detail)
        return ExtractInteractionResponse(
            success=False,
            data=None,
            raw_message=payload.message,
            error="Could not extract structured data from the message. "
                  "Please rephrase or fill the form manually.",
        )

    return ExtractInteractionResponse(
        success=True,
        data=result_state["result"],
        raw_message=payload.message,
        error=None,
    )

from enum import Enum
from pydantic import Field


class InteractionType(str, Enum):
    MEETING = "Meeting"
    CALL = "Call"
    EMAIL = "Email"
    VIRTUAL = "Virtual Meeting"
    CONFERENCE = "Conference"
    OTHER = "Other"


class Sentiment(str, Enum):
    POSITIVE = "Positive"
    NEUTRAL = "Neutral"
    NEGATIVE = "Negative"


class ExtractInteractionRequest(BaseModel):
    message: str = Field(...)


class ExtractedInteraction(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[InteractionType] = None
    date: Optional[date] = None
    time: Optional[str] = None

    attendees: List[str] = []

    topics_discussed: Optional[str] = None

    materials_shared: List[str] = []

    sentiment: Optional[Sentiment] = None

    products_discussed: List[str] = []

    follow_up_date: Optional[date] = None

    action_items: List[str] = []

    summary: Optional[str] = None


class ExtractInteractionResponse(BaseModel):
    success: bool
    data: Optional[ExtractedInteraction] = None
    raw_message: str
    error: Optional[str] = None