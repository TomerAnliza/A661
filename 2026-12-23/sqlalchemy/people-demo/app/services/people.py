# app/services/people.py
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.models.person import Person
from app.repositories.people import PeopleRepository


# session_local is SessionLocal from app/db/session.py:
# an async_sessionmaker that creates a new AsyncSession on every call.
class PeopleService:
    def __init__(self, session_local: async_sessionmaker[AsyncSession]) -> None:
        self.session_local = session_local

    async def register(self, name: str, email: str) -> Person:
        # the service owns the transaction, not the repo: begin() commits at the end of the block.
        # one action today, but more repo calls can join the same transaction later.
        async with self.session_local.begin() as session:
            return await PeopleRepository(session).add(name, email)

    async def find(self, email: str) -> Person | None:
        async with self.session_local() as session:
            return await PeopleRepository(session).find_by_email(email)

    async def rename(self, email: str, new_name: str) -> Person:
        async with self.session_local.begin() as session:
            person = await PeopleRepository(session).get_for_update(email)
            person.name = new_name
            return person

    async def list_all(self) -> list[Person]:
        async with self.session_local() as session:
            return await PeopleRepository(session).list_all()
