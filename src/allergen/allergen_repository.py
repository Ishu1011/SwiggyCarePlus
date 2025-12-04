from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.allergen.schema.table import AllergenSummary


class AllergenSummaryRepository:

    async def store(self, db: AsyncSession, dish_id: int, summary: dict):
        """
        Insert or update allergen summary for a dish.
        Equivalent to UPSERT.
        """

        # Check if row exists
        result = await db.execute(
            select(AllergenSummary).where(AllergenSummary.dish_id == dish_id)
        )
        row = result.scalar_one_or_none()

        if row:
            # UPDATE
            row.summary = summary
            await db.commit()
            await db.refresh(row)
            return row

        # INSERT
        new_row = AllergenSummary(
            dish_id=dish_id,
            summary=summary
        )
        db.add(new_row)
        await db.commit()
        await db.refresh(new_row)
        return new_row
