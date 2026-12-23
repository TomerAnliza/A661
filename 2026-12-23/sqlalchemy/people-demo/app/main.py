# app/main.py
import asyncio

from app.db.session import SessionLocal, engine, reset_database
from app.services.orders import OrdersService
from app.services.people import PeopleService


async def main() -> None:
    try:
        await reset_database()

        people = PeopleService(SessionLocal)
        orders = OrdersService(SessionLocal)

        if await people.find("noa@example.com") is None:
            await people.register("נועה", "noa@example.com")
            await orders.place_order("noa@example.com", "קוטג' 5%")
            await orders.place_order("noa@example.com", "חלב 3%")

        for person in await orders.list_people_with_orders():
            print(person.name, [order.product for order in person.orders])
    finally:
        # cleanup for the entire project
        await engine.dispose()


def run() -> None:
    asyncio.run(main())


if __name__ == "__main__":
    run()
