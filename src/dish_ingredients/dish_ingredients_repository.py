from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from src.dish_ingredients.schema.table import DishIngredient
from src.canonical.schema.table import DishCanonicalMap
from src.dish_ingredients.schema.table import DishIngredient

class DishIngredientsRepository:

    async def upsert_ingredients(self, db: AsyncSession, *, dish_id: int, ingredients: list):
        # Check if record exists
        q = select(DishIngredient).where(DishIngredient.dish_id == dish_id)
        existing = await db.execute(q)
        existing = existing.scalar_one_or_none()

        if existing:
            # update JSONB
            stmt = (
                update(DishIngredient)
                .where(DishIngredient.dish_id == dish_id)
                .values(ingredients=ingredients)
            )
            await db.execute(stmt)
            await db.commit()
            return existing

        # create new row
        obj = DishIngredient(dish_id=dish_id, ingredients=ingredients)
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj

    async def get_by_dish(self, db: AsyncSession, dish_id: int):
        query = select(DishIngredient.ingredients).where(DishIngredient.dish_id == dish_id)
        result = await db.execute(query)

        ingredients = result.scalars().first()

        # print("\n================ DISH INGREDIENT DEBUG ================")
        # print(f"🔎 get_by_dish for dish_id={dish_id} returned:", ingredients)

        return ingredients  

    
    async def get_by_canonical(self, db: AsyncSession, canonical_id: int):

        print("\n================ CANONICAL INGREDIENT DEBUG ================")
        print(f"🔎 Looking up ingredients for canonical_id = {canonical_id}")

        # 1️⃣ Print mapping rows
        q_map = select(
            DishCanonicalMap.id,
            DishCanonicalMap.dish_id,
            DishCanonicalMap.canonical_id
        ).where(DishCanonicalMap.canonical_id == canonical_id)

        map_rows = (await db.execute(q_map)).all()
        print("📌 dish_canonical_map rows:")
        for row in map_rows:
            print("   →", row)

        # 2️⃣ Print ingredients for debug (BUT DO NOT RETURN ORM OBJECTS)
        for row in map_rows:
            dish_id = row.dish_id
            q_ing = select(DishIngredient.ingredients).where(DishIngredient.dish_id == dish_id)
            ing_rows = (await db.execute(q_ing)).all()

            print(f"📌 ingredients for dish_id={dish_id}:")
            for ing in ing_rows:
                print("   →", ing)

        # 3️⃣ Return SAFE JSON list
        q = (
            select(DishIngredient.ingredients)
            .join(DishCanonicalMap, DishCanonicalMap.dish_id == DishIngredient.dish_id)
            .where(DishCanonicalMap.canonical_id == canonical_id)
            .limit(1)
        )

        result = await db.execute(q)
        ingredients = result.scalars().first()

        print("📌 FINAL JOIN RESULT =", ingredients)
        print("============================================================\n")

        return ingredients

