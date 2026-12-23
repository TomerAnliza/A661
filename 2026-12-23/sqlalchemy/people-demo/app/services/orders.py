# app/services/orders.py
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.models import Order, Person
from app.repositories.orders import OrdersRepository
from app.repositories.people import PeopleRepository


# session_local is SessionLocal from app/db/session.py:
# an async_sessionmaker that creates a new AsyncSession on every call.
class OrdersService:
    def __init__(self, session_local: async_sessionmaker[AsyncSession]) -> None:
        self.session_local = session_local

    async def place_order(self, email: str, product: str) -> Order:
        async with self.session_local.begin() as session:
            person = await PeopleRepository(session).get_by_email(email)
            return await OrdersRepository(session).add(person, product)

    async def list_people_with_orders(self) -> list[Person]:
        async with self.session_local() as session:
            return await PeopleRepository(session).list_with_orders()
