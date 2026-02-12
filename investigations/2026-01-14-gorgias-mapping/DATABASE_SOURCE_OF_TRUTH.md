# Railway Production Database - Source of Truth Data Map

**Database**: `turntable.proxy.rlwy.net:30126/railway`
**Generated**: 2026-01-14
**Purpose**: Complete reference for all production data locations

---

## 🎯 Executive Summary

### Critical Production Data

| Data Type | Location | Count | Customer ID Format |
|-----------|----------|-------|-------------------|
| **Support Tickets** | `support_app.tickets` | **31,506** | Shopify numeric (e.g., `5676109660335`) |
| **Customer Profiles** | `platform.customer_profiles` | **120,979** | Shopify numeric float (e.g., `5676109660335.0`) |
| **Active Archetypes** | `platform.archetype_definitions` | **868** | `arch_*` format |
| **L1 Archetypes** | `platform.dim_archetype_l1` | **296** | `arch_L1_*` format |
| **L2 Archetypes** | `platform.dim_archetype_l2` | **49,266** | `arch_L2_*` format |
| **L3 Archetypes** | `platform.dim_archetype_l3` | **51,612** | `arch_L3_*` format |
| **Ticket Messages** | `support_app.ticket_messages` | **79** | - |
| **Customer Metadata** | `public.fact_customer_current` | **27,415** | Shopify numeric |

**Total Unique Behavioral Archetypes**: **101,042** across all levels

---

## 📊 Schema Breakdown

### 1. `support_app` Schema - Support Ticket System (31,506 tickets)

#### `support_app.tickets` - **PRIMARY TICKET SOURCE** ⭐
**Row Count**: 31,506
**Purpose**: Production support tickets from Gorgias/Zendesk
**Key Columns**:
- `id` (UUID) - Unique ticket identifier
- `ticket_number` (VARCHAR) - Human-readable ticket number
- `customer_id` (BIGINT) - **Shopify customer ID** (e.g., 5676109660335)
- `channel` (VARCHAR) - Communication channel (email, chat, phone)
- `assigned_to` (VARCHAR) - Agent assignment
- `status` (VARCHAR) - Ticket status (open, closed, pending)
- `priority` (VARCHAR) - Priority level
- `subject` (VARCHAR) - Ticket subject line
- `tags` (ARRAY) - Classification tags
- `custom_fields` (JSONB) - Additional metadata
- `created_at` (TIMESTAMP) - Creation timestamp
- `updated_at` (TIMESTAMP) - Last update timestamp
- `closed_at` (TIMESTAMP) - Resolution timestamp

**Sample Record**:
```json
{
  "id": "ef47b01d-93e2-4102-9dc5-96787168d4d9",
  "customer_id": 5676109660335,
  "subject": "Missing item from order",
  "status": "open",
  "channel": "email"
}
```

#### `support_app.ticket_messages`
**Row Count**: 79
**Purpose**: Individual messages within tickets
**Key Columns**:
- `id` (UUID)
- `ticket_id` (UUID) - Foreign key to tickets
- `message_body` (TEXT)
- `sender_type` (VARCHAR) - customer, agent, system
- `created_at` (TIMESTAMP)

#### `support_app.ticket_ai_recommendations`
**Row Count**: 73
**Purpose**: AI-generated ticket recommendations
**Key Columns**:
- `recommendation_id` (UUID)
- `ticket_id` (UUID)
- `recommended_action` (VARCHAR)
- `confidence_score` (NUMERIC)
- `created_at` (TIMESTAMP)

#### `support_app.ticket_notes`
**Row Count**: 0
**Purpose**: Internal agent notes (empty)

---

### 2. `platform` Schema - Customer Intelligence & Archetypes

#### `platform.customer_profiles` - **PRIMARY CUSTOMER SOURCE** ⭐
**Row Count**: 120,979
**Purpose**: Complete customer behavioral profiles with archetype assignments
**Key Columns**:
- `customer_id` (DOUBLE PRECISION) - **Shopify customer ID as float**
- `store_id` (VARCHAR)
- `archetype_id` (VARCHAR) - Current archetype assignment (e.g., `arch_650665`)
- `lifetime_value` (DOUBLE PRECISION) - Customer LTV in dollars
- `total_orders` (INTEGER) - Total order count
- `avg_order_value` (DOUBLE PRECISION) - Average order value
- `days_since_last_purchase` (INTEGER)
- `customer_tenure_days` (INTEGER)
- `churn_risk_score` (DOUBLE PRECISION) - 0.0-1.0 churn probability
- `segment_memberships` (JSONB) - Fuzzy segment memberships across 8 axes
- `dominant_segments` (JSONB) - Primary segment per axis
- `last_updated` (TIMESTAMP)
- `created_at` (TIMESTAMP)

**Sample Record**:
```json
{
  "customer_id": 5676109660335.0,
  "archetype_id": "arch_650665",
  "lifetime_value": 1520.23,
  "total_orders": 18,
  "churn_risk_score": 0.6,
  "dominant_segments": {
    "purchase_value": "mid_tier",
    "return_behavior": "careful_buyer",
    "shopping_cadence": "weekday",
    "category_affinity": "multi_category",
    "price_sensitivity": "deal_hunter",
    "shopping_maturity": "established",
    "purchase_frequency": "regular",
    "repurchase_behavior": "variety_seeker"
  }
}
```

