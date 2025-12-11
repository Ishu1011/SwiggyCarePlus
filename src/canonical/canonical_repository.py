from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .schema.table import CanonicalDish, DishCanonicalMap


class CanonicalRepository:

    async def get_mapping_by_raw_hash(self, db: AsyncSession, raw_hash: str):
        q = select(DishCanonicalMap).where(DishCanonicalMap.raw_hash == raw_hash)
        res = await db.execute(q)
        return res.scalars().first()

    async def get_by_canonical_hash(self, db: AsyncSession, canonical_hash: str):
        q = select(CanonicalDish).where(CanonicalDish.canonical_hash == canonical_hash)
        res = await db.execute(q)
        return res.scalars().first()

    async def create_canonical(
        self,
        db: AsyncSession,
        canonical_hash: str,
        name: str,
        slug: str,
        source_dish_id: int,
    ):
        cd = CanonicalDish(
            canonical_hash=canonical_hash,
            canonical_name=name,
            canonical_slug=slug,
            source_dish_id=source_dish_id,
        )
        db.add(cd)
        await db.commit()
        await db.refresh(cd)
        return cd

    async def map_raw_hash(
        self,
        db: AsyncSession,
        dish_id: int,
        raw_hash: str,
        canonical_id: int,
    ):
        m = DishCanonicalMap(
            dish_id=dish_id,
            canonical_id=canonical_id,
            raw_hash=raw_hash,
        )
        db.add(m)
        await db.commit()
