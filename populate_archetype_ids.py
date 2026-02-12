#!/usr/bin/env python3
"""
Populate Archetype IDs in fact_customer_current

Problem: All 94,686 customers have NULL archetype IDs despite:
- 101,174 archetype definitions in platform.dim_archetype_l1/l2/l3
- 94,686 customer profiles in platform.customer_profiles

Solution: Copy archetype IDs from customer_profiles to fact_customer_current

This is a simple UPDATE query to link the existing data.
"""

import asyncpg
import asyncio
from datetime import datetime

# Turntable Production Database
DATABASE_URL = "postgresql://postgres:XzLuopeMhZwurhlOWaObisBJxiTFViCb@turntable.proxy.rlwy.net:30126/railway"


async def populate_archetype_ids():
    """Populate archetype IDs from customer_profiles to fact_customer_current."""

    print("=" * 80)
    print("POPULATE ARCHETYPE IDs IN fact_customer_current")
    print(f"Timestamp: {datetime.now()}")
    print("=" * 80)
    print()

    conn = await asyncpg.connect(DATABASE_URL)

    try:
        # Step 1: Check current state
        print("=" * 80)
        print("STEP 1: CHECK CURRENT STATE")
        print("=" * 80)

        null_count = await conn.fetchval("""
            SELECT COUNT(*)
            FROM public.fact_customer_current
            WHERE archetype_l2_id IS NULL
        """)

        total_count = await conn.fetchval("""
            SELECT COUNT(*)
            FROM public.fact_customer_current
        """)

        print(f"\nfact_customer_current:")
        print(f"  Total customers: {total_count:,}")
        print(f"  NULL archetype_l2_id: {null_count:,} ({null_count/total_count*100:.1f}%)")

        # Check if customer_profiles has archetype_id
        profile_columns = await conn.fetch("""
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = 'platform'
            AND table_name = 'customer_profiles'
            ORDER BY ordinal_position
        """)

        print(f"\nplatform.customer_profiles columns:")
        has_archetype_id = False
        for col in profile_columns:
            if 'archetype' in col['column_name'].lower():
                print(f"  ✓ {col['column_name']:40} {col['data_type']}")
                has_archetype_id = True

        if not has_archetype_id:
            print("\n❌ ERROR: platform.customer_profiles doesn't have archetype_id columns!")
            print("   This table has JSONB columns (segment_memberships, dominant_segments)")
            print("   but no direct archetype_id references.")
            print()
            print("ALTERNATIVE APPROACH NEEDED:")
            print("  1. Re-run clustering to assign archetypes, OR")
            print("  2. Extract archetype IDs from JSONB columns if they exist")
            return

        print("\n")

        # Step 2: Check customer_profiles for archetype data
        print("=" * 80)
        print("STEP 2: CHECK CUSTOMER_PROFILES ARCHETYPE DATA")
        print("=" * 80)

        profile_sample = await conn.fetch("""
            SELECT
                customer_id,
                archetype_id,
                archetype_level
            FROM platform.customer_profiles
            LIMIT 5
        """)

        print(f"\nSample customer_profiles data:")
        print(f"{'Customer ID':20} {'Archetype ID':40} {'Level':10}")
        print("-" * 70)

        has_archetype_data = False
        for row in profile_sample:
            archetype_id = row['archetype_id'] or 'NULL'
            level = row['archetype_level'] or 'NULL'
            print(f"{str(row['customer_id']):20} {archetype_id:40} {level:10}")
            if row['archetype_id']:
                has_archetype_data = True

        if not has_archetype_data:
            print("\n❌ WARNING: customer_profiles also has NULL archetype_id!")
            print("   Both tables are missing archetype assignments.")
            print()
            print("ACTION REQUIRED:")
            print("  Run clustering to generate and assign archetypes:")
            print("  python scripts/complete_l1_l2_l3_generation.py")
            return

        print("\n")

        # Step 3: Populate archetype IDs
        print("=" * 80)
        print("STEP 3: POPULATE ARCHETYPE IDs")
        print("=" * 80)

        print("\nExecuting UPDATE query...")
        print("Query: UPDATE fact_customer_current SET archetype_l*_id FROM customer_profiles")

        # Check if the archetype_id format matches (L1/L2/L3)
        # customer_profiles might have a single archetype_id or separate columns

        # Try to match by customer_id
        result = await conn.execute("""
            UPDATE public.fact_customer_current fcc
            SET
                archetype_l1_id = cp.archetype_l1_id,
                archetype_l2_id = cp.archetype_l2_id,
                archetype_l3_id = cp.archetype_l3_id
            FROM platform.customer_profiles cp
            WHERE fcc.customer_id = cp.customer_id
            AND cp.archetype_l2_id IS NOT NULL
        """)

        print(f"\n✅ UPDATE completed: {result}")

        # Step 4: Verify population
        print("\n")
        print("=" * 80)
        print("STEP 4: VERIFY POPULATION")
        print("=" * 80)

        null_count_after = await conn.fetchval("""
            SELECT COUNT(*)
            FROM public.fact_customer_current
            WHERE archetype_l2_id IS NULL
        """)

        populated_count = total_count - null_count_after

        print(f"\nfact_customer_current after UPDATE:")
        print(f"  Total customers: {total_count:,}")
        print(f"  NULL archetype_l2_id: {null_count_after:,} ({null_count_after/total_count*100:.1f}%)")
        print(f"  Populated archetype_l2_id: {populated_count:,} ({populated_count/total_count*100:.1f}%)")

        if populated_count > 0:
            # Show sample of populated data
            sample = await conn.fetch("""
                SELECT
                    customer_id,
                    archetype_l1_id,
                    archetype_l2_id,
                    archetype_l3_id,
                    lifetime_value
                FROM public.fact_customer_current
                WHERE archetype_l2_id IS NOT NULL
                ORDER BY lifetime_value DESC NULLS LAST
                LIMIT 5
            """)

            print(f"\nSample populated records (top 5 by LTV):")
            print(f"{'Customer ID':20} {'L1 Archetype':25} {'L2 Archetype':25} {'LTV':>12}")
            print("-" * 85)

            for row in sample:
                ltv = f"${row['lifetime_value']:,.2f}" if row['lifetime_value'] else "N/A"
                l1 = (row['archetype_l1_id'] or 'NULL')[:24]
                l2 = (row['archetype_l2_id'] or 'NULL')[:24]
                print(f"{str(row['customer_id']):20} {l1:25} {l2:25} {ltv:>12}")

        print("\n")
        print("=" * 80)
        print("SUMMARY")
        print("=" * 80)

        if null_count_after == 0:
            print("\n✅ SUCCESS: All customers now have archetype IDs!")
        elif populated_count > 0:
            print(f"\n✅ PARTIAL SUCCESS: {populated_count:,} customers populated")
            print(f"⚠️  {null_count_after:,} customers still have NULL archetype IDs")
            print("\nPossible reasons for NULL:")
            print("  - Customers not in customer_profiles table")
            print("  - Customer_profiles has NULL archetype_id for some customers")
        else:
            print("\n❌ NO POPULATION OCCURRED")
            print("   Check that customer_profiles has archetype_id columns populated")

    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(populate_archetype_ids())