#### `platform.archetype_definitions` - **ACTIVE ARCHETYPE LIBRARY** ⭐
**Row Count**: 868
**Purpose**: Currently deployed behavioral archetypes
**Key Columns**:
- `archetype_id` (VARCHAR) - e.g., `arch_650665`
- `store_id` (VARCHAR)
- `archetype_level` (VARCHAR) - L1, L2, or L3
- `dominant_segments` (JSONB) - Defining behavioral traits
- `member_count` (INTEGER) - Number of customers in this archetype
- `population_percentage` (DOUBLE PRECISION)
- `avg_lifetime_value` (DOUBLE PRECISION)
- `avg_order_frequency` (DOUBLE PRECISION)
- `retention_rate` (DOUBLE PRECISION)
- `churn_rate` (DOUBLE PRECISION)
- `description` (TEXT)
- `behavioral_traits` (ARRAY)
- `recommended_actions` (JSONB)
- `last_calculated` (TIMESTAMP)

#### `platform.dim_archetype_l1` - **Level 1 Archetypes (Broad)**
**Row Count**: 296
**Purpose**: High-level behavioral categories
**Archetype ID Format**: `arch_L1_*`

#### `platform.dim_archetype_l2` - **Level 2 Archetypes (Refined)** ⭐
**Row Count**: 49,266
**Purpose**: Mid-granularity behavioral patterns with membership strengths
**Archetype ID Format**: `arch_L2_*`
**Key Columns**:
- `archetype_id` (VARCHAR)
- `store_id` (VARCHAR)
- `dominant_segments` (JSONB)
- `membership_strengths` (JSONB) - Fuzzy clustering strengths
- `member_count` (INTEGER)
- `avg_lifetime_value` (DOUBLE PRECISION)
- `behavioral_traits` (ARRAY)

#### `platform.dim_archetype_l3` - **Level 3 Archetypes (Hyper-Granular)** ⭐
**Row Count**: 51,612
**Purpose**: Ultra-specific behavioral micro-segments
**Archetype ID Format**: `arch_L3_*`
**Key Columns**:
- `archetype_id` (VARCHAR)
- `store_id` (VARCHAR)
- `dominant_segments` (JSONB)
- `fuzzy_memberships` (JSONB) - Probabilistic segment assignments
- `member_count` (INTEGER)
- `avg_lifetime_value` (DOUBLE PRECISION)
- `behavioral_traits` (ARRAY)

#### `platform.archetype_transitions`
**Row Count**: 0
**Purpose**: Track customer archetype changes over time (empty)

#### `platform.archetype_journey_summary`
**Row Count**: 0
**Purpose**: Summary of customer journeys through archetypes (empty)

#### `platform.customer_profile_snapshots`
**Row Count**: 0
**Purpose**: Historical customer profile snapshots (empty)

---

### 3. `public` Schema - Demo/Legacy Support Backend Data

⚠️ **WARNING**: This schema contains DEMO DATA with synthetic customer IDs that DO NOT match production data.

#### `public.customers` - **DEMO DATA ONLY**
**Row Count**: 6
**Customer ID Format**: Synthetic (`cust_*` format, e.g., `cust_a50692dfbdc2`)
**⚠️ Issue**: These IDs don't exist in `platform.customer_profiles`

#### `public.tickets` - **DEMO DATA ONLY**
**Row Count**: 6
**References**: Uses synthetic customer IDs from `public.customers`

#### `public.messages`
**Row Count**: 11
**Purpose**: Demo ticket messages

#### `public.fact_customer_current` - **ALTERNATIVE CUSTOMER DATA**
**Row Count**: 27,415
**Purpose**: Star schema customer fact table
**Key Columns**:
- `customer_id` (VARCHAR) - Shopify customer ID
- `store_id` (VARCHAR)
- `archetype_l1_id` (VARCHAR)
- `archetype_l2_id` (VARCHAR)
- `archetype_l3_id` (VARCHAR)
- `lifetime_value` (DOUBLE PRECISION)
- `total_orders` (INTEGER)
- `churn_risk_score` (DOUBLE PRECISION)
- `tenant_id` (UUID)

#### Other `public` Tables:
- `customer_alias` (6 rows) - Customer email aliases
- `customer_metadata` (0 rows) - Empty
- `customer_profile_history` (0 rows) - Empty
- `fact_customer_history` (0 rows) - Empty
- `combined_sales` (varies) - Sales data
- `kb_articles` (varies) - Knowledge base articles
- `agents` (varies) - Support agents
- `webhook_events` (varies) - Webhook event log

---

### 4. `analytics` Schema - Business Intelligence

#### `analytics.business_events`
**Row Count**: 10
**Purpose**: Track business events (sales, promotions) for forecasting

#### `analytics.seasonal_patterns`
**Row Count**: 0
**Purpose**: Identified seasonal support patterns (empty)

