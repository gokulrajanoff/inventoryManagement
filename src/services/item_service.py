"""Item service layer — encapsulates all business logic for items."""
from typing import List, Optional
from src.models.item import Item, ItemCreate, ItemUpdate
from src.database.fake_db import FakeDB


class ItemService:
    """Service class for item-related business logic."""

    def __init__(self, db: FakeDB) -> None:
        """Initialize the service with a database instance."""
        self._db = db

    def create(self, item: ItemCreate) -> Item:
        """Create a new item."""
        return self._db.create_item(item)

    def get_by_id(self, item_id: int) -> Optional[Item]:
        """Get a single item by ID."""
        return self._db.get_item(item_id)

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Item]:
        """List items with pagination."""
        return self._db.get_items(skip=skip, limit=limit)

    def update(self, item_id: int, item_update: ItemUpdate) -> Optional[Item]:
        """Update an existing item."""
        return self._db.update_item(item_id, item_update)

    def delete(self, item_id: int) -> bool:
        """Delete an item by ID."""
        return self._db.delete_item(item_id)