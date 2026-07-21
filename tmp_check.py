import asyncio
from src.database.mongodb import Database
from src.models.item import ItemCreate

class FakeCollection:
    def __init__(self):
        self.documents = []

    async def insert_one(self, document):
        self.documents.append({**document, '_id': 'fake-id'})
        return type('InsertResult', (), {'inserted_id': 'fake-id'})()

    async def find_one(self, filter):
        return self.documents[0] if self.documents else None

async def main():
    database = Database()
    database.collection = FakeCollection()
    created_item = await database.create_item(ItemCreate(name='Laptop', description='Portable', price=999.99, quantity=3))
    print(created_item)
    print(created_item.id)
    print(type(created_item.id))

asyncio.run(main())
