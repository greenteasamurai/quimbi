# Data Mismatch Analysis - Shopify Customer IDs

**Date:** 2026-01-14
**Issue:** Only 15 out of 14,076 ticket customers (0.1%) have matching AI intelligence profiles

---

## 🔍 Executive Summary

The support tickets (`support_app.tickets`) and customer intelligence data (`platform.customer_profiles`) are from **DIFFERENT Shopify stores or time periods**. Only 0.1% of ticket customers have AI intelligence profiles, severely limiting personalization capabilities.

---

## 📊 Data Source Inventory

| Source | Schema | Rows | Customer ID Range | Purpose |
|--------|--------|------|-------------------|---------|
| **Tickets** | `support_app.tickets` | 31,506 | 497M - 8.19T | Support ticket data |
| **Customer Intelligence** | `platform.customer_profiles` | 120,979 | 4.59T - 8.36T | AI behavioral profiles |
| **Raw Customer Data** | `public.fact_customer_current` | 27,415 | 4.59T - 8.36T | Shopify customer facts |

---

## 🎯 Key Findings

### 1. **Perfect Match Between Intelligence Sources**
- `fact_customer_current` ↔ `customer_profiles`: **100% match** (27,415 customers)
- These two tables are perfectly synchronized
- AI Brain is correctly loading from `customer_profiles`

### 2. **Massive Mismatch with Tickets**
- `tickets` ↔ `customer_profiles`: **0.1% match** (15 customers)
- `tickets` ↔ `fact_customer_current`: **0.1% match** (15 customers)
- 99.9% of ticket customers have no AI intelligence data

### 3. **Customer ID Range Analysis**

**Tickets:**
- Min ID: `497,910,238` (498 million range - **OLDER IDs**)
- Max ID: `8,194,252,144,895` (8.19 trillion range)
- Unique customers: 14,076

**Customer Intelligence (both tables):**
- Min ID: `4,595,297,157,295` (4.59 trillion range - **NEWER IDs**)
- Max ID: `8,364,338,872,575` (8.36 trillion range)
- Unique customers: 27,415

**Analysis:** Ticket customer IDs start at **498 million**, while customer intelligence IDs start at **4.59 trillion**. This 9,200x difference strongly suggests:
- Different Shopify stores, OR
- Tickets from a much earlier time period when Shopify used lower ID ranges

---

## 🔢 The 15 Matching Customers

These are the ONLY customers that exist in both datasets:

```
4612158881967    6345476407551    7257148784895
4612386521263    6554815201535    7377605296383
5648753623215    7234470772991    7845246140671
5676109660335    7251880935679    7876767088895
6121331785983    8194252144895
6231791829247
```

**Notable:** These IDs are all in the **upper range** of ticket customer IDs, where they overlap with the intelligence dataset.

---

## ✅ Verified Working Example

**Ticket ID:** `ef47b01d-93e2-4102-9dc5-96787168d4d9`
**Customer ID:** `5676109660335`
**Subject:** "Missing item from order"

**AI Intelligence Retrieved:**
```json
{
  "customer_dna": {
    "purchase_value": "mid_tier",
    "return_behavior": "careful_buyer",
    "shopping_cadence": "weekday",
    "category_affinity": "multi_category",
    "price_sensitivity": "deal_hunter",
    "shopping_maturity": "established",
    "purchase_frequency": "regular",
    "repurchase_behavior": "variety_seeker"
  },
  "churn_risk": 0.6,
  "churn_risk_level": "high",
  "lifetime_value": 1520.23
}
```

**Status:** ✅ Full end-to-end flow working for matching customers!

---

## 🚨 Root Cause

### **Most Likely Scenario: Different Shopify Stores**

The data appears to come from different sources:

1. **Tickets (`support_app.tickets`):**
   - Possibly from production Shopify store or earlier demo store
   - Customer IDs span 498M - 8.19T (wide range, including old IDs)
   - Contains 31,506 real support tickets
   - Date range: 2024-04-07 to 2026-01-12

2. **Customer Intelligence (`platform.customer_profiles`):**
   - Loaded from `public.fact_customer_current` (100% match)
   - Customer IDs span 4.59T - 8.36T (newer ID range only)
   - Contains 120,979 customer profiles with AI behavioral data
   - Likely from a different Shopify store or more recent data snapshot

### **Evidence:**
- ❌ No "shopify" schema exists (expected for raw Shopify data)
- ❌ No evidence of daily cron job syncing data
- ✅ `fact_customer_current` exists with 27,415 rows (smaller subset)
- ✅ Perfect sync between `fact_customer_current` and `customer_profiles`
- ❌ Minimal overlap with production tickets

---

## 💡 Recommended Solutions

### **Option 1: Load Customer Intelligence from Current Tickets** (Recommended)
Query the Shopify API for the 14,076 unique ticket customer IDs and build intelligence profiles for them.

**Pros:**
- Matches actual support ticket customers
- Provides intelligence for 99.9% more tickets

**Cons:**
- Requires Shopify API access
- May hit rate limits
- One-time data load required

### **Option 2: Demo with the 15 Working Customers**
Filter the frontend to only show tickets with matching customer IDs for demo purposes.

**Pros:**
- Works immediately with no changes
- Shows full AI intelligence capabilities

**Cons:**
- Only 15 tickets available
- Not representative of production scale

### **Option 3: Investigate Data Source**
Determine which Shopify store the customer intelligence data came from and sync tickets from that store.

**Pros:**
- May reveal the correct data source
- Could enable full integration

**Cons:**
- Requires access to data pipeline configuration
- May not be feasible if stores are different

---

## 📋 Next Steps

1. **Immediate:** Document this issue in NEXT_STEPS.md
2. **Short-term:** Use the 15 working customers for demo/testing
3. **Long-term:** Implement Shopify API fallback to fetch customer data for unmatched IDs
4. **Investigation:** Determine the source of both datasets and align them

---

## 🎯 Impact Assessment

| Component | Status | Impact |
|-----------|--------|--------|
| **Ticket Retrieval** | ✅ Working | 444 open tickets displayed |
| **AI Intelligence Lookup** | ⚠️ Limited | Only works for 0.1% of customers |
| **Draft Response Generation** | ⚠️ Degraded | Falls back to generic templates for 99.9% |
| **Customer DNA** | ⚠️ Limited | Rich data available for 15 customers only |
| **Churn Risk Scoring** | ⚠️ Limited | Accurate for 15 customers, defaults for others |
| **LTV Calculation** | ⚠️ Limited | Real LTV for 15 customers, $0 for others |

---

## 📚 Related Documents

- [DATABASE_SOURCE_OF_TRUTH.md](./DATABASE_SOURCE_OF_TRUTH.md) - Complete database schema
- [IMPLEMENTATION_STATUS.md](./quimbi-support-backend/IMPLEMENTATION_STATUS.md) - Migration status
