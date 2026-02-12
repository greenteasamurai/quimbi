# Customer ID Mapping Across Systems

## Overview
The Quimbi support system integrates three different customer identification systems:
1. **Gorgias** (support ticketing)
2. **Shopify** (e-commerce platform)
3. **Platform** (Quimbi customer intelligence)

## Database Tables and ID Fields

### 1. `public.customer_alias` - **Identity Resolution Table**
**Purpose**: Maps support system customer IDs to e-commerce customer IDs

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `support_customer_id` | varchar | Internal support system ID | `cust_3535104cbde4` |
| `ecommerce_customer_id` | bigint | **Shopify customer ID** | `5971333382399` |
| `email` | varchar | Customer email (for matching) | `emily.chen@example.com` |
| `shopify_customer_id` | bigint | Legacy/duplicate field | NULL or same as ecommerce |
| `notes` | text | Mapping metadata | "Mapped to real Shopify customer..." |

**Key Insight**: `ecommerce_customer_id` is the **Shopify customer ID** that links to intelligence data.

### 2. `platform.customer_profiles` - **Customer Intelligence**
**Purpose**: Stores behavioral analytics, LTV, churn risk, segments

| Column | Type | Description |
|--------|------|-------------|
| `customer_id` | varchar | **Shopify customer ID** (as string) |
| Many intelligence fields | various | LTV, orders, churn, segments, etc. |

**Example**: Customer `'5971333382399'` has $523K LTV, 1817 orders

### 3. `public.combined_sales` - **Order History**
**Purpose**: All historical orders with customer linkage

| Column | Type | Description |
|--------|------|-------------|
| `customer_id` | varchar | **Shopify customer ID** |
| `customer_email` | varchar | Customer email |
| Other order fields | various | Order details |

### 4. `public.customers` - **Support System Customers**
**Purpose**: SQLAlchemy model for support ticket system

| Column | Type | Description |
|--------|------|-------------|
| `id` | varchar | Can be support_customer_id OR Shopify ID |
| `email` | varchar | Customer email |
| `name` | varchar | Customer name |

## ID Mapping Flow

### Gorgias → Shopify → Platform Intelligence

```
Gorgias Ticket
  ├─ customer.id = 508639575 (Gorgias customer ID - NOT in our system)
  ├─ customer.email = "mrsjulieruch@gmail.com"
  └─ customer.external_id = MAY contain Shopify ID (if integrated)

                    ↓ RESOLVE VIA EMAIL ↓

public.customer_alias
  ├─ email = "mrsjulieruch@gmail.com"
  ├─ ecommerce_customer_id = 5025206403247 (Shopify ID)
  └─ support_customer_id = "cust_abc123" (internal)

                    ↓ USE SHOPIFY ID ↓

platform.customer_profiles
  ├─ customer_id = "5025206403247" (string)
  ├─ lifetime_value = 877638.42
  ├─ total_orders = 10
  ├─ churn_risk_score = 0.25
  └─ [all intelligence fields...]
```

## Current Issues

### ❌ Problem 1: Gorgias Customer IDs Don't Match
- Gorgias customer IDs (508639575, 821584059, etc.) are **Gorgias-internal IDs**
- These do NOT exist in `customer_alias.ecommerce_customer_id`
- Result: No customer intelligence available

### ❌ Problem 2: Missing Email-Based Resolution
- System needs to resolve Gorgias customers by **email**
- Look up email in `customer_alias` or `platform.customer_profiles`
- Get the Shopify customer ID
- Then fetch intelligence

### ❌ Problem 3: Ticket Import Uses Wrong IDs
- Current import uses Gorgias customer ID directly
- Should use resolved Shopify ID instead

## Solution: Customer ID Resolver Service

### Implementation Plan

1. **Create `CustomerResolver` class** in `quimbi-support-logic`
   - Input: email, gorgias_id, or any customer identifier
   - Output: Shopify customer ID + intelligence flag

2. **Update ticket import**:
   ```python
   gorgias_customer = ticket_data.get('customer', {})
   email = gorgias_customer.get('email')

   # Resolve to Shopify ID
   shopify_id = await resolver.resolve_by_email(email)

   # Use Shopify ID for ticket
   ticket.customer_id = shopify_id
   ```

3. **Update frontend API calls**:
   - Always use Shopify customer ID
   - Customer intelligence will load automatically

4. **Create migration**:
   - Add Gorgias customer ID field to `customer_alias`
   - Populate from Gorgias API for existing customers

## Mapping Table Schema Update

### Proposed: Enhanced `public.customer_alias`

```sql
ALTER TABLE public.customer_alias
ADD COLUMN gorgias_customer_id BIGINT,
ADD COLUMN last_synced_at TIMESTAMP,
ADD COLUMN sync_source VARCHAR(50);

CREATE INDEX idx_customer_alias_gorgias
ON public.customer_alias(gorgias_customer_id);

CREATE INDEX idx_customer_alias_email
ON public.customer_alias(LOWER(email));
```

## Resolution Priority

When resolving a customer ID, try in order:

1. **Direct Shopify ID** (if already known)
2. **Email lookup** in `customer_alias.email`
3. **Email lookup** in `platform.customer_profiles` (has email in some cases)
4. **Gorgias customer ID** (after adding to alias table)
5. **Create new mapping** if customer exists in Shopify but not in alias table

## Example Resolution Code

```python
class CustomerResolver:
    async def resolve(self, email: str = None, gorgias_id: int = None) -> Optional[str]:
        """
        Resolve any customer identifier to Shopify customer ID.

        Returns: Shopify customer ID (string) or None
        """
        # Try email first
        if email:
            result = await db.execute(
                "SELECT ecommerce_customer_id FROM public.customer_alias WHERE email = $1",
                email
            )
            if result:
                return str(result['ecommerce_customer_id'])

        # Try Gorgias ID
        if gorgias_id:
            result = await db.execute(
                "SELECT ecommerce_customer_id FROM public.customer_alias WHERE gorgias_customer_id = $1",
                gorgias_id
            )
            if result:
                return str(result['ecommerce_customer_id'])

        return None
```

## Action Items

- [x] Document current ID mapping structure
- [ ] Add `gorgias_customer_id` column to `customer_alias`
- [ ] Implement `CustomerResolver` service
- [ ] Update Gorgias ticket import to use resolver
- [ ] Sync existing Gorgias customers to `customer_alias`
- [ ] Update frontend to display intelligence when available
- [ ] Add fallback UI for customers without intelligence
