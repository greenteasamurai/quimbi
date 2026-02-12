#!/usr/bin/env python3
"""
Investigate whether repulling tickets or orders would fix the mapping issue
"""
import asyncio
import asyncpg
import httpx
import base64

DATABASE_URL = "postgresql://postgres:YOUR_PASSWORD@turntable.proxy.rlwy.net:30126/railway"

GORGIAS_API_KEY = "YOUR_GORGIAS_API_KEY"
GORGIAS_DOMAIN = "YOUR_DOMAIN"
GORGIAS_USERNAME = "YOUR_EMAIL"
GORGIAS_BASE_URL = f"https://{GORGIAS_DOMAIN}.gorgias.com/api"

async def main():
    conn = await asyncpg.connect(DATABASE_URL)

    print('=' * 80)
    print('DATA FRESHNESS INVESTIGATION')
    print('=' * 80)

    # Check ticket creation dates
    print('\n1. TICKET DATA FRESHNESS:\n')

    ticket_dates = await conn.fetchrow('''
        SELECT
            MIN(created_at) as oldest_ticket,
            MAX(created_at) as newest_ticket,
            MAX(updated_at) as last_update,
            COUNT(*) as total_tickets
        FROM support_app.tickets
    ''')

    print(f'Oldest ticket: {ticket_dates["oldest_ticket"]}')
    print(f'Newest ticket: {ticket_dates["newest_ticket"]}')
    print(f'Last update: {ticket_dates["last_update"]}')
    print(f'Total tickets: {ticket_dates["total_tickets"]:,}')

    # Check order data freshness
    print('\n2. ORDER DATA FRESHNESS:\n')

    order_dates = await conn.fetchrow('''
        SELECT
            MIN(order_date) as oldest_order,
            MAX(order_date) as newest_order,
            COUNT(*) as total_orders,
            COUNT(DISTINCT customer_id) as unique_customers
        FROM public.combined_sales
        WHERE customer_id IS NOT NULL
    ''')

    print(f'Oldest order: {order_dates["oldest_order"]}')
    print(f'Newest order: {order_dates["newest_order"]}')
    print(f'Total orders: {order_dates["total_orders"]:,}')
    print(f'Unique customers: {order_dates["unique_customers"]:,}')

    # Check Gorgias customer ID patterns
    print('\n3. GORGIAS CUSTOMER ID ANALYSIS:\n')

    gorgias_stats = await conn.fetchrow('''
        SELECT
            COUNT(*) as ticket_count,
            COUNT(DISTINCT customer_id) as unique_customers,
            MIN(created_at) as oldest,
            MAX(created_at) as newest
        FROM support_app.tickets
        WHERE LENGTH(customer_id) = 9
    ''')

    print(f'9-digit IDs (Gorgias):')
    print(f'  Tickets: {gorgias_stats["ticket_count"]:,}')
    print(f'  Unique customers: {gorgias_stats["unique_customers"]:,}')
    print(f'  Date range: {gorgias_stats["oldest"]} to {gorgias_stats["newest"]}')

    # Check if 9-digit IDs exist in Gorgias
    print('\n4. VALIDATING CUSTOMER ID SOURCE:\n')

    sample_9digit = await conn.fetch('''
        SELECT DISTINCT customer_id
        FROM support_app.tickets
        WHERE LENGTH(customer_id) = 9
        LIMIT 5
    ''')

    print('Testing if 9-digit IDs exist in Gorgias API...\n')

    auth_string = f'{GORGIAS_USERNAME}:{GORGIAS_API_KEY}'
    auth_b64 = base64.b64encode(auth_string.encode('ascii')).decode('ascii')

    headers = {
        'Authorization': f'Basic {auth_b64}',
        'Content-Type': 'application/json'
    }

    in_gorgias = 0
    has_shopify_id = 0

    async with httpx.AsyncClient() as client:
        for row in sample_9digit:
            gorgias_id = row['customer_id']
            try:
                response = await client.get(
                    f'{GORGIAS_BASE_URL}/customers/{gorgias_id}',
                    headers=headers,
                    timeout=10.0
                )

                if response.status_code == 200:
                    data = response.json()
                    email = data.get('email', 'N/A')

                    # Check if Gorgias has Shopify customer ID field
                    external_id = data.get('external_id')
                    shopify_id = data.get('shopify_customer_id')
                    integration_id = data.get('integration', {}).get('shopify_customer_id') if isinstance(data.get('integration'), dict) else None

                    print(f'✅ {gorgias_id} exists in Gorgias')
                    print(f'   Email: {email}')
                    print(f'   External ID: {external_id}')
                    print(f'   Shopify ID field: {shopify_id}')
                    print(f'   Integration Shopify ID: {integration_id}')

                    if shopify_id or integration_id or (external_id and len(str(external_id)) == 13):
                        has_shopify_id += 1
                        print(f'   ✅ HAS SHOPIFY ID IN GORGIAS!')

                    in_gorgias += 1
                    print()
                elif response.status_code == 404:
                    print(f'❌ {gorgias_id} NOT in Gorgias (404)\n')
                else:
                    print(f'⚠️  {gorgias_id} API error: {response.status_code}\n')

                await asyncio.sleep(0.6)
            except Exception as e:
                print(f'❌ {gorgias_id} Error: {str(e)}\n')

    # Check overlap between ticket customers and order customers
    print('\n5. CURRENT OVERLAP ANALYSIS:\n')

    overlap = await conn.fetchval('''
        SELECT COUNT(DISTINCT t.customer_id)
        FROM support_app.tickets t
        WHERE EXISTS (
            SELECT 1 FROM public.combined_sales cs
            WHERE cs.customer_id = t.customer_id
        )
    ''')

    total_ticket_customers = await conn.fetchval('SELECT COUNT(DISTINCT customer_id) FROM support_app.tickets')
    overlap_pct = (overlap / total_ticket_customers * 100) if total_ticket_customers > 0 else 0

    print(f'Ticket customers also in orders: {overlap:,} / {total_ticket_customers:,} ({overlap_pct:.1f}%)')

    # THE BIG QUESTION: Check if Gorgias tickets API returns Shopify customer IDs
    print('\n6. CHECKING GORGIAS TICKETS API:\n')
    print('Fetching sample ticket from Gorgias to see if it has Shopify customer ID...\n')

    async with httpx.AsyncClient() as client:
        try:
            # Get recent tickets
            response = await client.get(
                f'{GORGIAS_BASE_URL}/tickets',
                headers=headers,
                params={'limit': 1},
                timeout=10.0
            )

            if response.status_code == 200:
                data = response.json()
                tickets = data.get('data', [])

                if tickets:
                    ticket = tickets[0]
                    print(f'Sample Gorgias Ticket #{ticket.get("id")}:')
                    print(f'  Customer ID: {ticket.get("customer", {}).get("id")}')
                    print(f'  Customer email: {ticket.get("customer", {}).get("email")}')

                    # Check all customer fields
                    customer = ticket.get('customer', {})
                    print(f'\n  Customer object keys: {list(customer.keys())}')

                    if 'external_id' in customer:
                        print(f'  External ID: {customer["external_id"]}')
        except Exception as e:
            print(f'Error: {e}')

    print('\n' + '=' * 80)
    print('RECOMMENDATION')
    print('=' * 80)

    print('\n🔍 FINDINGS:\n')
    print(f'1. Current ticket-order overlap: {overlap_pct:.1f}%')
    print(f'2. Gorgias customers tested: {in_gorgias}/{len(sample_9digit)}')
    print(f'3. Gorgias records with Shopify IDs: {has_shopify_id}/{in_gorgias}')

    print('\n📋 REPULL DECISION MATRIX:\n')

    if has_shopify_id > 0:
        print('✅ REPULL TICKETS FROM GORGIAS - YES!')
        print('   Reason: Gorgias DOES store Shopify customer IDs')
        print('   Expected result: Direct customer ID mapping without email lookup')
        print('   Impact: Could achieve 90%+ coverage instantly')
        print('\n   🎯 ACTION: Repull tickets from Gorgias, importing Shopify customer ID field')
    else:
        print('❌ REPULL TICKETS FROM GORGIAS - NO')
        print('   Reason: Gorgias only stores its own customer IDs')
        print('   Expected result: Same 9-digit Gorgias IDs, no improvement')
        print('   Impact: No change in coverage')
        print('\n   🎯 ACTION: Continue with email-based mapping (current approach is correct)')

    print('\n📦 REPULL ORDERS FROM SHOPIFY:\n')

    days_old = (order_dates["newest_order"] - order_dates["oldest_order"]).days if order_dates["newest_order"] and order_dates["oldest_order"] else 0

    if order_dates["newest_order"]:
        from datetime import datetime, timezone
        import datetime as dt
        days_since_update = (datetime.now(timezone.utc) - order_dates["newest_order"]).days

        if days_since_update > 7:
            print(f'⚠️  CONSIDER REPULLING - Last order is {days_since_update} days old')
            print(f'   New orders may exist that would improve customer coverage')
        else:
            print(f'✅ Orders are current (last order {days_since_update} days ago)')
            print(f'   Repulling would not significantly improve coverage')

    print('\n' + '=' * 80)
    print('FINAL RECOMMENDATION')
    print('=' * 80)

    if has_shopify_id > 0:
        print('\n🎯 REPULL TICKETS with correct Shopify customer ID field mapping')
    else:
        print('\n✅ Continue with email-based mapping (already in progress)')
        print('   Gorgias does not store Shopify customer IDs natively')
        print('   Email lookup is the only reliable mapping method')

    await conn.close()

if __name__ == "__main__":
    asyncio.run(main())
