# Data Source Analysis - Holistic View

**Date:** 2026-01-14
**Purpose:** Understand whether tickets and combined_sales are both from Shopify and why they don't match

---

## 🔍 Executive Summary

**BOTH datasets appear to be from Shopify**, but they are from **DIFFERENT Shopify stores** or different customer segments within the same store. Only **5.3% overlap** (749 out of 14,076 ticket customers).

---

## 📊 Dataset Characteristics

### **1. public.combined_sales (Orders/Sales Data)**

| Attribute | Value |
|-----------|-------|
| **Total Orders** | 1,288,058 |
| **Unique Customers** | 94,686 |
| **Date Range** | Jan 26, 2021 → Oct 31, 2025 (1,739 days / 4.8 years) |
| **Data Sync** | Automated (2 syncs: Oct 22, 2025 & Nov 3, 2025) |
| **Customer ID Format** | 13-digit bigint (e.g., `4595327303855`) |
| **Order ID Format** | 13-digit bigint (e.g., `3213557694639`) |
| **Shopify Format** | ✅ YES - Standard Shopify ID format |

**Columns indicate Shopify source:**
- `order_id`, `order_number` (Shopify order structure)
- `sync_timestamp` (automated sync from external source)
- `sku`, `product_id`, `variant_name` (Shopify product fields)
- `fulfillment_status`, `financial_status` (Shopify order states)
- `sales_channel` (Shopify channel tracking)

**Conclusion:** This is **definitely Shopify data** with automated sync pipeline.

---

### **2. support_app.tickets (Support Tickets)**

| Attribute | Value |
|-----------|-------|
| **Total Tickets** | 31,506 |
| **Unique Customers** | 14,076 |
| **Date Range** | Apr 7, 2024 → Jan 12, 2026 (645 days / 1.8 years) |
| **Customer ID Format** | VARCHAR, 9-13 chars (e.g., `497910238`, `5676109660335`) |
| **Channels** | Email (24K), Contact Form (4K), Chat (486), Facebook (2.5K), Instagram (507) |
| **Shopify Format** | ✅ LIKELY - Numeric IDs match Shopify customer format |

**Ticket Channels Breakdown:**
- Email: 24,034 tickets (76.3%)
- Contact form: 4,020 tickets (12.8%)
- Facebook: 2,160 tickets (6.9%)
- Chat: 486 tickets (1.5%)
- Instagram: 507 tickets (1.6%)
- Others: 299 tickets (0.9%)

**Conclusion:** These are **support tickets linked to Shopify customers**, but from a different source than combined_sales.

---

## 🔗 Overlap Analysis

### **Customer ID Match:**
- **Tickets**: 14,076 unique customers
- **Combined_sales**: 94,686 unique customers
- **Overlap**: **749 customers (5.3% of tickets)**

### **What This Means:**

```
Combined_sales (94,686 customers) ←→ Overlap (749) ←→ Tickets (14,076 customers)
     [93,937 exclusive]                       [13,327 exclusive]
```

**Two largely non-overlapping customer bases!**

---

## 🧩 Possible Scenarios

### **Scenario 1: Different Shopify Stores** ⭐ Most Likely

**Evidence:**
- Customer ID ranges barely overlap (5.3% match)
- Both use Shopify format but different customer bases
- Tickets may be from Store A, combined_sales from Store B

**Example:**
- Store A (tickets): Support-heavy store with many service requests
- Store B (combined_sales): Transaction-heavy store with fewer support tickets

---

### **Scenario 2: Different Customer Segments**

**Evidence:**
- Tickets span Apr 2024 - Jan 2026 (recent, 1.8 years)
- Combined_sales span Jan 2021 - Oct 2025 (historical, 4.8 years)
- 749 overlapping customers might be recent customers who:
  - Made purchases (in combined_sales)
  - AND created support tickets (in tickets)

**Theory:**
- Combined_sales = ALL historical customers
- Tickets = ONLY customers who needed support
- Most customers (93,937) buy but never need support
- Most ticket customers (13,327) haven't made purchases yet OR are from before 2021

---

