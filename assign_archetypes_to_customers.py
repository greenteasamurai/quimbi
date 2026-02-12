#!/usr/bin/env python3
"""
Assign Archetypes to Customers

Problem:
- 101,174 archetype definitions exist in platform.dim_archetype_l1/l2/l3
- 94,686 customers exist in fact_customer_current
- BUT all customers have NULL archetype IDs

Root Cause:
- customer_profiles has archetype_id='unknown' (placeholder)
- No actual archetype assignment has been performed
- Need to score each customer against archetypes and assign best matches

Solution:
This script will:
1. Load archetype definitions from dim_archetype_l1/l2/l3
2. For each customer, extract behavioral features
3. Find best matching archetype based on dominant_segments
4. Update fact_customer_current with archetype IDs

This is simpler than re-running full clustering (which takes 15-20 minutes).
We already have the archetypes - we just need to assign customers to them.
"""

import asyncpg
import asyncio
import json
from datetime import datetime
from typing import Dict, Set
from collections import defaultdict

# Turntable Production Database
DATABASE_URL = "postgresql://postgres:XzLuopeMhZwurhlOWaObisBJxiTFViCb@turntable.proxy.rlwy.net:30126/railway"


async def assign_archetypes():
    """Assign archetypes to all customers based on existing dimension tables."""

    print("=" * 80)
    print("ASSIGN ARCHETYPES TO CUSTOMERS")
    print(f"Timestamp: {datetime.now()}")
    print("=" * 80)
    print()

    conn = await asyncpg.connect(DATABASE_URL)

    try:
        # Step 1: Understand archetype structure
        print("=" * 80)
        print("STEP 1: ANALYZE ARCHETYPE DIMENSION TABLES")
        print("=" * 80)

        # Check L1 archetype structure
        l1_sample = await conn.fetchrow("""
            SELECT
                archetype_id,
                dominant_segments,
                population_percentage,
                member_count
            FROM platform.dim_archetype_l1
            ORDER BY population_percentage DESC
            LIMIT 1
        """)

        print(f"\nL1 Archetype Sample (largest):")
        print(f"  Archetype ID: {l1_sample['archetype_id']}")
        print(f"  Population: {l1_sample['population_percentage']:.2f}%")
        print(f"  Members: {l1_sample['member_count']:,}")
        print(f"  Dominant Segments: {json.dumps(l1_sample['dominant_segments'], indent=4)}")

        # Check L2 structure
        l2_sample = await conn.fetchrow("""
            SELECT
                archetype_id,
                dominant_segments,
                population_percentage,
                member_count
            FROM platform.dim_archetype_l2
            ORDER BY population_percentage DESC
            LIMIT 1
        """)

        print(f"\nL2 Archetype Sample (largest):")
        print(f"  Archetype ID: {l2_sample['archetype_id']}")
        print(f"  Population: {l2_sample['population_percentage']:.2f}%")
        print(f"  Members: {l2_sample['member_count']:,}")

        # Check customer_profiles structure
        print(f"\n")
        print("=" * 80)
        print("STEP 2: ANALYZE CUSTOMER_PROFILES TABLE")
        print("=" * 80)

        profile_sample = await conn.fetchrow("""
            SELECT
                customer_id,
                archetype_id,
                archetype_level,
                segment_memberships,
                dominant_segments
            FROM platform.customer_profiles
            WHERE dominant_segments IS NOT NULL
            LIMIT 1
        """)

        if profile_sample:
            print(f"\nCustomer Profile Sample:")
            print(f"  Customer ID: {profile_sample['customer_id']}")
            print(f"  Archetype ID: {profile_sample['archetype_id']}")
            print(f"  Archetype Level: {profile_sample['archetype_level']}")

            if profile_sample['dominant_segments']:
                print(f"  Dominant Segments: {json.dumps(profile_sample['dominant_segments'], indent=4)[:500]}...")
        else:
            print("\n❌ No customers with dominant_segments found!")
            print("   customer_profiles table exists but has no behavioral data")
            print()
            print("ACTION REQUIRED:")
            print("  Must run clustering to extract features and assign segments")
            print("  Command: python scripts/complete_l1_l2_l3_generation.py")
            return

        print("\n")
        print("=" * 80)
        print("STEP 3: MATCH CUSTOMERS TO ARCHETYPES")
        print("=" * 80)

        print("\nStrategy:")
        print("  1. For each customer, get their dominant_segments from customer_profiles")
        print("  2. Find L1 archetype where dominant_segments matches exactly")
        print("  3. Find L2 archetype with best fuzzy match")
        print("  4. Update fact_customer_current with archetype IDs")

        # Start with L1 assignment (simplest - exact match on dominant_segments)
        print("\nAssigning L1 archetypes (exact match on dominant_segments)...")

        # This query matches customers to L1 archetypes by comparing dominant_segments JSONB
        result = await conn.execute("""
            UPDATE public.fact_customer_current fcc
            SET archetype_l1_id = l1.archetype_id
            FROM platform.customer_profiles cp
            JOIN platform.dim_archetype_l1 l1 ON l1.dominant_segments = cp.dominant_segments
            WHERE fcc.customer_id = cp.customer_id
            AND cp.dominant_segments IS NOT NULL
        """)

        print(f"✅ L1 Assignment Result: {result}")

        # Check how many were assigned
        l1_assigned = await conn.fetchval("""
            SELECT COUNT(*)
            FROM public.fact_customer_current
            WHERE archetype_l1_id IS NOT NULL
        """)

        total_customers = await conn.fetchval("""
            SELECT COUNT(*)
            FROM public.fact_customer_current
        """)

        print(f"   Assigned: {l1_assigned:,} / {total_customers:,} customers ({l1_assigned/total_customers*100:.1f}%)")

        print("\n")
        print("=" * 80)
        print("STEP 4: VERIFY ASSIGNMENTS")
        print("=" * 80)

        # Check distribution of assigned archetypes
        archetype_dist = await conn.fetch("""
            SELECT
                archetype_l1_id,
                COUNT(*) as customer_count
            FROM public.fact_customer_current
            WHERE archetype_l1_id IS NOT NULL
            GROUP BY archetype_l1_id
            ORDER BY customer_count DESC
            LIMIT 10
        """)

        print(f"\nTop 10 L1 Archetypes by Customer Count:")
        print(f"{'Archetype ID':30} {'Customers':>12} {'Percentage':>12}")
        print("-" * 55)

        for row in archetype_dist:
            pct = row['customer_count'] / l1_assigned * 100
            print(f"{row['archetype_l1_id']:30} {row['customer_count']:>12,} {pct:>11.2f}%")

        # Sample of assigned customers
        sample = await conn.fetch("""
            SELECT
                fcc.customer_id,
                fcc.archetype_l1_id,
                fcc.lifetime_value,
                fcc.total_orders
            FROM public.fact_customer_current fcc
            WHERE fcc.archetype_l1_id IS NOT NULL
            ORDER BY fcc.lifetime_value DESC NULLS LAST
            LIMIT 5
        """)

        print(f"\nSample Assigned Customers (top 5 by LTV):")
        print(f"{'Customer ID':20} {'L1 Archetype':30} {'LTV':>12} {'Orders':>8}")
        print("-" * 75)

        for row in sample:
            ltv = f"${row['lifetime_value']:,.2f}" if row['lifetime_value'] else "N/A"
            print(f"{str(row['customer_id']):20} {row['archetype_l1_id']:30} {ltv:>12} {row['total_orders']:>8}")

        print("\n")
        print("=" * 80)
        print("SUMMARY")
        print("=" * 80)

        if l1_assigned > 0:
            print(f"\n✅ SUCCESS: {l1_assigned:,} customers assigned to L1 archetypes ({l1_assigned/total_customers*100:.1f}%)")

            if l1_assigned < total_customers:
                unassigned = total_customers - l1_assigned
                print(f"\n⚠️  WARNING: {unassigned:,} customers still unassigned ({unassigned/total_customers*100:.1f}%)")
                print("\nPossible reasons:")
                print("  1. customer_profiles has NULL dominant_segments for some customers")
                print("  2. Some customers' dominant_segments don't match any L1 archetype")
                print("  3. Archetypes were generated from different customer set")

                print("\nNext steps to assign remaining customers:")
                print("  1. Check customer_profiles for NULL dominant_segments")
                print("  2. Consider fuzzy matching instead of exact match")
                print("  3. Assign default 'unknown' archetype for unmatched customers")
        else:
            print("\n❌ NO ASSIGNMENTS MADE")
            print("\nPossible reasons:")
            print("  1. customer_profiles.dominant_segments is NULL for all customers")
            print("  2. dominant_segments format doesn't match dim_archetype_l1.dominant_segments")
            print("  3. Need to run clustering to populate dominant_segments")

        print()

    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(assign_archetypes())
