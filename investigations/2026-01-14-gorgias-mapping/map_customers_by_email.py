#!/usr/bin/env python3
"""
Map Gorgias Customers to Shopify by Email Address
==================================================

Since Gorgias customer objects don't have Shopify IDs populated,
we'll use email addresses to map Gorgias customers to Shopify customers.

Strategy:
1. Get all Gorgias customer IDs from tickets (9-digit)
2. Fetch email from Gorgias API for each customer
3. Search Shopify for customer by email
4. Create mapping table: gorgias_id → shopify_id
5. Update tickets table with Shopify customer IDs
"""

import asyncio
import asyncpg
import httpx
import base64
from typing import Dict, Optional
import csv

# Configuration
DATABASE_URL = "postgresql://postgres:YOUR_PASSWORD@turntable.proxy.rlwy.net:30126/railway"

# Gorgias Configuration
GORGIAS_API_KEY = "YOUR_GORGIAS_API_KEY"
GORGIAS_DOMAIN = "YOUR_DOMAIN"
GORGIAS_USERNAME = "YOUR_EMAIL"
GORGIAS_BASE_URL = f"https://{GORGIAS_DOMAIN}.gorgias.com/api"

# Shopify Configuration
SHOPIFY_ACCESS_TOKEN = "YOUR_SHOPIFY_ACCESS_TOKEN"
SHOPIFY_API_VERSION = "2024-10"
SHOPIFY_SHOP_NAME = "YOUR_SHOP_NAME"
SHOPIFY_BASE_URL = f"https://{SHOPIFY_SHOP_NAME}.myshopify.com/admin/api/{SHOPIFY_API_VERSION}"

async def get_gorgias_customer_email(client: httpx.AsyncClient, gorgias_id: str) -> Optional[str]:
    """Fetch customer email from Gorgias"""
    try:
        auth_string = f"{GORGIAS_USERNAME}:{GORGIAS_API_KEY}"
        auth_b64 = base64.b64encode(auth_string.encode('ascii')).decode('ascii')

        headers = {
            "Authorization": f"Basic {auth_b64}",
            "Content-Type": "application/json"
        }

        url = f"{GORGIAS_BASE_URL}/customers/{gorgias_id}"
        response = await client.get(url, headers=headers)

        if response.status_code == 200:
            customer = response.json()
            return customer.get('email')
        return None
    except:
        return None

async def search_shopify_customer_by_email(client: httpx.AsyncClient, email: str) -> Optional[str]:
    """Search Shopify for customer by email"""
    try:
        headers = {
            "X-Shopify-Access-Token": SHOPIFY_ACCESS_TOKEN,
            "Content-Type": "application/json"
        }

        url = f"{SHOPIFY_BASE_URL}/customers/search.json"
        response = await client.get(url, headers=headers, params={"query": f"email:{email}"})

        if response.status_code == 200:
            data = response.json()
            customers = data.get('customers', [])

            if len(customers) > 0:
                return str(customers[0]['id'])
        return None
    except:
        return None

async def main():
    print("=" * 60)
    print("MAPPING GORGIAS TO SHOPIFY VIA EMAIL")
    print("=" * 60)
    print()

    # Connect to database
    print("1. Connecting to database...")
    conn = await asyncpg.connect(DATABASE_URL)
    print("   ✅ Connected")
    print()

    # Get unique Gorgias customer IDs (9-digit)
    print("2. Fetching Gorgias customer IDs...")
    gorgias_ids = await conn.fetch('''
        SELECT DISTINCT customer_id
        FROM support_app.tickets
        WHERE LENGTH(customer_id) = 9
        ORDER BY customer_id
    ''')

    print(f"   ✅ Found {len(gorgias_ids):,} unique Gorgias customer IDs")
    print()

    # Process ALL customers
    total = len(gorgias_ids)
    print(f"3. Mapping customers via email (processing all {total:,})...")
    print("   Estimated time: ~2-3 hours")
    print("   Saving progress every 100 customers to customer_id_mapping.csv")
    print()

    mappings = []
    no_email = []
    not_in_shopify = []

    async with httpx.AsyncClient(timeout=30.0) as client:
        for i, row in enumerate(gorgias_ids, 1):
            gorgias_id = row['customer_id']
            print(f"   [{i}/{total}] Gorgias {gorgias_id}...", end=" ")

            # Get email from Gorgias
            email = await get_gorgias_customer_email(client, gorgias_id)

            if not email:
                no_email.append(gorgias_id)
                print("❌ No email")
                await asyncio.sleep(0.3)
                continue

            print(f"Email: {email}...", end=" ")

            # Search Shopify by email
            shopify_id = await search_shopify_customer_by_email(client, email)

            if shopify_id:
                mappings.append({
                    'gorgias_id': gorgias_id,
                    'shopify_id': shopify_id,
                    'email': email
                })
                print(f"✅ Shopify ID: {shopify_id}")
            else:
                not_in_shopify.append({'gorgias_id': gorgias_id, 'email': email})
                print("⚠️  Not found in Shopify")

            # Save progress every 100 customers
            if i % 100 == 0:
                with open('/Users/scottallen/Q_1.0/customer_id_mapping.csv', 'w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=['gorgias_id', 'shopify_id', 'email'])
                    writer.writeheader()
                    writer.writerows(mappings)
                print(f"\n   💾 Saved progress ({len(mappings)} mappings so far)\n")

            # Rate limiting
            await asyncio.sleep(0.6)

    print()
    print("=" * 60)
    print("RESULTS")
    print("=" * 60)
    print(f"Processed: {total:,}")
    print(f"Successful mappings: {len(mappings)}")
    print(f"No email in Gorgias: {len(no_email)}")
    print(f"Not found in Shopify: {len(not_in_shopify)}")
    print()

    if len(mappings) > 0:
        print("✅ SUCCESSFUL MAPPINGS:")
        for mapping in mappings:
            print(f"   Gorgias {mapping['gorgias_id']} ({mapping['email']}) → Shopify {mapping['shopify_id']}")

        # Save to CSV
        with open('/Users/scottallen/Q_1.0/customer_id_mapping.csv', 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['gorgias_id', 'shopify_id', 'email'])
            writer.writeheader()
            writer.writerows(mappings)

        print()
        print(f"✅ Saved mappings to customer_id_mapping.csv")
        print()
        print("Next steps:")
        print("  1. Run with ALL customers (may take ~2 hours for 14K customers)")
        print("  2. Update support_app.tickets with Shopify customer IDs")
        print("  3. Regenerate customer intelligence")
        print("  4. Verify ticket coverage")
    else:
        print("❌ No mappings found - all customers either have no email or don't exist in Shopify")

    await conn.close()

if __name__ == "__main__":
    asyncio.run(main())
