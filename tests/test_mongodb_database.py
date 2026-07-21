import unittest
from unittest.mock import patch

from src.database.mongodb import Database
from src.main import create_app
from src.models.item import ItemCreate


class FakeCollection:
    def __init__(self):
        self.documents = []

    async def insert_one(self, document):
        self.documents.append({**document, "_id": "fake-id"})
        return type("InsertResult", (), {"inserted_id": "fake-id"})()

    async def find_one(self, filter):
        return self.documents[0] if self.documents else None


class MongoDBDatabaseTests(unittest.IsolatedAsyncioTestCase):
    async def test_create_and_get_item_round_trip(self):
        database = Database()
        database.collection = FakeCollection()

        created_item = await database.create_item(
            ItemCreate(name="Laptop", description="Portable", price=999.99, quantity=3)
        )

        self.assertEqual(created_item.name, "Laptop")
        self.assertIsNotNone(created_item.id)

        fetched_item = await database.get_item(created_item.id)
        self.assertEqual(fetched_item.name, "Laptop")

    async def test_startup_continues_when_database_connect_fails(self):
        app = create_app()

        async def raising_connect():
            raise RuntimeError("database unavailable")

        with patch("src.main.db.connect", side_effect=raising_connect):
            await app.router.startup()
            await app.router.shutdown()


if __name__ == "__main__":
    unittest.main()
