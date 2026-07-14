import logging
from typing import List, Optional
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Interaction
from app.schemas import InteractionCreate, InteractionUpdate

# Configure standard structural trace logging
logger = logging.getLogger("crud")


async def create_interaction(db: AsyncSession, interaction_in: InteractionCreate) -> Interaction:
    """
    Persists a newly logged HCP interaction record into PostgreSQL.
    Converts the validated validation Pydantic schema model directly into an ORM entity.
    """
    db_interaction = Interaction(**interaction_in.model_dump())
    db.add(db_interaction)
    await db.commit()
    await db.refresh(db_interaction)
    return db_interaction


async def get_interaction_by_id(db: AsyncSession, interaction_id: int) -> Optional[Interaction]:
    """
    Fetches a unique interaction record using its primary key signature.
    Returns None if no relational entity matches the id parameter.
    """
    statement = select(Interaction).where(Interaction.id == interaction_id)
    result = await db.execute(statement)
    return result.scalar_one_or_none()


async def get_interactions(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Interaction]:
    """
    Retrieves a list of interaction logs with explicit pagination bounds.
    Ordered by descending creation time to display recent entries first on the dashboard.
    """
    statement = (
        select(Interaction)
        .order_by(Interaction.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(statement)
    return list(result.scalars().all())


async def update_interaction(
    db: AsyncSession, db_interaction: Interaction, interaction_in: InteractionUpdate
) -> Interaction:
    """
    Applies updates to an existing interaction record.
    Supports partial attribute modifications by filtering out unset or null data fields cleanly.
    """
    # Exclude unset fields to ensure we only update provided modifications
    update_data = interaction_in.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(db_interaction, field, value)
        
    db.add(db_interaction)
    await db.commit()
    await db.refresh(db_interaction)
    return db_interaction


async def delete_interaction(db: AsyncSession, interaction_id: int) -> bool:
    """
    Removes an interaction record from the database based on its ID.
    Returns True if an entry was removed, and False if no record matched the query parameters.
    """
    statement = delete(Interaction).where(Interaction.id == interaction_id)
    result = await db.execute(statement)
    await db.commit()
    
    # Check rowcount to verify if an actual record was altered
    return result.rowcount > 0


async def search_interactions_by_doctor(db: AsyncSession, search_term: str) -> List[Interaction]:
    """
    Searches interactions using a partial, case-insensitive match on the doctor's name field.
    Provides data lookups for the conversational AI agent's internal toolsets.
    """
    statement = (
        select(Interaction)
        .where(Interaction.doctor_name.ilike(f"%{search_term}%"))
        .order_by(Interaction.created_at.desc())
    )
    result = await db.execute(statement)
    return list(result.scalars().all())