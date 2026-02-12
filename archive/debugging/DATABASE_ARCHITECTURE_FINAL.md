# Database Architecture - Final Analysis

**Date**: January 8, 2026
**Status**: ROOT CAUSE IDENTIFIED

---

## The Complete Picture

You have **TWO separate databases** in **TWO separate Railway projects**:

### Database 1: TURNTABLE (Support Logic Database)
**Railway Project**: `authentic-comfort`
**Connection**: `turntable.proxy.rlwy.net:30126`
**Used By**: Support Logic Backend

**Contains**:
```
✅ customers (6 records) - Support/Gorgias customer IDs
   - cust_3535104cbde4 (Emily Chen)
   - cust_35cedea6d07b (John Doe)
   - cust_9167fc4632aa (Mike Brown)
   - etc.

✅ tickets (4 records) - Support tickets
✅ messages - Ticket conversations
✅ agents - Support agents
✅ webhook_events - Gorgias webhooks

✅ combined_sales (1.2M records) - E-commerce transactions
✅ fact_customer_current (27,415 records) - Behavioral intelligence
✅ fact_customer_history - Historical snapshots
✅ customer_metadata (0 records) - EMPTY
✅ customer_profile_history (0 records) - EMPTY

❌ Missing: dim_archetype_l1/l2/l3 (archetype lookup tables)
```

**Purpose**: Combined database trying to hold both support and e-commerce data, but **customer IDs don't match** between the two systems.

---

### Database 2: SWITCHYARD (AI Intelligence Database)
**Railway Project**: `Ecommerce Backend -- Quimbi`
**Connection**: `switchyard.proxy.rlwy.net:47164`
**Used By**: AI Brain Backend

**Contains**:
```
✅ fact_customer_current (27,415 records) - Numeric customer IDs
   - 4612288741551
   - 4612327997615
   - 5624244502703
   - etc.

✅ fact_customer_history - Historical snapshots
✅ combined_sales (1.2M records) - E-commerce transactions
✅ customer_metadata (? records)
✅ customer_profile_history (? records)

✅ dim_archetype_l1 - Level 1 archetype definitions
✅ dim_archetype_l2 - Level 2 archetype definitions
✅ dim_archetype_l3 - Level 3 archetype definitions

❌ Missing: customers table (NO support customer data)
❌ Missing: tickets, messages (NO support data)
```

**Purpose**: Pure e-commerce intelligence database with 27K customers from Shopify, but **has no knowledge of support tickets or support customer IDs**.

---

## Why Customer Intelligence Doesn't Work

```
┌─────────────────────────────────────────────┐
│ SUPPORT TICKET                              │
│ customer_id: "cust_3535104cbde4"            │
└──────────────┬──────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────┐
│ TURNTABLE DATABASE                          │
│ (turntable.proxy.rlwy.net:30126)            │
│                                             │
│ SELECT * FROM customers                     │
│ WHERE id = 'cust_3535104cbde4'              │
│                                             │
│ Result:                                     │
│   email: emily.chen@example.com             │
│   name: Emily Chen                          │
│   lifetime_value: $5,200 (static)           │
│   churn_risk_score: 0.1 (static)            │
└──────────────┬──────────────────────────────┘
               │
               │ Support Logic calls AI Brain
               │ with customer_id "cust_3535104cbde4"
               │
               ▼
┌─────────────────────────────────────────────┐
│ AI BRAIN                                    │
│ (quimbi-ai-brain-staging.up.railway.app)    │
└──────────────┬──────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────┐
│ SWITCHYARD DATABASE                         │
│ (switchyard.proxy.rlwy.net:47164)           │
│                                             │
│ SELECT * FROM fact_customer_current         │
│ WHERE customer_id = 'cust_3535104cbde4'     │
│                                             │
│ Result: ❌ 0 rows                           │
│ (table only has numeric IDs like           │
│  4612288741551, not cust_ format)           │
└──────────────┬──────────────────────────────┘
               │
               ▼
    AI Brain Response:
    "Customer cust_3535104cbde4 not found"
```

---

## The Missing Link

Neither database has a `customer_alias` table to link:
- Support customer ID (`cust_3535104cbde4`)
- To e-commerce customer ID (numeric like `4612288741551`)

