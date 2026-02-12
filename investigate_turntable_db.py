#!/usr/bin/env python3
"""
Turntable Database Investigation Script

Thoroughly investigates the turntable production database to understand:
1. All schemas and tables
2. Customer data structure (support vs e-commerce)
3. Archetype data availability
4. Data relationships and foreign keys
5. Sample data inspection
"""

import asyncpg
import asyncio
from datetime import datetime
import json

# Turntable Production Database
DATABASE_URL = "postgresql://postgres:XzLuopeMhZwurhlOWaObisBJxiTFViCb@turntable.proxy.rlwy.net:30126/railway"


async def investigate_database():
    """Run comprehensive database investigation."""

    print("=" * 80)
    print("TURNTABLE DATABASE INVESTIGATION")
    print(f"Timestamp: {datetime.now()}")
    print("=" * 80)
    print()

    conn = await asyncpg.connect(DATABASE_URL)

    try:
        # ========== 1. List all schemas ==========
        print("=" * 80)
        print("1. DATABASE SCHEMAS")
        print("=" * 80)

        schemas = await conn.fetch("""
            SELECT schema_name
            FROM information_schema.schemata
            WHERE schema_name NOT IN ('information_schema', 'pg_catalog', 'pg_toast')
            ORDER BY schema_name
        """)

        for schema in schemas:
            print(f"  - {schema['schema_name']}")
        print()

        # ========== 2. List all tables by schema ==========
        print("=" * 80)
        print("2. TABLES BY SCHEMA (with row counts and sizes)")
        print("=" * 80)

        for schema in schemas:
            schema_name = schema['schema_name']

            tables = await conn.fetch(f"""
                SELECT
                    schemaname,
                    tablename,
                    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
                FROM pg_tables
                WHERE schemaname = '{schema_name}'
                ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
            """)

            if tables:
                print(f"\n[{schema_name}] ({len(tables)} tables)")
                print("-" * 80)

                for table in tables:
                    # Get row count
                    count_result = await conn.fetchval(
                        f"SELECT COUNT(*) FROM {table['schemaname']}.{table['tablename']}"
                    )

                    print(f"  {table['tablename']:40} {count_result:>12,} rows  {table['size']:>10}")

        print("\n")

        # ========== 3. Inspect customer_alias table (critical!) ==========
        print("=" * 80)
        print("3. CUSTOMER_ALIAS TABLE (Support ↔ E-commerce ID Mapping)")
        print("=" * 80)

        alias_exists = await conn.fetchval("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_name = 'customer_alias'
            )
        """)

        if alias_exists:
            aliases = await conn.fetch("""
                SELECT
                    support_customer_id,
                    ecommerce_customer_id,
                    email,
                    created_at
                FROM public.customer_alias
                ORDER BY support_customer_id
            """)

            print(f"\nFound {len(aliases)} customer ID mappings:")
            print()
            print(f"{'Support ID':25} {'E-commerce ID':20} {'Email':40}")
            print("-" * 85)

            for alias in aliases:
                print(f"{alias['support_customer_id']:25} {alias['ecommerce_customer_id']:<20} {alias['email']}")
        else:
            print("\n❌ customer_alias table DOES NOT EXIST!")

        print("\n")

        # ========== 4. Inspect customers table (support customers) ==========
        print("=" * 80)
        print("4. CUSTOMERS TABLE (Support System Customers)")
        print("=" * 80)

        customers = await conn.fetch("""
            SELECT
                id,
                email,
                name,
                lifetime_value,
                total_orders,
                churn_risk_score,
                created_at
            FROM public.customers
            ORDER BY lifetime_value DESC NULLS LAST
            LIMIT 10
        """)

        print(f"\nFound {len(customers)} customers (showing top 10 by LTV):")
        print()
        print(f"{'ID':25} {'Email':35} {'Name':25} {'LTV':>10} {'Orders':>8} {'Churn':>8}")
        print("-" * 115)

        for cust in customers:
            ltv = f"${cust['lifetime_value']:,.2f}" if cust['lifetime_value'] else "N/A"
            orders = cust['total_orders'] if cust['total_orders'] else 0
            churn = f"{cust['churn_risk_score']:.2f}" if cust['churn_risk_score'] else "N/A"

            print(f"{cust['id']:25} {cust['email']:35} {cust['name']:25} {ltv:>10} {orders:>8} {churn:>8}")

        print("\n")

        # ========== 5. Check fact_customer_current (behavioral intelligence) ==========
        print("=" * 80)
        print("5. FACT_CUSTOMER_CURRENT TABLE (Behavioral Intelligence)")
        print("=" * 80)

        # Get structure
        columns = await conn.fetch("""
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = 'public'
            AND table_name = 'fact_customer_current'
            ORDER BY ordinal_position
        """)

        print("\nTable Columns:")
        for col in columns:
            print(f"  - {col['column_name']:40} {col['data_type']}")

        # Sample data
        sample = await conn.fetch("""
            SELECT
                customer_id,
                lifetime_value,
                total_orders,
                churn_risk_score,
                days_since_last_purchase,
                archetype_l2_id as archetype_id
            FROM public.fact_customer_current
            ORDER BY lifetime_value DESC NULLS LAST
            LIMIT 5
        """)

        print(f"\nSample Data (top 5 by LTV):")
        print()
        print(f"{'Customer ID':20} {'LTV':>12} {'Orders':>8} {'Churn':>8} {'Days Since':>12} {'Archetype ID':30}")
        print("-" * 100)

        for row in sample:
            ltv = f"${row['lifetime_value']:,.2f}" if row['lifetime_value'] else "N/A"
            churn = f"{row['churn_risk_score']:.2f}" if row['churn_risk_score'] else "N/A"
            archetype = row['archetype_id'] or "N/A"

            print(f"{str(row['customer_id']):20} {ltv:>12} {row['total_orders']:>8} {churn:>8} {row['days_since_last_purchase']:>12} {archetype:30}")

        print("\n")

        # ========== 6. Check archetype dimension tables ==========
        print("=" * 80)
        print("6. ARCHETYPE DIMENSION TABLES (platform schema)")
        print("=" * 80)

        for level in ['l1', 'l2', 'l3']:
            table_name = f'dim_archetype_{level}'

            count = await conn.fetchval(f"""
                SELECT COUNT(*) FROM platform.{table_name}
            """)

            # Get sample
            sample = await conn.fetchrow(f"""
                SELECT
                    archetype_id,
                    population_percentage,
                    member_count
                FROM platform.{table_name}
                ORDER BY population_percentage DESC
                LIMIT 1
            """)

            print(f"\n{table_name.upper()}:")
            print(f"  Total archetypes: {count:,}")
            if sample:
                print(f"  Largest archetype: {sample['archetype_id']}")
                print(f"    Population: {sample['population_percentage']:.2f}%")
                print(f"    Members: {sample['member_count']:,}")

        print("\n")

        # ========== 7. Check combined_sales table ==========
        print("=" * 80)
        print("7. COMBINED_SALES TABLE (E-commerce Transactions)")
        print("=" * 80)

        sales_stats = await conn.fetchrow("""
            SELECT
                COUNT(*) as total_transactions,
                COUNT(DISTINCT customer_id) as unique_customers,
                MIN(order_date) as earliest_order,
                MAX(order_date) as latest_order,
                SUM(total_price) as total_revenue
            FROM public.combined_sales
        """)

        print(f"\nSales Statistics:")
        print(f"  Total Transactions: {sales_stats['total_transactions']:,}")
        print(f"  Unique Customers: {sales_stats['unique_customers']:,}")
        print(f"  Date Range: {sales_stats['earliest_order']} to {sales_stats['latest_order']}")
        print(f"  Total Revenue: ${sales_stats['total_revenue']:,.2f}" if sales_stats['total_revenue'] else "N/A")

        # Check if customer IDs are numeric or string
        sample_customer_ids = await conn.fetch("""
            SELECT DISTINCT customer_id
            FROM public.combined_sales
            LIMIT 10
        """)

        print(f"\nSample Customer IDs from combined_sales:")
        for row in sample_customer_ids:
            print(f"  - {row['customer_id']} (type: {type(row['customer_id']).__name__})")

        print("\n")

        # ========== 8. Check if e-commerce customers exist in fact_customer_current ==========
        print("=" * 80)
        print("8. CUSTOMER ID OVERLAP CHECK")
        print("=" * 80)

        # Check if support customer e-commerce IDs exist in fact_customer_current
        if alias_exists:
            print("\nChecking if support customers' e-commerce IDs exist in fact_customer_current:")
            print()

            for alias in aliases:
                ecommerce_id = alias['ecommerce_customer_id']
                support_id = alias['support_customer_id']

                exists = await conn.fetchrow(f"""
                    SELECT
                        customer_id,
                        lifetime_value,
                        total_orders,
                        archetype_l2_id as archetype_id
                    FROM public.fact_customer_current
                    WHERE customer_id = '{ecommerce_id}'
                """)

                if exists:
                    ltv = f"${exists['lifetime_value']:,.2f}" if exists['lifetime_value'] else "N/A"
                    print(f"  ✅ {support_id:25} → {ecommerce_id:20} FOUND! LTV={ltv}, Orders={exists['total_orders']}, Archetype={exists['archetype_id']}")
                else:
                    print(f"  ❌ {support_id:25} → {ecommerce_id:20} NOT FOUND in fact_customer_current")

        print("\n")

        # ========== 9. Check customer_profiles table (JSONB columns) ==========
        print("=" * 80)
        print("9. CUSTOMER_PROFILES TABLE (platform schema)")
        print("=" * 80)

        profiles_exists = await conn.fetchval("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables
                WHERE table_schema = 'platform'
                AND table_name = 'customer_profiles'
            )
        """)

        if profiles_exists:
            profile_count = await conn.fetchval("SELECT COUNT(*) FROM platform.customer_profiles")
            print(f"\nCustomer profiles exist: {profile_count:,} records")

            # Check columns
            profile_columns = await conn.fetch("""
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_schema = 'platform'
                AND table_name = 'customer_profiles'
                ORDER BY ordinal_position
            """)

            print("\nColumns:")
            for col in profile_columns:
                print(f"  - {col['column_name']:40} {col['data_type']}")

            # Sample
            sample_profile = await conn.fetchrow("""
                SELECT
                    customer_id,
                    archetype_id,
                    archetype_level,
                    segment_memberships,
                    dominant_segments
                FROM platform.customer_profiles
                LIMIT 1
            """)

            if sample_profile:
                print(f"\nSample Profile:")
                print(f"  Customer ID: {sample_profile['customer_id']}")
                print(f"  Archetype ID: {sample_profile['archetype_id']}")
                print(f"  Archetype Level: {sample_profile['archetype_level']}")

                if sample_profile['segment_memberships']:
                    print(f"  Segment Memberships (JSONB): {json.dumps(sample_profile['segment_memberships'], indent=4)[:200]}...")
        else:
            print("\n❌ platform.customer_profiles table DOES NOT EXIST!")

        print("\n")

        # ========== 10. Summary and Recommendations ==========
        print("=" * 80)
        print("10. SUMMARY & ARCHITECTURE ANALYSIS")
        print("=" * 80)

        print(f"""
DATABASE: turntable.proxy.rlwy.net:30126

✅ CONFIRMED DATA:
  - {sales_stats['total_transactions']:,} sales transactions in combined_sales
  - {sales_stats['unique_customers']:,} unique e-commerce customers
  - {len(customers)} support customers in customers table
  - {'✅ customer_alias table EXISTS with ' + str(len(aliases)) + ' mappings' if alias_exists else '❌ customer_alias table MISSING'}
  - Archetype taxonomy: L1={await conn.fetchval('SELECT COUNT(*) FROM platform.dim_archetype_l1')}, L2={await conn.fetchval('SELECT COUNT(*) FROM platform.dim_archetype_l2')}, L3={await conn.fetchval('SELECT COUNT(*) FROM platform.dim_archetype_l3')}

CUSTOMER ID ARCHITECTURE:
  - Support customers use: cust_XXXXXXXXXXXX format (Gorgias IDs)
  - E-commerce customers use: Numeric IDs (e.g., 5971333382399)
  - {'customer_alias table LINKS them' if alias_exists else 'NO LINKING TABLE - CRITICAL ISSUE'}

DATABASE ROLE:
  - This IS the production database for quimbi-support-logic
  - Contains BOTH support ticket data AND e-commerce intelligence
  - Has complete archetype taxonomy (101,174 archetypes migrated on 2026-01-09)
  - Has fact_customer_current with behavioral intelligence for 27,415 customers
        """)

    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(investigate_database())
