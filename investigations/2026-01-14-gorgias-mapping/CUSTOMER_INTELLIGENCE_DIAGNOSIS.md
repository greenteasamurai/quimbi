# Customer Intelligence Missing - Root Cause Analysis

**Date**: January 8, 2026
**Status**: ❌ Customer intelligence features non-functional
**Priority**: CRITICAL

---

## Problem Statement

The AI features are "working as a general chat capability but all of the customer intelligence is missing." When customers open support tickets, the AI Brain cannot provide:

- Customer DNA/thumbprint (behavioral archetypes)
- Personalized communication guidance
- Churn risk predictions
- Accurate LTV forecasts
- Behavioral segments

---

## Root Cause: Two Separate Customer ID Systems

The turntable production database contains data from **two different systems** that are not linked:

### System 1: Support/Gorgias (Tickets)
**Customer ID Format**: `cust_XXXX` (e.g., `cust_3535104cbde4`)

**Tables**:
- `customers` (6 records) - Basic customer profiles from support system
- `tickets` (4 records) - Support tickets referencing `cust_XXXX` IDs
- `messages` - Ticket conversation history

**Sample Customers**:
```
cust_a50692dfbdc2: David Kim - LTV $8,900, Churn 0.05
cust_3535104cbde4: Emily Chen - LTV $5,200, Churn 0.1
cust_9246d6ef3665: Lisa Martinez - LTV $3,200, Churn 0.4
cust_35cedea6d07b: John Doe - LTV $2,500, Churn 0.2
cust_bbec3243a4f1: Sarah Wilson - LTV $1,800, Churn 0.3
cust_9167fc4632aa: Mike Brown - LTV $450, Churn 0.8
```

### System 2: E-commerce/Shopify (Sales & Intelligence)
**Customer ID Format**: Numeric (e.g., `4595327303855`)

**Tables**:
- `combined_sales` (1.2M records) - E-commerce transaction history
- `fact_customer_current` (27,415 records) - Customer behavioral data with archetypes
- `fact_customer_history` - Historical snapshots
- `customer_metadata` (0 records) - EMPTY, needs population

**Sample Customer IDs**:
```
4595297157295
4595297222831
4595307741359
4595309150383
4626393858223
```

### The Disconnect

**No mapping table exists** to link:
- Support customer `cust_3535104cbde4` (Emily Chen)
- To her e-commerce customer ID in `fact_customer_current`
- Without this link, AI Brain can't access her purchase history, behavioral patterns, or archetype classification

---

## Impact on AI Features

### 1. Smart Inbox Ordering - PARTIALLY WORKING ⚠️
- ✅ Works: Basic urgency scoring (ticket age, priority)
- ❌ Broken: Customer value scoring (uses generic LTV from `customers` table, not actual behavioral data)
- ❌ Broken: Churn risk scoring (uses static score, not AI-predicted risk)

### 2. AI Draft Response Generation - DEGRADED 📉
- ✅ Works: Basic GPT-generated responses
- ❌ Broken: Personalization based on customer archetype
- ❌ Broken: VIP treatment intelligence (uses basic LTV, not full profile)
- ❌ Broken: Churn-aware language (uses static churn score)
- Result: **Generic chatbot responses** instead of intelligent, personalized drafts

### 3. Next Best Actions - NOT FUNCTIONAL ❌
- ❌ Cannot generate actions based on customer DNA
- ❌ Revenue at risk calculations inaccurate
- ❌ Retention strategies generic
- ❌ No behavioral segment insights

### 4. Customer Intelligence Panel - EMPTY ❌
- ❌ No archetype display (premium_loyalist, value_seeker, etc.)
- ❌ No behavioral traits
- ❌ No communication guidance
- ❌ Shows only basic data (name, email, static LTV)

---

## Database Architecture Analysis

### Turntable Database Structure

