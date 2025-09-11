import asyncio
from sqlalchemy import text
from app.db.session import AsyncSessionLocal

async def test_db_connection():
    """Test database connection and basic query"""
    try:
        async with AsyncSessionLocal() as session:
            # Test basic connection
            result = await session.execute(text("SELECT 1"))
            print(f"✅ Database connection successful: {result.fetchone()}")
            
            # Test tables exist
            result = await session.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))
            tables = result.fetchall()
            print(f"✅ Tables found: {[table[0] for table in tables]}")
            
            # Test users table structure
            result = await session.execute(text("PRAGMA table_info(users)"))
            columns = result.fetchall()
            print(f"✅ Users table columns: {[col[1] for col in columns]}")
            
    except Exception as e:
        print(f"❌ Database test failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_db_connection())