**Additionally**:
- `turntable` has `fact_customer_current` with 27K customers BUT uses numeric IDs
- `switchyard` has `fact_customer_current` with 27K customers AND uses numeric IDs
- Both databases might have the SAME e-commerce customers, just different tables
- BUT neither has the 6 support customers from Gorgias

---

## Critical Questions

### 1. Are the 6 support customers ALSO in the 27K e-commerce customers?

Likely **YES** - Emily Chen probably made Shopify purchases under her email `emily.chen@example.com`

**How to find**: Search `combined_sales` table for orders containing products bought by someone with email matching Emily's email (if email exists in order data)

### 2. Why are there 27K customers in BOTH databases?

- `turntable.fact_customer_current`: 27,415 records
- `switchyard.fact_customer_current`: 27,415 records

These are likely:
- **THE SAME DATA** synced/mirrored between databases
- Both represent the full Shopify customer base
- Turntable was meant to be a mirror of switchyard (as you mentioned)

### 3. Where do the `cust_XXXX` IDs come from?

These are likely:
- **Gorgias customer IDs** from the support/helpdesk system
- Created when customers open support tickets
- NOT from Shopify (which uses numeric IDs)
- Stored in `turntable.customers` table

---

## The Solution: Create Customer Alias Table in TURNTABLE

Since:
1. Support Logic uses `turntable` database
2. AI Brain uses `switchyard` database
3. We need to link support customer IDs → e-commerce customer IDs

**Best approach**: Add `customer_alias` table to `turntable` database

```sql
-- Add to TURNTABLE database
CREATE TABLE customer_alias (
    support_customer_id VARCHAR(255) PRIMARY KEY,  -- cust_3535104cbde4
    ecommerce_customer_id BIGINT NOT NULL,          -- 4612288741551
    email VARCHAR(255),                             -- emily.chen@example.com
    shopify_customer_id BIGINT,                     -- Original Shopify ID
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_customer_alias_ecommerce ON customer_alias(ecommerce_customer_id);
CREATE INDEX idx_customer_alias_email ON customer_alias(email);
```

---

## How to Populate customer_alias Table

### Option 1: Match by Email (If Available)

If the `combined_sales` or another table in switchyard has email data:

```sql
-- Find Emily Chen's e-commerce customer ID
SELECT DISTINCT customer_id, email
FROM combined_sales  -- or orders table
WHERE email = 'emily.chen@example.com'
LIMIT 1;

-- Result: customer_id = 4612288741551

-- Insert mapping
INSERT INTO customer_alias (support_customer_id, ecommerce_customer_id, email)
VALUES ('cust_3535104cbde4', 4612288741551, 'emily.chen@example.com');
```

### Option 2: Manual Lookup in Shopify Admin

1. Log into Shopify admin
2. Search for each customer by email:
   - emily.chen@example.com
   - john.doe@example.com
   - etc.
3. Copy their Shopify customer ID (numeric)
4. Insert into `customer_alias` table

### Option 3: Use Shopify API

```python
import shopify

# Get customer by email
customer = shopify.Customer.search(query="email:emily.chen@example.com")[0]
shopify_customer_id = customer.id

# Insert into customer_alias
await db.execute("""
    INSERT INTO customer_alias (support_customer_id, ecommerce_customer_id, email)
    VALUES (:support_id, :shopify_id, :email)
""", {
    "support_id": "cust_3535104cbde4",
    "shopify_id": shopify_customer_id,
    "email": "emily.chen@example.com"
})
```

---

## Update Support Logic to Use Mapping

Once `customer_alias` table is populated, update Support Logic backend:

