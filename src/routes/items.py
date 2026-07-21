"""Items API routes."""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import List
from src.models.item import Item, ItemCreate, ItemUpdate
from src.services.item_service import ItemService
from src.database.mongodb import db

router = APIRouter(prefix="/items", tags=["items"])


def get_item_service() -> ItemService:
    """Dependency provider for ItemService."""
    return ItemService(db)


@router.post("", response_model=Item, status_code=status.HTTP_201_CREATED)
async def create_item(
    item: ItemCreate,
    service: ItemService = Depends(get_item_service),
) -> Item:
    """Create a new item."""
    return await service.create(item)


@router.get("", response_model=List[Item])
async def list_items(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of items to return"),
    service: ItemService = Depends(get_item_service),
) -> List[Item]:
    """List all items with pagination."""
    return await service.get_all(skip=skip, limit=limit)


@router.get("/{item_id}", response_model=Item)
async def get_item(
    item_id: str,
    service: ItemService = Depends(get_item_service),
) -> Item:
    """Get an item by ID."""
    item = await service.get_by_id(item_id)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found",
        )
    return item


@router.patch("/{item_id}", response_model=Item)
async def update_item(
    item_id: str,
    item_update: ItemUpdate,
    service: ItemService = Depends(get_item_service),
) -> Item:
    """Update an item."""
    updated_item = await service.update(item_id, item_update)
    if updated_item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found",
        )
    return updated_item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(
    item_id: str,
    service: ItemService = Depends(get_item_service),
) -> None:
    """Delete an item."""
    deleted = await service.delete(item_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found",
        )