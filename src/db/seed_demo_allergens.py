import asyncio
from sqlalchemy import text
from src.db.session import AsyncSessionLocal
from src.common.logger import get_logger
from src.workers.kafka.canonical_producer import canonical_producer

logger = get_logger(__name__)

async def enqueue_demo_allergens(canonical_worker):
    """Opt-in bootstrap for mock catalog; reuse completed results across restarts."""
    try:
        for _ in range(60):
            if canonical_worker.consumer.assignment():
                break
            await asyncio.sleep(1)
        else:
            logger.warning("Demo processing skipped: canonical consumer not ready")
            return
        async with AsyncSessionLocal() as db:
            result = await db.execute(text(
                "SELECT d.id, d.name FROM dishes d "
                "WHERE NOT EXISTS (SELECT 1 FROM allergen_summary a WHERE a.dish_id=d.id) "
                "ORDER BY d.id LIMIT 24"
            ))
            rows = result.all()
        for dish_id, dish_name in rows:
            await canonical_producer.publish(dish_id, dish_name)
        logger.info("Queued %s demo dishes for allergen processing", len(rows))
    except Exception:
        logger.exception("Unable to enqueue demo dishes")
