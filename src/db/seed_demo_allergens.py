import asyncio
from sqlalchemy import text
from src.db.session import AsyncSessionLocal
from src.common.logger import get_logger
from src.workers.kafka.canonical_producer import canonical_producer

logger = get_logger(__name__)

async def enqueue_demo_allergens(*workers):
    """Seed one representative per name first, then reuse ingredients for repeats."""
    try:
        for _ in range(90):
            if all(worker.consumer.assignment() for worker in workers):
                break
            await asyncio.sleep(1)
        else:
            logger.warning("Demo processing skipped: consumers not ready")
            return
        async with AsyncSessionLocal() as db:
            result = await db.execute(text("""
                SELECT DISTINCT ON (lower(d.name)) d.id, d.name FROM dishes d
                WHERE NOT EXISTS (
                    SELECT 1 FROM dishes other JOIN allergen_summary a ON a.dish_id=other.id
                    WHERE lower(other.name)=lower(d.name)
                )
                ORDER BY lower(d.name), d.id
            """))
            rows = result.all()
        for dish_id, dish_name in rows:
            await canonical_producer.publish(dish_id, dish_name)
        logger.info("Queued %s distinct demo dishes for allergen processing", len(rows))
        # Poll completed representatives and enqueue their repeats, without hammering the model.
        dispatched = set()
        for _ in range(24):
            await asyncio.sleep(10)
            async with AsyncSessionLocal() as db:
                result = await db.execute(text("""
                    SELECT d.id, d.name FROM dishes d
                    WHERE NOT EXISTS (SELECT 1 FROM allergen_summary a WHERE a.dish_id=d.id)
                      AND EXISTS (
                          SELECT 1 FROM dishes other JOIN allergen_summary a ON a.dish_id=other.id
                          WHERE lower(other.name)=lower(d.name)
                      )
                    ORDER BY d.id
                """))
                repeats = result.all()
                pending = (await db.execute(text("SELECT count(*) FROM dishes d WHERE NOT EXISTS (SELECT 1 FROM allergen_summary a WHERE a.dish_id=d.id)"))).scalar_one()
            for dish_id, dish_name in repeats:
                if dish_id not in dispatched:
                    await canonical_producer.publish(dish_id, dish_name)
                    dispatched.add(dish_id)
            if not pending:
                logger.info("Demo catalog allergen generation complete")
                return
        logger.info("Demo allergen bootstrap completed its bounded processing window")
    except Exception:
        logger.exception("Unable to enqueue demo dishes")