### **Scenario 3: Incomplete Data Sync**

**Evidence:**
- Combined_sales has `sync_timestamp` with only 2 syncs (Oct & Nov 2025)
- This is recent - data may be incomplete
- Missing customers could be:
  - Before sync started
  - From different Shopify instance
  - Not yet synced

---

## 🎯 The Intelligence System Impact

### **Current State:**

```
fact_customer_current (27,415 customers)
    ↓ derived from
combined_sales (94,686 customers)
    ↓ only 5.3% match
support_app.tickets (14,076 customers)
```

**Problem:** AI Brain has intelligence for only **749 ticket customers** (5.3%), leaving **13,327 ticket customers** (94.7%) without personalized AI support.

---

## ✅ Production-Ready Solution

### **Option 1: Supplement fact_customer_current** (Recommended)

**Action Plan:**
1. Extract 13,327 missing customer IDs from tickets
2. Query Shopify API for their purchase history
3. Add them to `public.combined_sales` (expand to ~108K customers)
4. Regenerate `fact_customer_current` from expanded combined_sales
5. Rebuild `platform.customer_profiles` with full dataset
6. AI Brain coverage: 5.3% → 100%

**Pros:**
- Maintains existing data
- Adds missing customers
- Achieves 100% ticket coverage

**Cons:**
- Requires Shopify API access
- One-time data migration effort

---

### **Option 2: Identify True Data Source**

**Investigation Needed:**
1. Find which Shopify store `support_app.tickets` came from
2. Determine if combined_sales is from a different store
3. Align both datasets to the same Shopify store
4. Ensure daily cron sync is working for both

**Pros:**
- Fixes root cause
- Ensures ongoing alignment

**Cons:**
- Requires access to data pipeline configuration
- May not be feasible if stores are truly different

---

## 📋 Key Questions to Answer

1. **Which Shopify store does `support_app.tickets` come from?**
   - Check Shopify admin API credentials
   - Verify store URL/domain
   - Confirm customer IDs match that store

2. **Which Shopify store does `combined_sales` come from?**
   - Check sync pipeline configuration
   - Verify API credentials
   - Confirm order data source

3. **Are they supposed to be the same store?**
   - If YES → Fix sync to include all customers
   - If NO → Need to merge data from both stores

4. **Where is the daily cron job?**
   - User mentioned "db should have cron jobs to pull from ecommerce platform daily"
   - Current sync_timestamp shows only 2 syncs in Oct/Nov 2025
   - Is this running? Where is it configured?

---

## 🚀 Recommended Next Steps

### **Immediate (for production readiness):**

1. **Extract Missing Customer IDs**
   ```sql
   SELECT DISTINCT t.customer_id
   FROM support_app.tickets t
   WHERE NOT EXISTS (
       SELECT 1 FROM public.combined_sales cs
       WHERE cs.customer_id::text = t.customer_id
   )
   ```
   Result: 13,327 customer IDs

2. **Query Shopify API**
   - For each of the 13,327 IDs
   - Get: orders, LTV, purchase history
   - Populate combined_sales

3. **Regenerate Intelligence Tables**
   - Rebuild `fact_customer_current` from expanded combined_sales
   - Rebuild `platform.customer_profiles`
   - AI Brain reloads with 100% coverage

### **Long-term (for data integrity):**

1. **Audit Data Pipeline**
   - Find the cron job configuration
   - Ensure it syncs ALL customers, not just a subset
   - Verify it runs daily as intended

2. **Add Monitoring**
   - Alert when ticket customer IDs don't exist in combined_sales
   - Track data freshness
   - Monitor sync job success/failure

3. **Document Data Sources**
   - Which Shopify stores feed which tables
   - API credentials and access
   - Sync schedule and methodology

---

## 📌 Summary

**Answer: YES, both are from Shopify, but NOT the same source.**

- `combined_sales`: Shopify store with 94K+ customers, 1.2M+ orders
- `tickets`: Shopify-linked customers, but 95% don't appear in combined_sales

**To make production-ready:** Need to populate intelligence data for the missing 13,327 ticket customers by querying Shopify and expanding the dataset.
