import asyncpg
from dataclasses import dataclass


@dataclass
class ItemEntry:
    item_id: int
    user_id: int
    title: str
    description: str


class ItemStorage:
    def __init__(self):
        self._pool: asyncpg.Pool | None = None

    async def connect(self) -> None:
        self._pool = await asyncpg.create_pool()

    async def disconnect(self) -> None:
        if self._pool:
            await self._pool.close()

    async def create_tables_structure(self) -> None:
        query = """
        CREATE TABLE IF NOT EXISTS items (
            item_id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL
        );
        """
        await self._pool.execute(query)

    async def save_items(self, items: list[ItemEntry]) -> None:
        values = [(i.item_id, i.user_id, i.title, i.description) for i in items]
        query = "INSERT INTO items (item_id, user_id, title, description) VALUES ($1, $2, $3, $4)"
        await self._pool.executemany(query, values)

    async def find_similar_items(
        self, user_id: int, title: str, description: str
    ) -> list[ItemEntry]:
        query = (
            "SELECT * FROM items WHERE user_id = $1 AND title = $2 AND description = $3"
        )
        rows = await self._pool.fetch(query, user_id, title, description)
        return [ItemEntry(**dict(row)) for row in rows]
