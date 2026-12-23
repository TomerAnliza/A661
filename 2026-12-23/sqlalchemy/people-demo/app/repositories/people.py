# app/repositories/people.py
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.person import Person


class PeopleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, name: str, email: str) -> Person:
        person = Person(name=name, email=email)
        self._session.add(person)
        await self._session.flush()
        return person

    async def get_by_email(self, email: str) -> Person:
        stmt = select(Person).where(Person.email == email)
        return (await self._session.scalars(stmt)).one()

    async def find_by_email(self, email: str) -> Person | None:
        stmt = select(Person).where(Person.email == email)
        return (await self._session.scalars(stmt)).one_or_none()

    async def get_for_update(self, email: str) -> Person:
        # with_for_update locks the row until the end of the transaction (SELECT ... FOR UPDATE)
        stmt = select(Person).where(Person.email == email).with_for_update()
        return (await self._session.scalars(stmt)).one()

    async def list_all(self) -> list[Person]:
        return list(await self._session.scalars(select(Person)))

    async def list_with_orders(self) -> list[Person]:
        stmt = select(Person).options(selectinload(Person.orders))
        return list(await self._session.scalars(stmt))
