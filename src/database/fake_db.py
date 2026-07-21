"""In-memory database implementation."""
from typing import Dict, List, Optional
from src.models.item import Item, ItemCreate, ItemUpdate


class FakeDB:
    """Simple in-memory database for items."""

    def __init__(self):
        self._items: Dict[int, Item] = {}
        self._next_id: int = 1
        # Initialize with some sample data
        self._initialize_sample_data()

    def _initialize_sample_data(self) -> None:
        """Initialize with sample items."""
        sample_items = [
            ItemCreate(name="Laptop", description="High-performance laptop", price=999.99, quantity=10),
            ItemCreate(name="Mouse", description="Wireless mouse", price=29.99, quantity=50),
            ItemCreate(name="Keyboard", description="Mechanical keyboard", price=79.99, quantity=30),
        ]
        for item in sample_items:
            self.create_item(item)

    def create_item(self, item: ItemCreate) -> Item:
        """Create a new item."""
        new_item = Item(id=self._next_id, **item.model_dump())
        self._items[self._next_id] = new_item
        self._next_id += 1
        return new_item

    def get_item(self, item_id: int) -> Optional[Item]:
        """Get an item by ID."""
        return self._items.get(item_id)

    def get_items(self, skip: int = 0, limit: int = 100) -> List[Item]:
        """Get a list of items with pagination."""
        items = list(self._items.values())
        return items[skip:skip + limit]

    def update_item(self, item_id: int, item_update: ItemUpdate) -> Optional[Item]:
        """Update an existing item."""
        if item_id not in self._items:
            return None

        existing_item = self._items[item_id]
        update_data = item_update.model_dump(exclude_unset=True)
        updated_item = existing_item.model_copy(update=update_data)
        self._items[item_id] = updated_item
        return updated_item

    def delete_item(self, item_id: int) -> bool:
        """Delete an item by ID."""
        if item_id in self._items:
            del self._items[item_id]
            return True
        return False


# Global database instance
db = FakeDB()