import json
import logging
from datetime import date
from typing import List, Optional
from langchain_core.tools import tool
from pydantic import BaseModel, Field

from app.database import AsyncSessionLocal
from app.crud import (
    create_interaction, 
    update_interaction, 
    get_interaction_by_id, 
    search_interactions_by_doctor
)
from app.schemas import InteractionCreate, InteractionUpdate
from app.langgraph.groq_client import get_llm

logger = logging.getLogger("agent_tools")

# ==============================================================================
# PYDANTIC ARGUMENT SCHEMAS FOR STRICT TOOL INPUT VALIDATION
# ==============================================================================

class LogInteractionInput(BaseModel):
    interaction_data: dict = Field(..., description="Complete structured dictionary matching the InteractionCreate schema.")

class EditInteractionInput(BaseModel):
    interaction_id: int = Field(..., description="The unique database primary key ID of the interaction to modify.")
    updated_data: dict = Field(..., description="Key-value pairs matching the InteractionUpdate schema fields to be modified.")

class SearchInteractionInput(BaseModel):
    doctor_name: str = Field(..., description="The partial or complete name of the physician to search for.")

class GenerateSummaryInput(BaseModel):
    transcript_text: str = Field(..., description="The conversational transcript or unstructured text notes from the meeting.")

class SuggestFollowUpInput(BaseModel):
    transcript_text: str = Field(..., description="The conversational transcript or notes detailing the outcomes and next steps.")

# ==============================================================================
# LANGCHAIN AGENT TOOLS IMPLEMENTATION
# ==============================================================================

@tool("log_interaction", args_schema=LogInteractionInput)
async def log_interaction_tool(interaction_data: dict) -> str:
    """
    Persists a fully structured interaction record to the PostgreSQL database.
    Expects all primary entity extraction parameters to be populated.
    """
    try:
        # Guarantee date format handles today dynamically if omitted by LLM parsing
        if "date" not in interaction_data or not interaction_data["date"]:
            interaction_data["date"] = date.today().isoformat()
            
        validated_in = InteractionCreate(**interaction_data)
        async with AsyncSessionLocal() as db:
            record = await create_interaction(db, validated_in)
            return json.dumps({
                "status": "success", 
                "message": f"Successfully logged interaction with ID {record.id}", 
                "record": record.to_dict()
            })
    except Exception as e:
        logger.error(f"Error executing log_interaction_tool: {str(e)}")
        return json.dumps({"status": "error", "message": str(e)})


@tool("edit_interaction", args_schema=EditInteractionInput)
async def edit_interaction_tool(interaction_id: int, updated_data: dict) -> str:
    """
    Modifies an existing interaction log entry inside the database.
    Applies partial updates dynamically without overwriting unmodified fields.
    """
    try:
        async with AsyncSessionLocal() as db:
            db_record = await get_interaction_by_id(db, interaction_id)
            if not db_record:
                return json.dumps({"status": "error", "message": f"Interaction log with ID {interaction_id} not found."})
            
            validated_update = InteractionUpdate(**updated_data)
            updated_record = await update_interaction(db, db_record, validated_update)
            return json.dumps({
                "status": "success",
                "message": f"Successfully updated interaction with ID {interaction_id}",
                "record": updated_record.to_dict()
            })
    except Exception as e:
        logger.error(f"Error executing edit_interaction_tool: {str(e)}")
        return json.dumps({"status": "error", "message": str(e)})


@tool("search_interaction", args_schema=SearchInteractionInput)
async def search_interaction_tool(doctor_name: str) -> str:
    """
    Searches historical interaction entries using a partial or full name match on the doctor's name field.
    Useful to reference recent contextual touchpoints with a specific HCP.
    """
    try:
        async with AsyncSessionLocal() as db:
            results = await search_interactions_by_doctor(db, doctor_name)
            serialized_results = [r.to_dict() for r in results]
            return json.dumps({"status": "success", "count": len(serialized_results), "data": serialized_results})
    except Exception as e:
        logger.error(f"Error executing search_interaction_tool: {str(e)}")
        return json.dumps({"status": "error", "message": str(e)})


@tool("generate_summary", args_schema=GenerateSummaryInput)
async def generate_summary_tool(transcript_text: str) -> str:
    """
    Analyzes unstructured notes or a meeting transcript to extract a concise,
    clinical-grade summary suitable for pharmaceutical CRM tracking records.
    """
    try:
        llm = get_llm(temperature=0.1)
        prompt = (
            f"Synthesize the following clinical meeting notes into a single, concise professional summary. "
            f"Focus exclusively on administrative touchpoints, scientific exchange, and action items.\n\n"
            f"Notes:\n{transcript_text}"
        )
        response = await llm.ainvoke(prompt)
        return json.dumps({"status": "success", "summary": response.content.strip()})
    except Exception as e:
        logger.error(f"Error executing generate_summary_tool: {str(e)}")
        return json.dumps({"status": "error", "message": str(e)})


@tool("suggest_follow_up", args_schema=SuggestFollowUpInput)
async def suggest_follow_up_tool(transcript_text: str) -> str:
    """
    Evaluates field representative notes to determine optimal clinical follow-up activities,
    suggesting timeline windows and materials to deliver on the next historical milestone.
    """
    try:
        llm = get_llm(temperature=0.2)
        prompt = (
            f"Based on the following medical interaction notes, suggest actionable next steps for the pharmaceutical sales representative. "
            f"Include targeted follow-up actions and appropriate reference materials to distribute.\n\n"
            f"Notes:\n{transcript_text}"
        )
        response = await llm.ainvoke(prompt)
        return json.dumps({"status": "success", "suggested_follow_up": response.content.strip()})
    except Exception as e:
        logger.error(f"Error executing suggest_follow_up_tool: {str(e)}")
        return json.dumps({"status": "error", "message": str(e)})