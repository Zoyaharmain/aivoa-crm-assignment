from typing import Annotated, List, Optional, Dict, Any
from typing_extensions import TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """
    State definition for the LangGraph HCP Interaction logging workflow.
    Tracks structural dialogue message matrices and records runtime parameters
    extracted by conversational entity analysis execution cycles.
    """
    # --- Conversation State Matrix ---
    # Appends new communication text segments chronologically without mutating past frames
    messages: Annotated[List[BaseMessage], add_messages]
    
    # --- Extracted HCP Structural Payload ---
    # The running object capturing interaction parameters parsed by the LLM
    extracted_data: Dict[str, Any]
    
    # --- AI Layer Diagnostics ---
    # Tracks identified fields that are mandatory but missing from conversational context
    missing_fields: List[str]
    
    # Textual follow up directives suggested by diagnostic analytics tools
    suggested_follow_up: Optional[str]
    
    # Quantitative performance rating indicating processing reliability
    confidence_score: float
    
    # Qualitative categorization detailing the calculated mood of the physician
    sentiment: str