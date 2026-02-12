# Customer Intelligence Issue - Executive Summary

**Date**: January 8, 2026
**Status**: ❌ CRITICAL - AI features non-functional
**Root Cause**: Customer ID system mismatch

---

## Problem in Plain English

**You said**: "It's working as a general chat capability but all of the customer intelligence is missing."

**Why**: Your turntable production database has customer data from **two disconnected systems**:

1. **Support/Gorgias System** (6 customers)
   - Customer IDs: `cust_3535104cbde4` format
   - Used by: Tickets, Messages, Support Logic
   - Has: Basic profiles (name, email, static LTV)

2. **E-commerce/Shopify System** (27,415 customers)
   - Customer IDs: Numeric like `4595327303855`
   - Used by: Sales data, Behavioral intelligence
   - Has: Purchase history, archetypes, AI predictions

**No link exists** between Emily Chen's support ID (`cust_3535104cbde4`) and her e-commerce ID, so the AI Brain can't access her purchase behavior, archetype, or intelligence data.

---

## What This Breaks

| Feature | Status | Why It's Broken |
|---------|--------|-----------------|
| **Smart Inbox Ordering** | ⚠️ Degraded | Uses static LTV instead of AI-predicted customer value |
| **AI Draft Personalization** | ❌ Broken | Can't access behavioral segments for tone/style adaptation |
| **VIP Treatment** | ❌ Broken | Can't identify premium customers from purchase patterns |
| **Churn-Aware Responses** | ❌ Broken | Uses static churn score, not AI predictions |
| **Next Best Actions** | ❌ Broken | Can't recommend actions without customer DNA |
| **Revenue at Risk** | ❌ Broken | Can't calculate without accurate churn/LTV forecasts |
| **Customer Intelligence Panel** | ❌ Empty | Shows only basic data, no archetype or segments |

**Result**: Generic chatbot responses instead of intelligent, personalized customer interactions.

---

## Database Investigation Results

### Turntable Database (`turntable.proxy.rlwy.net:30126`)

**✅ AVAILABLE**:
- ✅ 6 support customers with basic profiles
- ✅ 4 support tickets
- ✅ 1.2M sales transactions (`combined_sales`)
- ✅ 27,415 customer behavioral records (`fact_customer_current`)
- ✅ All required tables exist

