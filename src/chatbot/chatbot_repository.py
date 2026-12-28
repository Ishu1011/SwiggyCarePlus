from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlglot import parse, exp

_ALLOWED = {
    exp.Select, exp.From, exp.Table, exp.TableAlias, exp.Identifier,
    exp.Column, exp.Star, exp.Join, exp.Where, exp.And, exp.Or, exp.Paren,
    exp.ILike, exp.Like, exp.GT, exp.GTE, exp.LT, exp.LTE, exp.EQ, exp.NEQ,
    exp.Literal, exp.Boolean, exp.Order, exp.Ordered, exp.Limit,
    exp.Is, exp.Null, exp.Not, exp.Between, exp.In,
}
_COLUMNS = {
    "d": {"id", "restaurant_id", "name", "description", "rating", "price", "is_active", "is_veg", "image_url"},
    "r": {"id", "name", "city", "address", "rating", "delivery_time", "is_active"},
}

def validated_sql(sql: str) -> str:
    statements = parse(sql, read="postgres")
    if len(statements) != 1 or type(statements[0]) is not exp.Select:
        raise ValueError("Only one food catalog SELECT is allowed")
    query = statements[0]
    if any(type(node) not in _ALLOWED for node in query.walk()):
        raise ValueError("Unsupported query expression")
    tables = list(query.find_all(exp.Table))
    if not tables or any(t.db or t.catalog or (t.name, t.alias) not in {("dishes", "d"), ("restaurants", "r")} for t in tables):
        raise ValueError("Only food catalog tables are allowed")
    if len(query.expressions) != 1 or query.expressions[0].sql() != "d.*":
        raise ValueError("Only dish records can be returned")
    if any(c.table not in _COLUMNS or (not isinstance(c.this, exp.Star) and c.name not in _COLUMNS[c.table]) for c in query.find_all(exp.Column)):
        raise ValueError("Unsupported catalog column")
    return query.limit(100).sql(dialect="postgres")

class ChatbotRepository:
    async def execute_sql(self, sql: str, db: AsyncSession):
        try:
            safe_sql = validated_sql(sql)
        except Exception:
            raise ValueError("Could not safely interpret that food query")
        result = await db.execute(text(safe_sql))
        return [dict(row) for row in result.mappings().all()]
