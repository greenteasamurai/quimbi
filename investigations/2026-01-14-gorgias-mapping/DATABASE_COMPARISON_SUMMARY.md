# Database Comparison: TURNTABLE vs SWITCHYARD

**Date**: January 9, 2026

---

## Overview

You have **two databases** with **overlapping but distinct purposes**:

1. **TURNTABLE**: Combined support + e-commerce database (used by Support Logic)
2. **SWITCHYARD**: Pure e-commerce intelligence database (used by AI Brain)

---

## Table-by-Table Comparison

| Table Name | Turntable | Switchyard | Notes |
|------------|-----------|------------|-------|
| **agents** | 2 | ❌ Missing | Support agents (Turntable only) |
| **alembic_version** | 1 | 1 | ✅ Same (database version tracking) |
| **combined_sales** | 1,288,058 | 1,288,058 | ✅ **IDENTICAL** - Same e-commerce data |
| **customer_alias** | 6 | ❌ Missing | **Critical mapping table** (Turntable only) |
| **customer_metadata** | 0 | 0 | ✅ Same (both empty) |
| **customer_profile_history** | 0 | 0 | ✅ Same (both empty) |
| **customers** | 6 | ❌ Missing | Support customers (Turntable only) |
| **dim_archetype_l1** | ❌ Missing | 296 | Archetype definitions (Switchyard only) |
| **dim_archetype_l2** | ❌ Missing | 49,266 | Archetype definitions (Switchyard only) |
| **dim_archetype_l3** | ❌ Missing | 51,612 | Archetype definitions (Switchyard only) |
| **fact_customer_current** | 27,415 | 27,415 | ✅ **IDENTICAL** - Same behavioral data |
| **fact_customer_history** | 0 | 0 | ✅ Same (both empty) |
| **messages** | 11 | ❌ Missing | Support ticket messages (Turntable only) |
| **tickets** | 6 | ❌ Missing | Support tickets (Turntable only) |
| **webhook_events** | 0 | ❌ Missing | Gorgias webhooks (Turntable only) |

---

## Key Findings

### 1. IDENTICAL E-COMMERCE DATA ✅

Both databases have the **exact same** e-commerce data:
- **94,686 unique customers** in `combined_sales`
- **1,288,058 sales transactions**
- **27,415 customers** in `fact_customer_current` (behavioral intelligence)

**Conclusion**: The e-commerce data is mirrored/synced between both databases.

---

### 2. TURNTABLE-ONLY: SUPPORT DATA

**Only Turntable has:**

#### Support Customers (6 records)
| Customer ID | Name | LTV | Orders |
|-------------|------|-----|--------|
| `cust_a50692dfbdc2` | David Kim | $8,900 | 67 |
| `cust_3535104cbde4` | Emily Chen | $5,200 | 32 |
| `cust_9246d6ef3665` | Lisa Martinez | $3,200 | 18 |
| `cust_35cedea6d07b` | John Doe | $2,500 | 15 |
| `cust_bbec3243a4f1` | Sarah Wilson | $1,800 | 12 |
| `cust_9167fc4632aa` | Mike Brown | $450 | 3 |

**Note**: These have demo/static LTV values, NOT the real behavioral data from `fact_customer_current`.

#### Customer Alias Mappings (6 records) ⭐ **CRITICAL**
| Support ID | → | E-commerce ID | Real LTV |
|------------|---|---------------|----------|
| `cust_3535104cbde4` | → | 5971333382399 | $486,871 |
| `cust_a50692dfbdc2` | → | 4595324027055 | $7,783 |
| `cust_9246d6ef3665` | → | 4612248928431 | $3,128 |
| `cust_35cedea6d07b` | → | 4611935305903 | $2,047 |
| `cust_bbec3243a4f1` | → | 6604426182911 | $616 |
| `cust_9167fc4632aa` | → | 7157587181823 | $140 |

**Purpose**: Links support system IDs to real Shopify customer IDs for AI intelligence access.

#### Support Infrastructure
- **6 tickets** with ticket messages
- **2 support agents**
- **Webhook events** table for Gorgias integration

