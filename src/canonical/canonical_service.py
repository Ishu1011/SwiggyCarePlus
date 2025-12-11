from .canonical_utils import clean_name, canonical_slug, sha1_hash
from .canonical_repository import CanonicalRepository
from sqlalchemy.ext.asyncio import AsyncSession


class CanonicalService:
    def __init__(self):
        self.repo = CanonicalRepository()

    async def compute_raw_hash(self, raw_name: str) -> str:
        # You can replace clean_name with a more "raw" cleaner if you want
        return sha1_hash(clean_name(raw_name))

    async def compute_canonical_hash(self, normalized_name: str) -> str:
        slug = canonical_slug(normalized_name)
        return sha1_hash(slug), slug

    async def process_dish(
        self,
        db: AsyncSession,
        dish_id: int,
        raw_name: str,
        normalized_name: str,
    ):
        """
        Flow:
          1. raw_hash → check DishCanonicalMap
          2. if not, canonical_hash → check CanonicalDish
          3. if not, create new canonical + map
        Returns dict with:
          - status: "raw-hit" | "canonical-hit" | "new"
          - canonical_id
          - dish_id_for_reuse (None for "new")
        """
        # 1️⃣ RAW HASH
        raw_hash = sha1_hash(clean_name(raw_name))
        canonical_hash, slug = await self.compute_canonical_hash(normalized_name)

        # First: raw hash lookup
        mapping = await self.repo.get_mapping_by_raw_hash(db, raw_hash)
        if mapping:
            return {
                "status": "raw-hit",
                "canonical_id": mapping.canonical_id,
                "dish_id_for_reuse": mapping.dish_id,
                "raw_hash": raw_hash,
            }

        # 2️⃣ CANONICAL HASH LOOKUP
        existing = await self.repo.get_by_canonical_hash(db, canonical_hash)
        if existing:
            # Map this new raw_hash to existing canonical
            await self.repo.map_raw_hash(db, dish_id, raw_hash, existing.id)

            return {
                "status": "canonical-hit",
                "canonical_id": existing.id,
                "dish_id_for_reuse": existing.source_dish_id,
                "raw_hash": raw_hash,
            }

        # 3️⃣ NEW CANONICAL DISH
        new_can = await self.repo.create_canonical(
            db,
            canonical_hash=canonical_hash,
            name=normalized_name,
            slug=slug,
            source_dish_id=dish_id,  # first dish becomes source
        )

        await self.repo.map_raw_hash(db, dish_id, raw_hash, new_can.id)

        return {
            "status": "new",
            "canonical_id": new_can.id,
            "dish_id_for_reuse": None,
            "raw_hash": raw_hash,
        }
