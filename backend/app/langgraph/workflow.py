import json
import logging
from typing import Any, Dict, List

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.utils.function_calling import convert_to_openai_tool
from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, END
from app.langgraph.state import AgentState
from app.langgraph.groq_client import get_llm
from app.langgraph.tools import generate_summary_tool, suggest_follow_up_tool

logger = logging.getLogger("agent_workflow")

# ==============================================================================
# PYDANTIC EXTRACTION ARCHITECTURE
# ==============================================================================

class StructuralHCPExtraction(BaseModel):
    """
    Structured extraction schema targeting gemma2-9b-it capabilities.
    Forces the LLM to yield true type configurations mapping directly to the database.
    """
    doctor_name: str = Field(..., description="Name of the doctor. Extract exactly as written or implied.")
    hospital_name: str = Field("Unknown", description="Name of the clinic or hospital.")
    interaction_type: str = Field("Meeting", description="Interaction style. Must be one of: Meeting, Call, Webinar, Email.")
    date: str = Field("", description="Date of the encounter in YYYY-MM-DD format.")
    time: str = Field("", description="Time of the encounter in HH:MM format.")
    attendees: List[str] = Field(default_factory=list, description="List of other individuals present.")
    products_discussed: List[str] = Field(default_factory=list, description="Medicines, therapeutics, or pharmaceuticals discussed.")
    topics_discussed: List[str] = Field(default_factory=list, description="Clinical or organizational topics touched upon.")
    materials_shared: List[str] = Field(default_factory=list, description="Brochures, clinical trials, or whitepapers provided.")
    samples_distributed: List[str] = Field(default_factory=list, description="Any specific pharmaceutical samples handed out.")
    sentiment: str = Field("Neutral", description="Calculated HCP tone: Positive, Neutral, or Negative.")
    outcome: str = Field("", description="Direct outcomes, requests, or core decisions reached.")
    follow_up: str = Field("", description="Actionable future appointments or activities explicitly requested.")
    confidence_score: float = Field(..., description="Calculated metric from 0.0 to 1.0 reflecting completeness of raw text input.")

# ==============================================================================
# GRAPH CORE NODE CONTROLLERS
# ==============================================================================

async def extract_entities_node(state: AgentState) -> Dict[str, Any]:
    """
    Node responsible for processing the input text transcript, executing structural 
    entity parsing, and evaluating basic sentiment and baseline data completeness.
    """
    logger.info("Entering extract_entities_node...")
    
    # Extract the last user statement from the state loop context
    user_input = ""
    for msg in reversed(state.get("messages", [])):
        if isinstance(msg, HumanMessage) or hasattr(msg, "content"):
            user_input = msg.content
            break
            
    if not user_input:
        return {"extracted_data": {}, "confidence_score": 0.0, "sentiment": "Neutral"}

    llm = get_llm(temperature=0.0)
    
    # Bind structured formatting capability cleanly to the model schema interface
    structured_llm = llm.with_structured_output(StructuralHCPExtraction)
    
    system_prompt = (
        "You are an expert pharmaceutical CRM data extraction agent. "
        "Analyze the user's unstructured notes regarding a field interaction with a Healthcare Professional (HCP) "
        "and accurately extract values into the requested JSON schema parameters. "
        "Be conservative with your confidence_score: evaluate a 1.0 only if all core parameters are present. "
        "If specific entities cannot be extracted from the text, use empty configurations or default values."
    )
    
    try:
        extraction = await structured_llm.ainvoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_input)
        ])

        extracted_dict = extraction.model_dump()

        return {
            "extracted_data": extracted_dict,
            "confidence_score": extracted_dict.get("confidence_score", 0.5),
            "sentiment": extracted_dict.get("sentiment", "Neutral"),
        }

    except Exception as e:
        logger.error(f"Error encountered during structured extraction node routing: {str(e)}")

        return {
            "extracted_data": {
                "doctor_name": "",
                "hospital_name": "",
                "interaction_type": "Meeting",
                "date": "",
                "time": "",
                "attendees": [],
                "products_discussed": [],
                "topics_discussed": [],
                "materials_shared": [],
                "samples_distributed": [],
                "sentiment": "Neutral",
                "outcome": "",
                "follow_up": "",
                "ai_summary": "",
                "confidence_score": 0.0,
            },
            "confidence_score": 0.0,
            "sentiment": "Neutral",
        }


async def enrich_analytics_node(state: AgentState) -> Dict[str, Any]:
    """
    Node leveraging dedicated LangChain analytical tools to construct advanced,
    high-grade operational summaries and strategic next-step follow-up timelines.
    """
    logger.info("Entering enrich_analytics_node...")
    
    user_input = ""
    for msg in reversed(state.get("messages", [])):
        if hasattr(msg, "content"):
            user_input = msg.content
            break

    extracted = state.get("extracted_data", {})
    
    # Invoke modular tools programmatically to build deeper analytical depth
    summary_res = await generate_summary_tool.ainvoke({"transcript_text": user_input})
    follow_up_res = await suggest_follow_up_tool.ainvoke({"transcript_text": user_input})
    
    try:
        summary_data = json.loads(summary_res)
        follow_up_data = json.loads(follow_up_res)
        
        ai_summary = summary_data.get("summary", "Summary compilation failed.")
        suggested_follow_up = follow_up_data.get("suggested_follow_up", "Follow-up mapping failed.")
    except Exception:
        ai_summary = "Failed to parse analytical summary framework."
        suggested_follow_up = "Failed to parse actionable follow-up workflows."

    # Update dynamic extraction payloads cleanly
    extracted["ai_summary"] = ai_summary
    extracted["follow_up"] = extracted.get("follow_up") or suggested_follow_up
    
    # Calculate structural system validation gaps (Missing Field Detection)
    required_fields = ["doctor_name", "hospital_name", "products_discussed", "outcome"]
    missing_fields = []
    
    for field in required_fields:
        val = extracted.get(field)
        if not val or val == "Unknown" or val == []:
            missing_fields.append(field)
            
    return {
        "extracted_data": extracted,
        "suggested_follow_up": suggested_follow_up,
        "missing_fields": missing_fields
    }

# ==============================================================================
# STATE GRAPH COMPILATION PIPELINE
# ==============================================================================

# Initialize state management pipeline using defined state properties
workflow = StateGraph(AgentState)

# Append operational system processing blocks
workflow.add_node("extract_entities", extract_entities_node)
workflow.add_node("enrich_analytics", enrich_analytics_node)

# Map edge links linearly to form a reliable analytics execution chain
workflow.set_entry_point("extract_entities")
workflow.add_edge("extract_entities", "enrich_analytics")
workflow.add_edge("enrich_analytics", END)

# Compile framework into a single production runnable object instance
compiled_graph = workflow.compile()