```python
# In quimbi-support-logic/app/services/quimbi_client.py

async def resolve_customer_id(self, support_customer_id: str) -> Optional[str]:
    """
    Resolve support customer ID to e-commerce customer ID.

    Args:
        support_customer_id: Support system ID (e.g., "cust_3535104cbde4")

    Returns:
        E-commerce customer ID as string, or None if not found
    """
    from app.database import get_db
    from sqlalchemy import text

    async for db in get_db():
        result = await db.execute(
            text("""
                SELECT ecommerce_customer_id
                FROM customer_alias
                WHERE support_customer_id = :id
            """),
            {"id": support_customer_id}
        )
        row = result.fetchone()
        return str(row[0]) if row else None


async def get_customer_intelligence(self, customer_id: str) -> Dict[str, Any]:
    """Get AI-powered customer intelligence."""

    # Resolve support customer ID to e-commerce ID
    ecommerce_id = await self.resolve_customer_id(customer_id)

    if not ecommerce_id:
        logger.warning(f"No e-commerce mapping found for customer {customer_id}")
        # Fall back to basic customer data from local database
        return await self.get_basic_customer_data(customer_id)

    # Call AI Brain with e-commerce customer ID
    response = await self.client.post(
        f"{self.base_url}/api/intelligence/analyze",
        json={"customer_id": ecommerce_id},  # Use e-commerce ID!
        headers=self.headers
    )

    return response.json()
```

---

## Alternative: Update AI Brain to Accept Both ID Formats

Instead of (or in addition to) customer_alias table, update AI Brain to handle support customer IDs:

```python
# In AI Brain backend

async def analyze_customer(customer_id: str):
    """
    Analyze customer intelligence.
    Accepts both support IDs (cust_XXXX) and e-commerce IDs (numeric).
    """

    # Check if support customer ID format
    if customer_id.startswith("cust_"):
        # Connect to turntable database
        turntable_engine = create_async_engine(TURNTABLE_DATABASE_URL)
        async with turntable_engine.connect() as conn:
            # Look up in customer_alias table
            result = await conn.execute(
                "SELECT ecommerce_customer_id FROM customer_alias WHERE support_customer_id = :id",
                {"id": customer_id}
            )
            row = result.fetchone()

            if row:
                customer_id = str(row[0])  # Convert to e-commerce ID
            else:
                # Fall back to basic customer data
                result = await conn.execute(
                    "SELECT * FROM customers WHERE id = :id",
                    {"id": customer_id}
                )
                customer = result.fetchone()
                return build_basic_intelligence(customer)

    # Now query switchyard database with e-commerce ID
    result = await db.execute(
        "SELECT * FROM fact_customer_current WHERE customer_id = :id",
        {"id": customer_id}
    )

    # Build full intelligence response...
```

---

## Recommended Implementation Plan

### Phase 1: Quick Fix (Today - 2 hours)

1. **Create `customer_alias` table** in turntable database
2. **Find e-commerce IDs** for the 6 support customers:
   - Emily Chen → ?
   - John Doe → ?
   - Mike Brown → ?
   - David Kim → ?
   - Lisa Martinez → ?
   - Sarah Wilson → ?
3. **Manually insert mappings** into customer_alias
4. **Update Support Logic** to resolve IDs before calling AI Brain
5. **Test** with Emily Chen ticket

### Phase 2: Robust Solution (This Week)

1. **Add email to combined_sales** or create email lookup table
2. **Automate mapping creation** when new support customers added
3. **Add fallback logic** for unmapped customers
4. **Monitor mapping coverage**

### Phase 3: Architecture Improvement (Next Sprint)

1. **Consolidate to single customer ID system**
2. **Sync Shopify customer IDs to Gorgias**
3. **Eliminate need for customer_alias mapping**
4. **Single source of truth for customer identity**

---

## Next Steps

**IMMEDIATE ACTION**:

1. ❓ **Can you check if `combined_sales` table has email data?**
   - If yes, we can automatically match customers by email
   - If no, we need manual lookup via Shopify admin or API

2. ✅ **I'll create the `customer_alias` table**
   - SQL migration ready to run on turntable database

3. 🔍 **Find the 6 customer mappings**
   - Need either email data or Shopify admin access

4. 💻 **Update Support Logic code**
   - Add customer ID resolution logic
   - Deploy to Railway

5. 🧪 **Test with Emily Chen**
   - Verify full customer intelligence loads
   - Validate AI personalization works

**Which approach would you like to take?**
A) Check for email data first (fastest if available)
B) Manual Shopify admin lookup (guaranteed but slower)
C) Use Shopify API (automated but requires API setup)
