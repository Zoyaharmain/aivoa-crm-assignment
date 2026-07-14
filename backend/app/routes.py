import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from langchain_core.messages import HumanMessage

from app.database import get_db
from app.schemas import (
    InteractionCreate, 
    InteractionUpdate, 
    InteractionResponse, 
    ChatRequest, 
    ChatResponse
)
from app.crud import (
    create_interaction, 
    get_interaction_by_id, 
    get_interactions, 
    update_interaction, 
    delete_interaction
)
from app.langgraph.workflow import compiled_graph

logger = logging.getLogger("api_routes")

# Initialize the modular APIRouter package instance
router = APIRouter(prefix="/interaction", tags=["HCP Interactions"])


# ==============================================================================
# AI INTELLIGENCE & CHAT PARSING ENDPOINT
# ==============================================================================

@router.post("/chat", response_model=ChatResponse, status_code=status.HTTP_200_OK)
async def process_conversational_chat(request: ChatRequest):
    """
    Processes natural language field representative notes using the LangGraph engine.
    Extracts structured HCP entries, detects missing information gaps, and suggests 
    targeted follow-up strategies before returning the payload to populate the React form.
    """
    if not request.text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Input conversation text transcript cannot be empty."
        )
        
    try:
        # Initialize LangGraph compilation state payload
        initial_state = {
            "messages": [HumanMessage(content=request.text)],
            "extracted_data": {},
            "missing_fields": [],
            "suggested_follow_up": None,
            "confidence_score": 0.0,
            "sentiment": "Neutral"
        }
        
        # Invoke the compiled state graph pipeline asynchronously
        final_state = await compiled_graph.ainvoke(initial_state)
        
        # Structure the final execution context into the standard validation contract
        return ChatResponse(
            extracted_data=final_state.get("extracted_data", {}),
            missing_fields=final_state.get("missing_fields", []),
            suggested_follow_up=final_state.get("suggested_follow_up")
        )
        
    except Exception as e:
        logger.error(f"Error encountered during LangGraph execution pipeline: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI Engine failed to process conversation note frame: {str(e)}"
        )


# ==============================================================================
# STANDARD CRUD ENTITY MANAGEMENT ENDPOINTS
# ==============================================================================

@router.post("", response_model=InteractionResponse, status_code=status.HTTP_201_CREATED)
async def log_new_interaction(interaction: InteractionCreate, db: AsyncSession = Depends(get_db)):
    """
    Creates a new HCP interaction log entry inside PostgreSQL from structured form submissions.
    """
    try:
        return await create_interaction(db, interaction)
    except Exception as e:
        logger.error(f"Failed to append structured interaction block: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Database constraint validation violation: {str(e)}"
        )


@router.get("", response_model=List[InteractionResponse], status_code=status.HTTP_200_OK)
async def fetch_paginated_interactions(
    skip: int = 0, 
    limit: int = 100, 
    db: AsyncSession = Depends(get_db)
):
    """
    Retrieves historical interaction records sorted by recent timeline additions.
    """
    return await get_interactions(db, skip=skip, limit=limit)


@router.get("/{id}", response_model=InteractionResponse, status_code=status.HTTP_200_OK)
async def fetch_interaction_detail(id: int, db: AsyncSession = Depends(get_db)):
    """
    Fetches details for a single interaction log based on its unique primary ID.
    """
    record = await get_interaction_by_id(db, id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"HCP Interaction record with identifier {id} does not exist."
        )
    return record


@router.put("/{id}", response_model=InteractionResponse, status_code=status.HTTP_200_OK)
async def modify_interaction_record(
    id: int, 
    interaction_update: InteractionUpdate, 
    db: AsyncSession = Depends(get_db)
):
    """
    Updates an existing interaction record. Supports full or partial schema parameter sets.
    """
    db_record = await get_interaction_by_id(db, id)
    if not db_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"HCP Interaction record with identifier {id} does not exist."
        )
    return await update_interaction(db, db_record, interaction_update)


@router.delete("/{id}", status_code=status.HTTP_200_OK)
async def purge_interaction_record(id: int, db: AsyncSession = Depends(get_db)):
    """
    Permanently deletes a targeted interaction tracking index from the database registry.
    """
    success = await delete_interaction(db, id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"HCP Interaction record with identifier {id} could not be resolved."
        )
    return {"status": "success", "message": f"Interaction {id} deleted successfully."}