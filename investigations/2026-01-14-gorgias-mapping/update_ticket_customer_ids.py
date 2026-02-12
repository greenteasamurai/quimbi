#!/usr/bin/env python3
"""
Update support_app.tickets with correct Shopify customer IDs
Uses the customer_id_mapping.csv created by map_customers_by_email.py
"""
import asyncio
import asyncpg
import csv
from typing import Dict

DATABASE_URL = "postgresql://postgres:XzLuopeMhZwurhlOWaObisBJxiTFViCb@turntable.proxy.rlwy.net:30126/railway"
MAPPING_FILE = "customer_id_mapping.csv"

async def load_mappings() -> Dict[str, str]:
    """Load Gorgias ID -> Shopify ID mappings from CSV"""
    mappings = {}

    with open(MAPPING_FILE, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            gorgias_id = row['gorgias_id']
            shopify_id = row['shopify_id']
            mappings[gorgias_id] = shopify_id

    print(f"Loaded {len(mappings):,} customer ID mappings")
    return mappings

async def create_backup(conn):
    """Create backup of tickets table before updating"""
    print("\n1. Creating backup table...")

    # Drop old backup if exists
    await conn.execute("""
        DROP TABLE IF EXISTS support_app.tickets_backup_before_customer_id_update
    """)

    # Create backup
    await conn.execute("""
        CREATE TABLE support_app.tickets_backup_before_customer_id_update
        AS TABLE support_app.tickets
    """)

    count = await conn.fetchval("""
        SELECT COUNT(*) FROM support_app.tickets_backup_before_customer_id_update
    """)

    print(f"   ✅ Backup created: {count:,} tickets")

async def update_tickets(conn, mappings: Dict[str, str]):
    """Update tickets with correct Shopify customer IDs"""
    print("\n2. Updating tickets with Shopify customer IDs...")

    updated_count = 0
    batch_size = 100

    # Get all Gorgias IDs we have mappings for
    gorgias_ids = list(mappings.keys())

    for i in range(0, len(gorgias_ids), batch_size):
        batch = gorgias_ids[i:i+batch_size]

        # Build UPDATE query for this batch
        for gorgias_id in batch:
            shopify_id = mappings[gorgias_id]

            result = await conn.execute("""
                UPDATE support_app.tickets
                SET customer_id = $1
                WHERE customer_id = $2
            """, shopify_id, gorgias_id)

            # Extract number of rows updated from result string "UPDATE N"
            rows_updated = int(result.split()[-1])
            updated_count += rows_updated

        if (i + batch_size) % 1000 == 0:
            print(f"   Progress: {i + batch_size:,} / {len(gorgias_ids):,} mappings processed...")

    print(f"   ✅ Updated {updated_count:,} tickets")
    return updated_count

async def verify_results(conn):
    """Verify the update results"""
    print("\n3. Verifying results...")

    # Count tickets with 9-digit IDs (Gorgias - should be much lower now)
    gorgias_id_count = await conn.fetchval("""
        SELECT COUNT(*)
        FROM support_app.tickets
        WHERE LENGTH(customer_id) = 9
    """)

    # Count tickets with 13-digit IDs (Shopify - should be much higher now)
    shopify_id_count = await conn.fetchval("""
        SELECT COUNT(*)
        FROM support_app.tickets
        WHERE LENGTH(customer_id) = 13
    """)

    # Count distinct customers
    distinct_customers = await conn.fetchval("""
        SELECT COUNT(DISTINCT customer_id)
        FROM support_app.tickets
    """)

    # Check coverage - how many ticket customers now have intelligence
    coverage_query = """
        SELECT COUNT(DISTINCT t.customer_id)
        FROM support_app.tickets t
        WHERE EXISTS (
            SELECT 1
            FROM platform.customer_profiles cp
            WHERE cp.customer_id = t.customer_id
        )
    """
    customers_with_intelligence = await conn.fetchval(coverage_query)

    total_ticket_customers = await conn.fetchval("""
        SELECT COUNT(DISTINCT customer_id) FROM support_app.tickets
    """)

    coverage_pct = (customers_with_intelligence / total_ticket_customers * 100) if total_ticket_customers > 0 else 0

    print(f"\n   Customer ID Format Distribution:")
    print(f"   - 9-digit IDs (Gorgias): {gorgias_id_count:,} tickets")
    print(f"   - 13-digit IDs (Shopify): {shopify_id_count:,} tickets")
    print(f"   - Distinct customers: {distinct_customers:,}")

    print(f"\n   Customer Intelligence Coverage:")
    print(f"   - Customers with intelligence: {customers_with_intelligence:,} / {total_ticket_customers:,}")
    print(f"   - Coverage: {coverage_pct:.1f}%")

    # Estimate tickets that will get personalized responses
    tickets_with_intelligence = await conn.fetchval("""
        SELECT COUNT(*)
        FROM support_app.tickets t
        WHERE EXISTS (
            SELECT 1
            FROM platform.customer_profiles cp
            WHERE cp.customer_id = t.customer_id
        )
    """)

    total_tickets = await conn.fetchval("SELECT COUNT(*) FROM support_app.tickets")
    ticket_coverage_pct = (tickets_with_intelligence / total_tickets * 100) if total_tickets > 0 else 0

    print(f"\n   Ticket Personalization Coverage:")
    print(f"   - Tickets with customer intelligence: {tickets_with_intelligence:,} / {total_tickets:,}")
    print(f"   - Coverage: {ticket_coverage_pct:.1f}%")

    return {
        'gorgias_ids': gorgias_id_count,
        'shopify_ids': shopify_id_count,
        'customers_with_intelligence': customers_with_intelligence,
        'total_ticket_customers': total_ticket_customers,
        'coverage_pct': coverage_pct,
        'tickets_with_intelligence': tickets_with_intelligence,
        'total_tickets': total_tickets,
        'ticket_coverage_pct': ticket_coverage_pct
    }

async def main():
    print("=" * 80)
    print("UPDATING TICKETS WITH CORRECT SHOPIFY CUSTOMER IDs")
    print("=" * 80)

    # Load mappings
    mappings = await load_mappings()

    # Connect to database
    conn = await asyncpg.connect(DATABASE_URL)

    try:
        # Create backup
        await create_backup(conn)

        # Update tickets
        updated_count = await update_tickets(conn, mappings)

        # Verify results
        results = await verify_results(conn)

        print("\n" + "=" * 80)
        print("UPDATE COMPLETE")
        print("=" * 80)

        print(f"\n✅ Successfully updated {updated_count:,} tickets")
        print(f"✅ Coverage improved from 0.1% to {results['coverage_pct']:.1f}%")
        print(f"✅ {results['ticket_coverage_pct']:.1f}% of tickets now have customer intelligence")

        if results['gorgias_ids'] > 0:
            print(f"\n⚠️  Note: {results['gorgias_ids']:,} tickets still have Gorgias IDs")
            print(f"   (These customers couldn't be mapped via email lookup)")

        print("\n🎯 Next step: AI Brain will now provide personalized responses for mapped customers")

    finally:
        await conn.close()

if __name__ == "__main__":
    asyncio.run(main())
