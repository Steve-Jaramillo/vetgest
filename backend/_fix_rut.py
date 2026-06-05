import asyncio
import sys
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

sys.path.insert(0, '.')
from app.database import engine
from sqlalchemy import text

async def fix():
    async with engine.begin() as conn:
        await conn.execute(text("DELETE FROM mascotas WHERE owner_id IN (SELECT id FROM propietarios WHERE full_name LIKE 'Test%')"))
        r = await conn.execute(text("DELETE FROM propietarios WHERE full_name LIKE 'Test%'"))
        print(f"Deleted {r.rowcount} test owners")
        r2 = await conn.execute(text("SELECT full_name, rut FROM propietarios"))
        for row in r2:
            print(f"  {row[0]}: {row[1]}")
    await engine.dispose()

asyncio.run(fix())
print("Done")
