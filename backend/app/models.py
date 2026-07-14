from datetime import date, time, datetime
from typing import List, Optional, Any
from sqlalchemy import String, Text, Date, Time, DateTime, Float, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Interaction(Base):
    """
    SQLAlchemy 2.0 Data Model for tracking Healthcare Professional (HCP) Interactions.
    Utilizes strict type annotations (Mapped/mapped_column) and optimizes storage by 
    leveraging native PostgreSQL JSONB structures for collection lists.
    """
    __tablename__ = "interactions"

    # --- Primary Keys & Context Fields ---
    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    doctor_name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    hospital_name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    interaction_type: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g., Meeting, Webinar, Call
    
    # --- Temporal Details ---
    date: Mapped[date] = mapped_column(Date, nullable=False)
    time: Mapped[Optional[time]] = mapped_column(Time, nullable=True)
    
    # --- Dynamic Categorization / List Fields ---
    # JSONB provides high performance query lookups over standard string arrays in Postgres
    attendees: Mapped[Optional[List[str]]] = mapped_column(JSONB, default=list, server_default='[]')
    products_discussed: Mapped[Optional[List[str]]] = mapped_column(JSONB, default=list, server_default='[]')
    topics_discussed: Mapped[Optional[List[str]]] = mapped_column(JSONB, default=list, server_default='[]')
    materials_shared: Mapped[Optional[List[str]]] = mapped_column(JSONB, default=list, server_default='[]')
    samples_distributed: Mapped[Optional[List[str]]] = mapped_column(JSONB, default=list, server_default='[]')
    
    # --- Context & Outcome Summaries ---
    sentiment: Mapped[str] = mapped_column(String(50), default="Neutral", server_default="Neutral") # e.g., Positive, Neutral, Negative
    outcome: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    follow_up: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # --- AI Layer Diagnostics ---
    ai_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.0, server_default="0.0")
    
    # --- Audit Trail ---
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=func.now(), 
        server_default=func.now()
    )

    def to_dict(self) -> dict[str, Any]:
        """
        Helper method to convert model instances into standard dictionary mappings.
        Maintains clarity for direct serializations when transitioning through the data layer.
        """
        return {
            "id": self.id,
            "doctor_name": self.doctor_name,
            "hospital_name": self.hospital_name,
            "interaction_type": self.interaction_type,
            "date": self.date.isoformat() if self.date else None,
            "time": self.time.isoformat() if self.time else None,
            "attendees": self.attendees,
            "products_discussed": self.products_discussed,
            "topics_discussed": self.topics_discussed,
            "materials_shared": self.materials_shared,
            "samples_distributed": self.samples_distributed,
            "sentiment": self.sentiment,
            "outcome": self.outcome,
            "follow_up": self.follow_up,
            "ai_summary": self.ai_summary,
            "confidence_score": self.confidence_score,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }