"""Item model schema."""
from pydantic import BaseModel, Field, ConfigDict, model_validator
from typing import Optional

class ItemBase(BaseModel):
    """Base item schema."""
    name: str = Field(..., min_length=1, max_length=100, description="Name of the item")
    description: Optional[str] = Field(None, max_length=500, description="Description of the item")
    price: float = Field(..., gt=0, description="Price of the item")
    quantity: int = Field(default=1, ge=0, description="Quantity in stock")


class ItemCreate(ItemBase):
    """Schema for creating an item."""
    pass


class ItemUpdate(BaseModel):
    """Schema for updating an item."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    price: Optional[float] = Field(None, gt=0)
    quantity: Optional[int] = Field(None, ge=0)


class Item(ItemBase):
    """Item schema with ID."""
    id: Optional[str] = Field(default=None)

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )

    @model_validator(mode="before")
    @classmethod
    def normalize_id(cls, data):
        if isinstance(data, dict):
            normalized = dict(data)
            if "_id" in normalized and "id" not in normalized:
                normalized["id"] = str(normalized.pop("_id"))
            elif "id" in normalized and normalized["id"] is None and "_id" in normalized:
                normalized["id"] = str(normalized["_id"])
            return normalized
        return data
