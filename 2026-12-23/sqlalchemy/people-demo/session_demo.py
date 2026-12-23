# session_demo.py
import asyncio

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.db.session import SessionLocal, engine, reset_database
from app.models.person import Person


async def main() -> None:
    try:
        await reset_database()

        async with SessionLocal() as session:
            # scalar returns a single value: the first column of the first row
            now = await session.scalar(select(func.now()))
            print("now:", now)

            # Create: add registers new objects, commit sends the INSERT
            session.add(Person(name="נועה", email="noa@example.com"))
            session.add_all([
                Person(name="דנה", email="dana@example.com"),
                Person(name="יוסי", email="yossi@example.com"),
            ])
            await session.commit()

            # Read by primary key
            noa = await session.get(Person, 1)
            print("get:", noa.name)

            # Read one object by a condition
            dana = await session.scalar(select(Person).where(Person.email == "dana@example.com"))
            print("where:", dana.name)

            # Read many objects: scalars returns the objects of every row
            people = await session.scalars(select(Person).order_by(Person.name))
            print("all:", [person.name for person in people])

            # Update: change the attribute, commit sends the UPDATE
            dana.name = "דנה כהן"
            await session.commit()

            # Delete: delete marks the object, commit sends the DELETE
            yossi = await session.scalar(select(Person).where(Person.email == "yossi@example.com"))
            await session.delete(yossi)
            await session.commit()

            people = await session.scalars(select(Person))
            print("after:", [(person.id, person.name) for person in people])

        # Transaction: begin() commits at the end of the block, or rolls back on error
        async with SessionLocal.begin() as session:
            session.add(Person(name="אבי", email="avi@example.com"))
            session.add(Person(name="רונית", email="ronit@example.com"))

        try:
            async with SessionLocal.begin() as session:
                session.add(Person(name="מיכל", email="michal@example.com"))
                session.add(Person(name="נועה", email="noa@example.com"))  # duplicate email
        except IntegrityError:
            print("rollback: michal was not saved either")

        async with SessionLocal() as session:
            people = await session.scalars(select(Person))
            print("final:", [person.name for person in people])
    finally:
        # cleanup for the entire project
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