---

### 3. SWITCHYARD-ONLY: ARCHETYPE DEFINITIONS

**Only Switchyard has:**

#### Archetype Dimension Tables
| Table | Records | Purpose |
|-------|---------|---------|
| `dim_archetype_l1` | 296 | Level 1 archetype definitions (high-level) |
| `dim_archetype_l2` | 49,266 | Level 2 archetype definitions (mid-level) |
| `dim_archetype_l3` | 51,612 | Level 3 archetype definitions (granular) |

**Total archetype combinations**: 101,174 possible behavioral classifications

**Purpose**: Lookup tables for decoding archetype IDs from `fact_customer_current` into human-readable behavioral profiles.

Example:
```
fact_customer_current.archetype_l2_id = "arch_880996"
→ dim_archetype_l2 lookup →
   "Premium Seasonal Deal Hunter"
   Traits: [multi_category, deal_hunter, power_buyer, seasonal, ...]
```

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│ TURNTABLE DATABASE                                          │
│ (turntable.proxy.rlwy.net:30126)                            │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ SUPPORT DATA (Unique to Turntable):                        │
│   ✅ customers (6 support customers)                        │
│   ✅ tickets (6 support tickets)                            │
│   ✅ messages (11 ticket messages)                          │
│   ✅ agents (2 support agents)                              │
│   ✅ customer_alias (6 mappings) ⭐ CRITICAL                │
│                                                             │
│ E-COMMERCE DATA (Shared with Switchyard):                  │
│   ✅ combined_sales (1.2M transactions, 94K customers)      │
│   ✅ fact_customer_current (27K behavioral profiles)        │
│                                                             │
│ MISSING:                                                    │
│   ❌ dim_archetype_l1/l2/l3 (archetype definitions)        │
│                                                             │
│ PURPOSE: Combined database for support + e-commerce        │
│ USED BY: Support Logic Backend                             │
└─────────────────────────────────────────────────────────────┘

                            ▲
                            │
                            │ Support Logic reads support data
                            │ and resolves customer IDs via
                            │ customer_alias table
                            │
                            ▼

┌─────────────────────────────────────────────────────────────┐
│ SWITCHYARD DATABASE                                         │
│ (switchyard.proxy.rlwy.net:47164)                           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ E-COMMERCE DATA (Shared with Turntable):                   │
│   ✅ combined_sales (1.2M transactions, 94K customers)      │
│   ✅ fact_customer_current (27K behavioral profiles)        │
│                                                             │
│ ARCHETYPE DEFINITIONS (Unique to Switchyard):              │
│   ✅ dim_archetype_l1 (296 definitions)                     │
│   ✅ dim_archetype_l2 (49,266 definitions)                  │
│   ✅ dim_archetype_l3 (51,612 definitions)                  │
│                                                             │
│ MISSING:                                                    │
│   ❌ customers, tickets, messages (no support data)        │
│   ❌ customer_alias (no support ID mappings)               │
│                                                             │
│ PURPOSE: Pure e-commerce intelligence database              │
│ USED BY: AI Brain Backend                                  │
└─────────────────────────────────────────────────────────────┘

                            ▲
                            │
                            │ AI Brain receives resolved
                            │ e-commerce customer IDs and
                            │ returns intelligence with
                            │ archetype lookups
                            │