```
Production DB: turntable.proxy.rlwy.net:30126

┌─────────────────────────────────────────────┐
│ SUPPORT SYSTEM (cust_XXXX IDs)             │
├─────────────────────────────────────────────┤
│ customers (6 records)                       │
│   - id: cust_3535104cbde4                   │
│   - email: emily.chen@example.com           │
│   - name: Emily Chen                        │
│   - lifetime_value: $5,200                  │
│   - churn_risk_score: 0.1 (static)          │
│                                             │
│ tickets (4 records)                         │
│   - customer_id → customers.id              │
│                                             │
│ messages                                    │
│   - ticket_id → tickets.id                  │
└─────────────────────────────────────────────┘

        ❌ NO LINK ❌

┌─────────────────────────────────────────────┐
│ E-COMMERCE SYSTEM (numeric IDs)            │
├─────────────────────────────────────────────┤
│ combined_sales (1,288,058 records)          │
│   - customer_id: 4595327303855              │
│   - order_id, product_id, line_item_sales   │
│   - Transactional purchase data             │
│                                             │
│ fact_customer_current (27,415 records)      │
│   - customer_id: 4595327303855              │
│   - archetype_l1_id, archetype_l2_id        │
│   - lifetime_value (calculated)             │
│   - avg_order_value, days_since_purchase    │
│   - churn_risk_score (AI-predicted)         │
│                                             │
│ customer_metadata (0 records) ❌ EMPTY      │
│   - Should have: primary_category,          │
│     preferred_brands, expertise_level,      │
│     project_types, communication prefs      │
└─────────────────────────────────────────────┘
```

### Missing Components

1. **customer_alias** or **customer_mapping** table
   - Should link `cust_3535104cbde4` ↔ `4595327303855`
   - Allows AI Brain to look up e-commerce customer from support ticket

2. **customer_metadata populated**
   - Currently has 0 records despite table existing
   - Should contain 6+ records matching support customers
   - Needs: behavioral segments, communication preferences, product interests

3. **Tramway database connection** (mentioned as source)
   - User stated: "The turntable should be a mirror of this db: tramway.proxy.rlwy.net"
   - Tramway may have the complete dataset with customer mapping
   - Connection attempt failed (wrong credentials or port)

---

## Why AI Brain Returns "Customer not found"

When Support Logic calls AI Brain:

```
POST https://ecommerce-backend-staging-a14c.up.railway.app/api/intelligence/analyze
Body: {"customer_id": "cust_3535104cbde4"}
```

AI Brain queries its database:

```sql
SELECT * FROM fact_customer_current
WHERE customer_id = 'cust_3535104cbde4'
```

**Result**: 0 rows (because fact table only has numeric IDs like `4595327303855`)

AI Brain response:

```json
{
  "error": "Customer cust_3535104cbde4 not found"
}
```

---

## Solution Options

### Option 1: Create customer_alias Mapping Table ✅ RECOMMENDED

Create a table to link both ID systems:

```sql
CREATE TABLE customer_alias (
    support_customer_id VARCHAR(255) PRIMARY KEY,  -- cust_3535104cbde4
    ecommerce_customer_id BIGINT,                   -- 4595327303855
    email VARCHAR(255),                             -- emily.chen@example.com
    created_at TIMESTAMP DEFAULT NOW()
);

-- Populate by matching emails
INSERT INTO customer_alias (support_customer_id, ecommerce_customer_id, email)
SELECT
    c.id as support_customer_id,
    f.customer_id as ecommerce_customer_id,
    c.email
FROM customers c
JOIN (
    SELECT DISTINCT customer_id, email
    FROM fact_customer_current f2
    JOIN combined_sales cs ON f2.customer_id = cs.customer_id
    -- Need to join via email or other common field
) f ON c.email = f.email;
```

**Update Support Logic to resolve customer IDs before calling AI Brain**:

```python
# In support-logic backend
async def get_ecommerce_customer_id(support_customer_id: str) -> Optional[str]:
    """Resolve support customer ID to e-commerce customer ID."""
    result = await db.execute(
        "SELECT ecommerce_customer_id FROM customer_alias WHERE support_customer_id = :id",
        {"id": support_customer_id}
    )
    return result.scalar()

# When calling AI Brain
ecommerce_id = await get_ecommerce_customer_id(ticket.customer_id)
if ecommerce_id:
    intelligence = await quimbi_client.analyze_customer(ecommerce_id)
```

### Option 2: Connect to Tramway Database 🔍 INVESTIGATE

User mentioned: "The turntable should be a mirror of this db: tramway.proxy.rlwy.net"

**Action**:
1. Get tramway database connection details (credentials, port)
2. Check if tramway has customer_alias or complete mapping
3. Determine if tramway is the true source of truth
4. Configure both services to use tramway (or fix turntable mirroring)

### Option 3: Populate customer_metadata for Support Customers ⚠️ PARTIAL

Add metadata records for the 6 support customers with static data:

```sql
INSERT INTO customer_metadata (customer_id, store_id, email, ...)
VALUES ('cust_3535104cbde4', 'default', 'emily.chen@example.com', ...);
```