**❌ MISSING**:
- ❌ No `customer_alias` or mapping table
- ❌ No email field in `fact_customer_current` (can't match by email)
- ❌ `customer_metadata` table exists but is EMPTY (0 records)
- ❌ `customer_profile_history` exists but EMPTY (0 records)

### Tramway Database (`tramway.proxy.rlwy.net`)

**❌ INACCESSIBLE**:
- Connection reset / wrong credentials
- You mentioned: "The turntable should be a mirror of this db: tramway.proxy.rlwy.net"
- Unknown if tramway has the customer mapping

---

## Visual Diagram

```
┌──────────────────────────────────────────────────────┐
│ SUPPORT TICKETS                                      │
│ customer_id: "cust_3535104cbde4" (Emily Chen)        │
└──────────────────┬───────────────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────────────┐
│ Support Logic Backend                                │
│ - Fetches ticket data                                │
│ - Calls AI Brain with "cust_3535104cbde4"            │
└──────────────────┬───────────────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────────────┐
│ AI Brain                                             │
│ - Looks up customer in fact_customer_current         │
│ - WHERE customer_id = 'cust_3535104cbde4'            │
│ - Result: 0 rows found ❌                            │
└──────────────────┬───────────────────────────────────┘
                   │
                   ▼
        "Customer not found" error

┌──────────────────────────────────────────────────────┐
│ ACTUAL DATA EXISTS BUT UNREACHABLE                   │
│ fact_customer_current has Emily's data BUT with      │
│ customer_id: "4595327XXXXX" (numeric ID)             │
│                                                      │
│ ❌ NO LINK between cust_3535104cbde4 → 4595327XXXXX │
└──────────────────────────────────────────────────────┘
```

---

## The Fix: Three Options

### Option 1: Create customer_alias Mapping Table ⭐ FASTEST

**What**: Add a table linking support IDs to e-commerce IDs

```sql
CREATE TABLE customer_alias (
    support_customer_id VARCHAR PRIMARY KEY,  -- cust_3535104cbde4
    ecommerce_customer_id BIGINT,              -- 4595327303855
    email VARCHAR UNIQUE,
    created_at TIMESTAMP DEFAULT NOW()
);
```

**How to Populate**:
1. Manually find e-commerce IDs for the 6 support customers
2. Match by name, email, or order history analysis
3. Insert mapping records

**Code Change** (in Support Logic):
```python
async def resolve_customer_id(support_id: str) -> Optional[str]:
    """Convert support ID to e-commerce ID before calling AI Brain."""
    result = await db.execute(
        "SELECT ecommerce_customer_id FROM customer_alias WHERE support_customer_id = :id",
        {"id": support_id}
    )
    return str(result.scalar()) if result.scalar() else None
```

**Pros**:
- ✅ Quick implementation (1-2 hours)
- ✅ No AI Brain code changes needed
- ✅ Works for the 6 support customers immediately

**Cons**:
- ⚠️ Requires finding e-commerce IDs manually
- ⚠️ Needs maintenance as new customers added

---

### Option 2: Use Tramway Database 🔍 INVESTIGATE FIRST

**What**: Connect to tramway database to see if mapping already exists

**Questions**:
1. Does tramway have `customer_alias` or similar table?
2. Does tramway have complete customer data with both ID formats?
3. Should services connect to tramway instead of turntable?

**Next Steps**:
- ❓ Get tramway connection details (host, port, password)
- 🔍 Inspect tramway database schema
- ✅ Use tramway if it has complete mappings

**Pros**:
- ✅ May already have the solution built
- ✅ Could be the "source of truth" database

**Cons**:
- ⏳ Unknown until we can connect
- ⚠️ May require re-architecting database connections

---

### Option 3: Populate customer_metadata for Support Customers ⚠️ PARTIAL FIX

**What**: Create metadata records for the 6 support customers with basic intelligence

```sql
INSERT INTO customer_metadata (customer_id, email, primary_category, ...)
VALUES ('cust_3535104cbde4', 'emily.chen@example.com', 'electronics', ...);
```

**Pros**:
- ✅ Quick database-only fix
- ✅ No code changes

**Cons**:
- ❌ Doesn't access the 27K customers in fact_customer_current
- ❌ Loses rich behavioral intelligence
- ❌ Manual data entry required
- ❌ Static data, not AI-generated

---

## Recommended Action Plan

### IMMEDIATE (Do Now):

1. **Decision**: Choose fix approach
   - If you can provide tramway credentials → Investigate Option 2
   - If not → Proceed with Option 1 (customer_alias table)

2. **For Option 1** (Recommended if tramway unavailable):
   - Create `customer_alias` table in turntable database
   - Manually identify e-commerce customer IDs for the 6 support customers
   - Populate mapping table
   - Update Support Logic to resolve IDs before calling AI Brain
   - Test with Emily Chen

3. **Test AI Features**:
   ```bash
   # After fix, this should return full customer intelligence
   curl "https://quimbi-support-logic-staging.up.railway.app/api/customers/cust_3535104cbde4/intelligence" \
     -H "X-API-Key: e340256ddd65ab5d9643762f62eea44d7dfb95df32685e31"
   ```

### SHORT-TERM (This Week):

1. Validate all AI features work with real customer data
2. Test draft personalization with Emily Chen's profile
3. Verify churn risk and LTV predictions are accurate
4. Populate customer_metadata table (even if using mapping)

### LONG-TERM (Next Sprint):

1. Implement robust customer identity resolution system
2. Handle unmapped customers gracefully (fallback to basic intelligence)
3. Monitor and maintain customer mappings
4. Consider consolidating to single customer ID system

---

## What You'll See After the Fix

### Current State (Broken):
```bash
curl "https://quimbi-support-logic-staging.up.railway.app/api/tickets/ticket_abc123/draft-response"

# Response:
{
  "draft": "Hi Emily, Thank you for contacting us...",
  "personalization_applied": [],
  "error": "Customer intelligence unavailable"
}
```

### After Fix (Working):
```bash
curl "https://quimbi-support-logic-staging.up.railway.app/api/tickets/ticket_abc123/draft-response"

# Response:
{
  "draft": "Hi Emily,\n\nThank you for reaching out. Given your expertise with our electronics line, let me provide the technical details you need...\n\nAs one of our premium customers, I want to ensure this is resolved perfectly. I've also flagged you for early access to our new product launch next week.\n\nBest regards,\nPremium Support Team",

  "personalization_applied": [
    "Used customer name appropriately",
    "Applied VIP treatment (LTV: $5,200)",
    "Adapted for low churn risk (0.15)",
    "Matched tone to 'quality_focused' segment",
    "Referenced technical expertise level",
    "Offered premium perks"
  ],

  "customer_intelligence": {
    "archetype": "premium_loyalist",
    "segments": ["quality_focused", "tech_savvy"],
    "churn_risk": 0.15,
    "lifetime_value": 5200.0,
    "predicted_ltv_12mo": 6800.0
  }
}
```

---

## Files Created for Reference

1. **[CUSTOMER_INTELLIGENCE_DIAGNOSIS.md](CUSTOMER_INTELLIGENCE_DIAGNOSIS.md)**
   - Complete technical analysis
   - Database architecture details
   - All solution options explained

2. **[EMILY_CHEN_CUSTOMER_THUMBPRINT.md](EMILY_CHEN_CUSTOMER_THUMBPRINT.md)**
   - Example of what AI should see
   - Before/after comparison
   - Impact on each AI feature

3. **[FIX_AI_BRAIN_DATABASE.md](FIX_AI_BRAIN_DATABASE.md)**
   - Original diagnosis (before discovering ID mismatch)
   - Superseded by this analysis

---

## Questions for You

1. **Tramway Access**: Can you provide tramway database connection details?
   - Host: tramway.proxy.rlwy.net
   - Port: ?
   - Username: postgres?
   - Password: ?

2. **Preferred Fix**: Which option do you prefer?
   - Option 1: Create customer_alias table (fast, limited scope)
   - Option 2: Use tramway database (unknown, may be complete)
   - Option 3: Populate customer_metadata only (limited intelligence)

3. **E-commerce Platform**: Is the e-commerce data from Shopify?
   - Can help identify how to find customer mappings

4. **Priority**: Should I proceed with Option 1 while investigating tramway?
   - Gets 6 support customers working immediately
   - Can expand later if tramway has more complete data

---

**Next Step**: Waiting for your decision on which fix to implement and tramway database credentials (if available).
