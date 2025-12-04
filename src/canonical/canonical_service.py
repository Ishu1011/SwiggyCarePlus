# canonical/canonical_service.py
from .canonical_utils import clean_name, canonical_slug, sha1_hash
from .canonical_repository import CanonicalRepository
from src.db.session import AsyncSessionLocal

class CanonicalService:

    def __init__(self):
        self.repo = CanonicalRepository()

    async def resolve_raw_hash(self, raw_name: str) -> str:
        return sha1_hash(clean_name(raw_name))

    async def canonicalize_and_store(self, dish_id: int, normalized_name: str, raw_hash: str):
        slug = canonical_slug(normalized_name)
        canonical_hash = sha1_hash(slug)

        async with AsyncSessionLocal() as db:
            existing = await self.repo.get_by_hash(db, canonical_hash)

            if existing:
                await self.repo.map_raw_hash(db, dish_id, raw_hash, existing.id)
                return existing.id, False

            created = await self.repo.create(db, canonical_hash, normalized_name, slug)
            await self.repo.map_raw_hash(db, dish_id, raw_hash, created.id)
            return created.id, True