**Limitation**: This doesn't give access to the 27K customers in `fact_customer_current` with rich behavioral data. Only provides basic intelligence for support customers.

### Option 4: Update AI Brain to Handle Both ID Formats 🔧 CODE CHANGE

Modify AI Brain to:
1. Accept `cust_XXXX` format IDs
2. Query `customers` table for basic data
3. Attempt to match via email to `fact_customer_current`
4. Fall back to generic intelligence if no match

**Cons**: Requires AI Brain code changes, less efficient than database mapping

---

## Recommended Action Plan

### Immediate (Do Now):

1. **Check if email field exists in fact_customer_current or combined_sales**
   - If yes, we can match customers via email
   - Create customer_alias table with email-based matching

2. **Get tramway database credentials from user**
   - Verify if tramway has complete customer mapping
   - Understand database mirroring architecture

3. **Create minimal viable mapping**
   - Map the 6 support customers to their e-commerce IDs (if possible)
   - Test AI features with real customer intelligence

### Short-term (Next Step):

1. **Update Support Logic backend**
   - Add customer ID resolution logic
   - Call AI Brain with e-commerce customer IDs
   - Cache resolved IDs for performance

2. **Populate customer_metadata**
   - For support customers who can't be mapped
   - Provide basic intelligence fallback

3. **Test AI features end-to-end**
   - Verify Emily Chen's customer DNA loads
   - Check personalization works
   - Validate churn risk and LTV predictions

### Long-term (Architecture):

1. **Implement robust customer identity resolution**
   - Handle multiple ID formats
   - Support email-based matching
   - Graceful fallback for unmapped customers

2. **Fix turntable/tramway mirroring**
   - Ensure turntable stays in sync with tramway
   - Understand data flow architecture
   - Monitor sync status

3. **Consolidate customer data**
   - Single source of truth for customer profiles
   - Unified ID system
   - Automated sync between support and e-commerce systems

---

## What the User Needs to See

User requested: **"show what the AI is being exposed to for the 'thumbprint' of this customer"**

### Current State (Broken):
```json
{
  "error": "Customer cust_3535104cbde4 not found"
}
```

### Expected State (After Fix):
```json
{
  "customer_id": "cust_3535104cbde4",
  "ecommerce_customer_id": "4595327303855",
  "archetype": {
    "id": "premium_loyalist",
    "name": "Premium Loyalist",
    "description": "High-value customer focused on quality",
    "l1": "engaged",
    "l2": "frequent_buyer",
    "l3": "premium_oriented"
  },
  "behavioral_metrics": {
    "lifetime_value": 5200.0,
    "total_orders": 32,
    "avg_order_value": 162.50,
    "days_since_last_purchase": 12,
    "customer_tenure_days": 847,
    "purchase_frequency": "biweekly",
    "preferred_categories": ["electronics", "accessories"],
    "avg_product_price": 89.99
  },
  "predictions": {
    "churn_risk": {
      "score": 0.15,
      "level": "low",
      "factors": ["Regular purchase cadence", "High engagement"],
      "trend": "stable"
    },
    "predicted_ltv_12mo": 6800.0
  },
  "communication_guidance": [
    "Use professional, detailed language",
    "Emphasize quality and reliability",
    "Offer premium support options",
    "Respond within 2 hours"
  ],
  "behavioral_segments": [
    "quality_focused",
    "tech_savvy",
    "early_adopter"
  ]
}
```

This is the "thumbprint" - the complete behavioral profile the AI uses to personalize every interaction.

---

## Next Steps

**IMMEDIATE ACTION REQUIRED**:

1. ❓ **User**: Provide tramway database connection details
   - Host, port, username, password
   - Or confirm turntable should be the only database

2. 🔍 **Investigate**: Check if email field exists in e-commerce tables
   - Enables customer matching via email
   - Quick win for mapping 6 support customers

3. ✅ **Decision**: Choose solution approach
   - Option 1: Create customer_alias table (fast, recommended)
   - Option 2: Use tramway database (depends on credentials)
   - Option 3: Modify AI Brain code (slower, more complex)

4. 🧪 **Validate**: Test with Emily Chen once mapping is complete
   - Call AI Brain with her e-commerce customer ID
   - Verify full customer intelligence returns
   - Show user the complete "thumbprint"

---

**Current Status**: Waiting for user input on tramway database access and preferred solution approach.
