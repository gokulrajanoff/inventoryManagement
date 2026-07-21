"""Item service layer — encapsulates all business logic for items."""
from typing import List, Optional
from src.models.item import Item, ItemCreate, ItemUpdate
from src.database.mongodb import Database


class ItemService:
    """Service class for item-related business logic."""

    def __init__(self, db: Database) -> None:
        """Initialize the service with a database instance."""
        self._db = db

    async def create(self, item: ItemCreate) -> Item:
        """Create a new item."""
        return await self._db.create_item(item)

    async def get_by_id(self, item_id: str) -> Optional[Item]:
        """Get a single item by ID."""
        return await self._db.get_item(item_id)

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Item]:
        """List items with pagination."""
        return await self._db.get_items(skip=skip, limit=limit)

    async def update(self, item_id: str, item_update: ItemUpdate) -> Optional[Item]:
        """Update an existing item."""
        return await self._db.update_item(item_id, item_update)

    async def delete(self, item_id: str) -> bool:
        """Delete an item by ID."""
        return await self._db.delete_item(item_id)