from datetime import date as PythonDate, time as PythonTime, datetime
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class InteractionBase(BaseModel):
    """
    Shared attributes for HCP Interactions. Evaluates strict base types 
    and provides documentation metadata via Pydantic Fields.
    """
    doctor_name: str = Field(..., max_length=255, description="Full name of the Healthcare Professional")
    hospital_name: str = Field(..., max_length=255, description="Name of the hospital or clinical facility")
    interaction_type: str = Field(..., max_length=100, description="Type of interaction, e.g., Meeting, Call, Email")
    date: PythonDate = Field(..., description="Date of the interaction (YYYY-MM-DD)")
    time: Optional[PythonTime] = Field(None, description="Time of the interaction (HH:MM:SS)")
    
    attendees: List[str] = Field(default_factory=list, description="List of attendees present")
    products_discussed: List[str] = Field(default_factory=list, description="Medicines or products discussed")
    topics_discussed: List[str] = Field(default_factory=list, description="Key topics discussed during the meeting")
    materials_shared: List[str] = Field(default_factory=list, description="Marketing or scientific materials provided")
    samples_distributed: List[str] = Field(default_factory=list, description="Medical samples distributed to the HCP")
    
    sentiment: str = Field(default="Neutral", description="Extracted emotional sentiment of the HCP")
    outcome: Optional[str] = Field(None, description="Detailed text describing interaction results")
    follow_up: Optional[str] = Field(None, description="Details of scheduled next actions")
    
    ai_summary: Optional[str] = Field(None, description="Automated summary produced by the LLM layer")
    confidence_score: float = Field(default=0.0, ge=0.0, le=1.0, description="LLM extraction confidence rating")

    @field_validator("date", mode="before")
    @classmethod
    def parse_flexible_date(cls, v):
        """Allows parsing raw string dates gracefully from forms or AI text layers."""
        if isinstance(v, str):
            return PythonDate.fromisoformat(v)
        return v

    @field_validator("time", mode="before")
    @classmethod
    def parse_flexible_time(cls, v):
        """Allows parsing raw string times or empty strings gracefully."""
        if isinstance(v, str):
            if not v.strip():
                return None
            # Handle standard ISO or short format (HH:MM) safely
            if len(v) == 5:
                return PythonTime.fromisoformat(f"{v}:00")
            return PythonTime.fromisoformat(v)
        return v


class InteractionCreate(InteractionBase):
    """Schema context used explicitly when parsing inbound interaction creation payloads."""
    pass


class InteractionUpdate(BaseModel):
    """
    Schema supporting full or partial record mutations.
    All fields are marked optional to satisfy clean REST dynamic updates.
    """
    doctor_name: Optional[str] = Field(None, max_length=255)
    hospital_name: Optional[str] = Field(None, max_length=255)
    interaction_type: Optional[str] = Field(None, max_length=100)
    date: Optional[PythonDate] = None
    time: Optional[PythonTime] = None
    attendees: Optional[List[str]] = None
    products_discussed: Optional[List[str]] = None
    topics_discussed: Optional[List[str]] = None
    materials_shared: Optional[List[str]] = None
    samples_distributed: Optional[List[str]] = None
    sentiment: Optional[str] = None
    outcome: Optional[str] = None
    follow_up: Optional[str] = None
    ai_summary: Optional[str] = None
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0)


class InteractionResponse(InteractionBase):
    """
    Outbound response schema encapsulating database engine persistence traits.
    Appends execution audit tracking fields cleanly.
    """
    id: int
    created_at: datetime

    class Config:
        # Enables direct hydration from SQLAlchemy ORM records automatically
        from_attributes = True


class ChatRequest(BaseModel):
    """Data contract representing incoming user text payloads directed toward the AI Chat workflow."""
    text: str = Field(..., description="Natural language interaction text written by the medical rep")


class ChatResponse(BaseModel):
    """
    Structured dynamic output parsing package containing extracted fields,
    confidence metrics, and data anomalies identified by the LangGraph flow.
    """
    extracted_data: InteractionCreate = Field(..., description="Structured JSON values parsed from text")
    missing_fields: List[str] = Field(default_factory=list, description="Fields flagged as missing or incomplete")
    suggested_follow_up: Optional[str] = Field(None, description="LLM derived action plan suggestions")