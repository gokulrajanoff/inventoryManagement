from typing import List, Optional

from bson import ObjectId
from bson.errors import InvalidId
from motor.motor_asyncio import AsyncIOMotorClient

from src.config.settings import settings
from src.models.item import Item, ItemCreate, ItemUpdate
from src.models.user import User, UserCreate, UserLogin


class Database:
    def __init__(self) -> None:
        self.client: AsyncIOMotorClient | None = None
        self.db = None
        self.collection = None
        self._uri = settings.MONGODB_URI
        self._database_name = settings.MONGODB_DB
        self._collection_name = settings.MONGODB_COLLECTION
        self._users_collection_name = "users"

    @property
    def users_collection(self):
        if self.db is None:
            return None
        return self.db[self._users_collection_name]

    async def connect(self) -> None:
        if self.client is not None:
            return

        self.client = AsyncIOMotorClient(self._uri)
        self.db = self.client[self._database_name]
        self.collection = self.db[self._collection_name]
        await self._seed_sample_data()

    async def close(self) -> None:
        if self.client is not None:
            self.client.close()
            self.client = None
            self.db = None
            self.collection = None

    async def _seed_sample_data(self) -> None:
        if self.collection is None:
            return

        count = await self.collection.count_documents({})
        if count > 0:
            return

        sample_items = [
            {"name": "Laptop", "description": "High-performance laptop", "price": 999.99, "quantity": 10},
            {"name": "Mouse", "description": "Wireless mouse", "price": 29.99, "quantity": 50},
            {"name": "Keyboard", "description": "Mechanical keyboard", "price": 79.99, "quantity": 30},
        ]
        await self.collection.insert_many(sample_items)

    @staticmethod
    def _normalize_id(item_id: str | ObjectId) -> ObjectId | str:
        if isinstance(item_id, ObjectId):
            return item_id
        if isinstance(item_id, str):
            try:
                return ObjectId(item_id)
            except InvalidId:
                return item_id
        return item_id

    @staticmethod
    def _serialize_document(document: dict) -> dict:
        normalized_document = dict(document)
        if "_id" in normalized_document:
            _id = normalized_document.pop("_id")
            normalized_document["id"] = str(_id)
        elif "id" in normalized_document and normalized_document["id"] is None:
            normalized_document.pop("id")
        return normalized_document

    async def create_item(self, item: ItemCreate) -> Item:
        if self.collection is None:
            await self.connect()

        document = item.model_dump()
        result = await self.collection.insert_one(document)
        created_document = await self.collection.find_one({"_id": result.inserted_id})
        if created_document is None or "_id" not in created_document:
            created_document = {**document, "_id": result.inserted_id}
        return Item.model_validate(self._serialize_document(created_document))

    async def get_item(self, item_id: str | ObjectId) -> Optional[Item]:
        if self.collection is None:
            await self.connect()

        document = await self.collection.find_one({"_id": self._normalize_id(item_id)})
        if document is None:
            return None
        return Item.model_validate(self._serialize_document(document))

    async def get_items(self, skip: int = 0, limit: int = 100) -> List[Item]:
        if self.collection is None:
            await self.connect()

        cursor = self.collection.find({}).skip(skip).limit(limit)
        documents = await cursor.to_list(length=limit)
        return [Item.model_validate(self._serialize_document(document)) for document in documents]

    async def update_item(self, item_id: str | ObjectId, item_update: ItemUpdate) -> Optional[Item]:
        if self.collection is None:
            await self.connect()

        update_data = item_update.model_dump(exclude_unset=True)
        if not update_data:
            return await self.get_item(item_id)

        await self.collection.update_one({"_id": self._normalize_id(item_id)}, {"$set": update_data})
        return await self.get_item(item_id)

    async def delete_item(self, item_id: str | ObjectId) -> bool:
        if self.collection is None:
            await self.connect()

        result = await self.collection.delete_one({"_id": self._normalize_id(item_id)})
        return result.deleted_count > 0

    async def get_user_by_username(self, username: str) -> Optional[User]:
        if self.users_collection is None:
            await self.connect()

        document = await self.users_collection.find_one({"username": username})
        if document is None:
            return None
        return User.model_validate(self._serialize_document(document))

    async def get_user_by_email(self, email: str) -> Optional[User]:
        if self.users_collection is None:
            await self.connect()

        document = await self.users_collection.find_one({"email": email})
        if document is None:
            return None
        return User.model_validate(self._serialize_document(document))

    async def get_user_by_id(self, user_id: str | ObjectId) -> Optional[User]:
        if self.users_collection is None:
            await self.connect()

        document = await self.users_collection.find_one({"_id": self._normalize_id(user_id)})
        if document is None:
            return None
        return User.model_validate(self._serialize_document(document))

    async def create_user(self, user: UserCreate, hashed_password: str) -> User:
        if self.users_collection is None:
            await self.connect()

        document = user.model_dump()
        document["hashed_password"] = hashed_password
        result = await self.users_collection.insert_one(document)
        created_document = await self.users_collection.find_one({"_id": result.inserted_id})
        if created_document is None or "_id" not in created_document:
            created_document = {**document, "_id": result.inserted_id}
        return User.model_validate(self._serialize_document(created_document))


db = Database()
