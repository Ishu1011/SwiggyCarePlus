# canonical/canonical_repository.py
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .schema.table import CanonicalDish

class CanonicalRepository:

    async def get_by_hash(self, db: AsyncSession, canonical_hash: str):
        q = select(CanonicalDish).where(CanonicalDish.canonical_hash == canonical_hash)
        return (await db.execute(q)).scalar_one_or_none()

    async def create(self, db: AsyncSession, canonical_hash: str, name: str, slug: str):
        cd = CanonicalDish(
            canonical_hash=canonical_hash,
            canonical_name=name,
            canonical_slug=slug
        )
        db.add(cd)
        await db.commit()
        await db.refresh(cd)
        return cd

    async def map_raw_hash(self, db: AsyncSession, dish_id: int, raw_hash: str, canonical_id: int):
        from src.dish.dish_repository import DishRepository
        repo = DishRepository()
        await repo.map_to_canonical(db, dish_id, canonical_id, raw_hash)
