import uuid
from datetime import datetime, date

from sqlalchemy import Column, String, Text, DateTime, Date, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class HCP(Base):
    __tablename__ = "hcp"

    id = Column(String, primary_key=True, default=gen_uuid)
    name = Column(String, nullable=False)
    specialization = Column(String, nullable=True)
    hospital = Column(String, nullable=True)
    city = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    interactions = relationship(
        "Interaction", back_populates="hcp", cascade="all, delete-orphan"
    )


class Interaction(Base):
    __tablename__ = "interaction"

    id = Column(String, primary_key=True, default=gen_uuid)
    hcp_id = Column(String, ForeignKey("hcp.id"), nullable=False)
    interaction_type = Column(String, nullable=False, default="Visit")
    raw_notes = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)
    sentiment = Column(String, nullable=True)
    products_discussed = Column(Text, nullable=True)  # comma-separated
    follow_up_date = Column(Date, nullable=True)
    action_items = Column(Text, nullable=True)  # comma-separated
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")