#### `analytics.product_ticket_correlation`
**Row Count**: 0
**Purpose**: Product quality issues correlation (empty)

#### `analytics.forecast_model_performance`
**Row Count**: 0
**Purpose**: Forecast model accuracy tracking (empty)

#### `analytics.latest_daily_forecasts`
**Row Count**: 0
**Purpose**: Ticket volume forecasts (empty)

#### `analytics.active_surge_events`
**Row Count**: 0
**Purpose**: Current ticket surge detection (empty)

#### `analytics.current_high_ticket_products`
**Row Count**: 0
**Purpose**: Products generating high ticket volumes (empty)

---

### 5. `knowledge_base` Schema - KB Management

**Status**: Not fully explored yet - likely contains KB article data

---

### 6. `shared` Schema - Shared Resources

**Status**: Not fully explored yet

---

## 🔗 Data Relationships & Mapping

### Customer ID Mapping

| System | Table | Customer ID Format | Example |
|--------|-------|-------------------|---------|
| **Support Tickets** | `support_app.tickets` | Shopify BIGINT | `5676109660335` |
| **Customer Profiles** | `platform.customer_profiles` | Shopify FLOAT | `5676109660335.0` |
| **Alternative Fact Table** | `public.fact_customer_current` | Shopify VARCHAR | `"5676109660335"` |
| **Demo Data (INVALID)** | `public.customers` | Synthetic | `cust_a50692dfbdc2` |

**✅ MATCH**: `support_app.tickets.customer_id` = `platform.customer_profiles.customer_id`
**❌ MISMATCH**: `public.customers.id` ≠ any production customer IDs

### Archetype Hierarchy

```
platform.dim_archetype_l1 (296 broad categories)
    ↓
platform.dim_archetype_l2 (49,266 refined patterns)
    ↓
platform.dim_archetype_l3 (51,612 micro-segments)
    ↓
platform.archetype_definitions (868 active/deployed)
    ↓
platform.customer_profiles.archetype_id (assignment)
```

---

## 🎯 Recommended Data Sources for Each Use Case

### For Support Backend API:
- **Tickets**: Use `support_app.tickets` (31,506 real tickets)
- **Customer Intelligence**: Query `platform.customer_profiles` with Shopify customer IDs
- **Archetype Details**: Join to `platform.archetype_definitions`

### For AI Brain Intelligence API:
- **Customer Profiles**: Load from `platform.customer_profiles`
- **Archetype Definitions**: Load from `platform.archetype_definitions`
- **Optional**: Load L2/L3 archetypes from `platform.dim_archetype_l2/l3` for deeper analysis

### For Frontend Demo:
- **Tickets**: Display from `support_app.tickets`
- **Customer Data**: Fetch via Support Backend → AI Brain integration
- **Avoid**: Do not use `public.tickets` or `public.customers` (demo data only)

---

## 🚀 Implementation Priorities

### HIGH PRIORITY
1. **Point Support Backend to `support_app.tickets`** instead of `public.tickets`
2. **Verify customer ID matching** between `support_app.tickets` and `platform.customer_profiles`
3. **Test end-to-end personalized responses** with real Shopify customer IDs

### MEDIUM PRIORITY
1. Explore `knowledge_base` schema for KB integration
2. Populate `analytics` tables for forecasting features
3. Enable archetype transition tracking (`platform.archetype_transitions`)

### LOW PRIORITY
1. Clean up or document purpose of `public` schema demo data
2. Explore `shared` schema contents
3. Review backup schema `platform_backup_20260109_082348`

---

## 📈 Data Volume Summary

| Category | Total Count |
|----------|-------------|
| **Support Tickets** | 31,506 |
| **Customer Profiles** | 120,979 |
| **Unique Archetypes** | 101,042 (all levels) |
| **Active Deployed Archetypes** | 868 |
| **Ticket Messages** | 79 |
| **Business Events** | 10 |

---

## 🔧 Connection Details

**Database Host**: `turntable.proxy.rlwy.net:30126`
**Database Name**: `railway`
**Protocol**: PostgreSQL with asyncpg support
**SSL**: Required (Railway enforces SSL)

**Connection String Format**:
```
postgresql+asyncpg://postgres:PASSWORD@turntable.proxy.rlwy.net:30126/railway
```

---

## 📝 Notes

1. **Customer ID Consistency**: All production systems use Shopify customer IDs (numeric format). The Support Backend demo data in `public` schema uses synthetic IDs and should be avoided.

2. **Archetype System**: The 868 active archetypes in `platform.archetype_definitions` are a curated subset of the full 101K+ archetype taxonomy stored in L1/L2/L3 dimension tables.

3. **Empty Tables**: Many analytics and temporal tracking tables are currently empty, indicating these features are not yet fully operational.

4. **Schema Separation**: The database uses schema-based separation (platform, support_app, analytics, public) for logical organization and multi-tenancy support.

---

**Last Updated**: 2026-01-14
**Maintained By**: Quimbi Engineering Team
**Review Schedule**: Monthly or after major schema changes