```

---

## Data Flow: How Customer Intelligence Works Now

### Before Fix (BROKEN):
```
1. Support Ticket: Emily Chen (cust_3535104cbde4)
2. Support Logic → AI Brain: "Get intelligence for cust_3535104cbde4"
3. AI Brain → Switchyard: SELECT * FROM fact_customer_current WHERE customer_id = 'cust_3535104cbde4'
4. Result: ❌ 0 rows (Switchyard doesn't have support customer IDs)
5. Error: "Customer not found"
```

### After Fix (WORKING):
```
1. Support Ticket: Emily Chen (cust_3535104cbde4)
2. Support Logic → Turntable: SELECT ecommerce_customer_id FROM customer_alias WHERE support_customer_id = 'cust_3535104cbde4'
3. Result: ✅ 5971333382399
4. Support Logic → AI Brain: "Get intelligence for 5971333382399"
5. AI Brain → Switchyard: SELECT * FROM fact_customer_current WHERE customer_id = '5971333382399'
6. Result: ✅ Full behavioral profile (LTV: $486K, 1817 orders, archetype: arch_880996, etc.)
7. AI Brain → Switchyard dim tables: Lookup archetype definitions
8. Result: ✅ "Premium Seasonal Deal Hunter" with full trait descriptions
9. Return to Support Logic: Complete customer intelligence with human-readable archetypes
```

---

## Why Two Databases?

### TURNTABLE (Support Logic)
**Purpose**: Operational database for support ticketing system
**Contains**:
- ✅ Real-time support ticket data
- ✅ Customer records from Gorgias
- ✅ Customer alias mappings (support ↔ e-commerce)
- ✅ Mirrored e-commerce data for context

**Why separate**: Needs support-specific tables (tickets, messages, agents) that AI Brain doesn't need.

### SWITCHYARD (AI Brain)
**Purpose**: Analytics database for customer intelligence
**Contains**:
- ✅ E-commerce transaction data
- ✅ Pre-computed behavioral intelligence (fact tables)
- ✅ Archetype taxonomy (dimension tables)

**Why separate**: Optimized for analytics queries, doesn't need operational support data.

---

## Key Insights

1. **Both databases share the same 94,686 e-commerce customers**
   - Data is mirrored/synced
   - `combined_sales` and `fact_customer_current` are identical

2. **Turntable has support context that Switchyard doesn't need**
   - Support tickets, messages, agents
   - customer_alias mappings (the critical bridge!)

3. **Switchyard has archetype definitions that Turntable doesn't have**
   - 101,174 behavioral archetype combinations
   - Needed for translating archetype IDs to human-readable profiles

4. **The customer_alias table is the linchpin**
   - Only exists in Turntable
   - Maps support IDs → e-commerce IDs
   - Enables Support Logic to "translate" before calling AI Brain

5. **The 6 support customers are test/demo data**
   - Their `customers` table records have static LTV values
   - BUT they're mapped to REAL Shopify customers with rich behavioral data
   - Emily Chen (demo $5,200 LTV) → Real customer (actual $486,871 LTV)

---

## Summary Table

| Aspect | TURNTABLE | SWITCHYARD |
|--------|-----------|------------|
| **Primary Purpose** | Support operations | Customer intelligence |
| **Used By** | Support Logic Backend | AI Brain Backend |
| **Unique Tables** | customers, tickets, messages, agents, customer_alias | dim_archetype_l1/l2/l3 |
| **Shared Tables** | combined_sales, fact_customer_current | combined_sales, fact_customer_current |
| **E-commerce Customers** | 94,686 (same as Switchyard) | 94,686 (same as Turntable) |
| **Support Customers** | 6 (demo/test customers) | 0 (no support data) |
| **Customer Mappings** | 6 (support ↔ e-commerce) | 0 (no mappings) |
| **Archetype Definitions** | 0 (no dimension tables) | 101,174 (full taxonomy) |
| **Database Size** | ~15 tables | ~9 tables |

---

## What This Means for Your System

✅ **Two-database architecture is intentional and functional**
- Each database serves its specific purpose
- Data is appropriately separated by concern

✅ **E-commerce data is successfully mirrored**
- Both databases have identical sales and behavioral data
- No data loss or inconsistency

✅ **Customer intelligence now works via the bridge**
- Support Logic: Has both support data AND customer_alias mappings
- AI Brain: Has behavioral intelligence AND archetype definitions
- customer_alias table: Connects the two systems

✅ **Architecture is scalable**
- Support system can grow independently (more tickets, agents, etc.)
- Intelligence system can grow independently (more archetypes, predictions, etc.)
- They communicate via resolved e-commerce customer IDs

**Result**: Clean separation of concerns with a well-defined integration point! 🎯
