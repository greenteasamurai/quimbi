#!/usr/bin/env python3
"""
Update fact_customer_current with archetype IDs from generated JSON file.

The dimension tables already exist - we just need to populate fact_customer_current.
"""

import asyncpg
import asyncio
import json
import logging
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

DATABASE_URL = "postgresql://postgres:XzLuopeMhZwurhlOWaObisBJxiTFViCb@turntable.proxy.rlwy.net:30126/railway"
ARCHETYPE_FILE = "/tmp/archetypes_l1_l2_l3_20260115_131716.json"


async def update_fact_customer_current():
    """Update fact_customer_current with archetype IDs."""

    print("=" * 80)
    print("UPDATE fact_customer_current WITH ARCHETYPE IDs")
    print(f"Timestamp: {datetime.now()}")
    print("=" * 80)
    print()

    # Load JSON file
    logger.info(f"Loading archetypes from {ARCHETYPE_FILE}")
    with open(ARCHETYPE_FILE, 'r') as f:
        archetypes = json.load(f)

    logger.info(f"✅ Loaded {len(archetypes):,} customer archetypes")

    # Extract L1/L2/L3 stats
    l1_ids = set()
    l2_ids = set()
    l3_ids = set()

    for customer_id, data in archetypes.items():
        l1_ids.add(data['archetype_l1_id'])
        l2_ids.add(data['archetype_l2_id'])
        l3_ids.add(data['archetype_l3_id'])

    logger.info(f"Unique archetypes:")
    logger.info(f"  L1: {len(l1_ids):,}")
    logger.info(f"  L2: {len(l2_ids):,}")
    logger.info(f"  L3: {len(l3_ids):,}")

    # Connect to database
    logger.info("\nConnecting to database...")
    conn = await asyncpg.connect(DATABASE_URL)

    try:
        # Check current state
        null_count = await conn.fetchval("""
            SELECT COUNT(*)
            FROM public.fact_customer_current
            WHERE archetype_l2_id IS NULL
        """)

        total_count = await conn.fetchval("""
            SELECT COUNT(*)
            FROM public.fact_customer_current
        """)

        logger.info(f"\nCurrent state:")
        logger.info(f"  Total customers: {total_count:,}")
        logger.info(f"  NULL archetype_l2_id: {null_count:,} ({null_count/total_count*100:.1f}%)")

        # Update fact_customer_current
        logger.info("\nUpdating fact_customer_current...")
        logger.info("This will update customers in batches of 1000...")

        updated_count = 0
        batch_size = 1000
        batch = []

        for customer_id, data in archetypes.items():
            batch.append((
                data['archetype_l1_id'],
                data['archetype_l2_id'],
                data['archetype_l3_id'],
                customer_id
            ))

            if len(batch) >= batch_size:
                # Execute batch update
                await conn.executemany("""
                    UPDATE public.fact_customer_current
                    SET
                        archetype_l1_id = $1,
                        archetype_l2_id = $2,
                        archetype_l3_id = $3
                    WHERE customer_id = $4
                """, batch)

                updated_count += len(batch)
                logger.info(f"  Updated: {updated_count:,}/{len(archetypes):,} ({updated_count/len(archetypes)*100:.1f}%)")
                batch = []

        # Update remaining
        if batch:
            await conn.executemany("""
                UPDATE public.fact_customer_current
                SET
                    archetype_l1_id = $1,
                    archetype_l2_id = $2,
                    archetype_l3_id = $3
                WHERE customer_id = $4
            """, batch)
            updated_count += len(batch)

        logger.info(f"✅ Updated {updated_count:,} customer records")

        # Verify update
        null_count_after = await conn.fetchval("""
            SELECT COUNT(*)
            FROM public.fact_customer_current
            WHERE archetype_l2_id IS NULL
        """)

        populated_count = total_count - null_count_after

        logger.info(f"\nResult:")
        logger.info(f"  NULL archetype_l2_id: {null_count_after:,} ({null_count_after/total_count*100:.1f}%)")
        logger.info(f"  Populated: {populated_count:,} ({populated_count/total_count*100:.1f}%)")

        # Show sample
        sample = await conn.fetch("""
            SELECT
                customer_id,
                archetype_l1_id,
                archetype_l2_id,
                lifetime_value,
                total_orders
            FROM public.fact_customer_current
            WHERE archetype_l2_id IS NOT NULL
            ORDER BY lifetime_value DESC NULLS LAST
            LIMIT 5
        """)

        print(f"\nSample updated records (top 5 by LTV):")
        print(f"{'Customer ID':20} {'L1 Archetype':25} {'L2 Archetype':25} {'LTV':>12} {'Orders':>8}")
        print("-" * 95)

        for row in sample:
            ltv = f"${row['lifetime_value']:,.2f}" if row['lifetime_value'] else "N/A"
            l1 = (row['archetype_l1_id'] or 'NULL')[:24]
            l2 = (row['archetype_l2_id'] or 'NULL')[:24]
            print(f"{str(row['customer_id']):20} {l1:25} {l2:25} {ltv:>12} {row['total_orders']:>8}")

        print()
        print("=" * 80)
        if null_count_after == 0:
            print("✅ SUCCESS: All customers now have archetype IDs!")
        elif populated_count > 0:
            print(f"✅ PARTIAL SUCCESS: {populated_count:,} / {total_count:,} customers have archetype IDs")
            print(f"⚠️  {null_count_after:,} customers still have NULL (not in JSON file)")
        print("=" * 80)

    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(update_fact_customer_current())
