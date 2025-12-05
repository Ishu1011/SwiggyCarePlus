from collections import defaultdict
from typing import List, Dict, Optional

from src.common.constants import CONSTANTS
from src.db.session import AsyncSessionLocal
from src.allergen.allergen_repository import AllergenSummaryRepository


class AllergenService:

    def __init__(self):
        self.INGREDIENT_TO_ALLERGEN = CONSTANTS.INGREDIENT_TO_ALLERGEN
        self.ALLERGENS = CONSTANTS.ALLERGENS
        self.repo = AllergenSummaryRepository()

    def ingredient_to_allergen(self, ingredient_token: str) -> Optional[str]:
        token = ingredient_token.lower().replace(" ", "_")

        for key, allergen in self.INGREDIENT_TO_ALLERGEN.items():
            if key in token:
                return allergen

        return None

    def compute_allergen_summary(self, ingredients: List[Dict]) -> Dict[str, float]:
        summary = defaultdict(float)

        for item in ingredients:
            ing = item.get("ingredient", "")
            prob = float(item.get("probability", 1.0))

            allergen = self.ingredient_to_allergen(ing)
            if not allergen:
                continue

            summary[allergen] += prob

        # Cap at 1.0
        final = {}
        for allergen in self.ALLERGENS:
            final[allergen] = min(1.0, summary.get(allergen, 0.0))

        return final

    async def compute_and_store(self, dish_id: int, ingredients: List[Dict]):
        # 1. compute summary
        summary = self.compute_allergen_summary(ingredients)

        # 2. save in allergen_summary table
        async with AsyncSessionLocal() as db:
            await self.repo.store(db, dish_id, summary)

        return summary
