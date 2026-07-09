from datetime import datetime, date
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, field_validator

class HCPBase(BaseModel):
    name: str
    specialization: Optional[str] = None
    hospital: Optional[str] = None
    city: Optional[str] = None


class HCPCreate(HCPBase):
    pass


class HCPOut(HCPBase):
    model_config = ConfigDict(from_attributes=True)
    id: str
    created_at: datetime


class InteractionBase(BaseModel):
    hcp_id: str
    interaction_type: str = "Visit"
    raw_notes: Optional[str] = None
    summary: Optional[str] = None
    sentiment: Optional[str] = None
    products_discussed: Optional[List[str]] = []
    follow_up_date: Optional[date] = None
    action_items: Optional[List[str]] = []


class InteractionCreate(InteractionBase):
    pass


class InteractionUpdate(BaseModel):
    interaction_type: Optional[str] = None
    raw_notes: Optional[str] = None
    summary: Optional[str] = None
    sentiment: Optional[str] = None
    products_discussed: Optional[List[str]] = None
    follow_up_date: Optional[date] = None
    action_items: Optional[List[str]] = None


class InteractionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    hcp_id: str
    interaction_type: str
    raw_notes: Optional[str] = None
    summary: Optional[str] = None
    sentiment: Optional[str] = None
    products_discussed: List[str] = []
    follow_up_date: Optional[date] = None
    action_items: List[str] = []
    created_at: datetime
    updated_at: datetime
    hcp_name: Optional[str] = None



class ChatRequest(BaseModel):
    message: str
    hcp_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    summary: Optional[str] = None
    sentiment: Optional[str] = None
    products_discussed: List[str] = []
    action_items: List[str] = []
    follow_up_recommendation: Optional[str] = None
    interaction_id: Optional[str] = None
    tool_used: Optional[str] = None


class AnalyticsOut(BaseModel):
    total_hcps: int
    total_interactions: int
    positive_sentiment_count: int
    negative_sentiment_count: int
    neutral_sentiment_count: int
    upcoming_follow_ups: int
    most_discussed_products: List[dict]

from enum import Enum
from datetime import time as dt_time


class ExtractionInteractionType(str, Enum):
    MEETING = "Meeting"
    CALL = "Call"
    EMAIL = "Email"
    VIRTUAL = "Virtual Meeting"
    CONFERENCE = "Conference"
    OTHER = "Other"


class ExtractionSentiment(str, Enum):
    POSITIVE = "Positive"
    NEUTRAL = "Neutral"
    NEGATIVE = "Negative"


class ExtractInteractionRequest(BaseModel):
    message: str
    reference_date: Optional[date] = None


class ExtractedInteraction(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[ExtractionInteractionType] = None
    date: Optional[date] = None
    time: Optional[str] = None
    attendees: List[str] = []
    topics_discussed: Optional[str] = None
    materials_shared: List[str] = []
    sentiment: Optional[ExtractionSentiment] = None
    products_discussed: List[str] = []
    follow_up_date: Optional[date] = None
    action_items: List[str] = []
    summary: Optional[str] = None

    @field_validator("time")
    @classmethod
    def validate_time_format(cls, v):
        if v is None:
            return v

        try:
            hh, mm = v.split(":")
            dt_time(hour=int(hh), minute=int(mm))
        except Exception:
            raise ValueError("time must be HH:MM format")

        return v


class ExtractInteractionResponse(BaseModel):
    success: bool
    data: Optional[ExtractedInteraction] = None
    raw_message: str
    error: Optional[str] = None