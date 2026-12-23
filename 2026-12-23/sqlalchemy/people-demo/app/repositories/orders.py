# app/repositories/orders.py
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Order, Person


class OrdersRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, person: Person, product: str) -> Order:
        order = Order(product=product, person=person)
        self._session.add(order)
        await self._session.flush()
        return order
