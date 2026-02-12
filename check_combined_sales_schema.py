#!/usr/bin/env python3
"""Quick check of combined_sales table schema"""
import asyncpg
import asyncio

DATABASE_URL = "postgresql://postgres:XzLuopeMhZwurhlOWaObisBJxiTFViCb@turntable.proxy.rlwy.net:30126/railway"

async def main():
    conn = await asyncpg.connect(DATABASE_URL)

    # Get columns
    columns = await conn.fetch("""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'public'
        AND table_name = 'combined_sales'
        ORDER BY ordinal_position
    """)

    print("combined_sales columns:")
    for col in columns:
        print(f"  {col['column_name']:40} {col['data_type']}")

    await conn.close()

asyncio.run(main())
