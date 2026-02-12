# Database Schema Documentation

**Last Updated**: 2026-01-29
**Database**: PostgreSQL 15
**Platform**: Railway

---

## Table of Contents

1. [Overview](#overview)
2. [Database Architecture](#database-architecture)
3. [Schema Design](#schema-design)
4. [Core Tables](#core-tables)
5. [Indexes and Performance](#indexes-and-performance)
6. [Migrations](#migrations)
7. [Data Flow](#data-flow)

---

## Overview

The Q 1.0 platform uses a **shared PostgreSQL database** hosted on Railway (database name: `turntable`). This database serves all three services in the platform:

- **quimbi-AI-brain**: Reads customer/transaction data, writes archetypes
- **quimbi-support-logic**: Manages tickets, agents, assignments
- **quimbi-support-frontend**: Reads data via support-logic API

**Design Pattern**: Star schema for analytics + normalized schema for operational data

---

## Database Architecture

### Connection Details

```
Host: turntable.proxy.rlwy.net
Port: 30126 (proxy port, varies by environment)
Database: railway
SSL Mode: require
Max Connections: 100
```

### Service Access Patterns

```
┌────────────────────────────┐
│  quimbi-AI-brain           │
│  Read: combined_sales,     │
│        customer profiles   │
│  Write: archetypes,        │
│         segments           │
└──────────┬─────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│  PostgreSQL (turntable)            │
│  • Analytics schema (platform.*)   │
│  • Operational schema (public.*)   │
└──────────▲─────────────────────────┘
           │
           │
┌──────────┴─────────────────┐
│  quimbi-support-logic      │
│  Read/Write: tickets,      │
│              agents,       │
│              messages      │
│  Read: archetypes (enrich) │
└────────────────────────────┘
```

---

## Schema Design

### Analytics Schema (platform.*)

**Purpose**: Customer intelligence and behavioral segmentation

**Design Pattern**: Star schema optimized for analytical queries

**Key Tables**:
- `platform.dim_archetype_l1/l2/l3` - Dimension tables (behavioral cohorts)
- `platform.customer_archetypes` - Customer-to-archetype assignments
- `combined_sales` (public) - Fact table (transactions)

### Operational Schema (public.*)

**Purpose**: Support operations and ticketing

**Design Pattern**: Normalized relational schema

**Key Tables**:
- `customers` - Customer contact information
- `tickets` - Support tickets
- `messages` - Ticket conversations
- `agents` - Support team members
- `ticket_assignments` - Ticket routing

---

## Core Tables

### Analytics Tables

#### combined_sales (Fact Table)

**Purpose**: Raw transaction history from Shopify

```sql
CREATE TABLE combined_sales (
    order_id VARCHAR(255) PRIMARY KEY,
    customer_id VARCHAR(255) NOT NULL,
    order_date TIMESTAMP NOT NULL,
    total_price NUMERIC(10, 2) NOT NULL,
    discount_amount NUMERIC(10, 2) DEFAULT 0,
    product_category VARCHAR(255),
    product_type VARCHAR(255),
    quantity INTEGER,
    store_id VARCHAR(255) NOT NULL DEFAULT 'linda_quilting',
    tenant_id UUID,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_combined_sales_customer ON combined_sales(customer_id);
CREATE INDEX idx_combined_sales_date ON combined_sales(order_date);
CREATE INDEX idx_combined_sales_store ON combined_sales(store_id);
```

**Metrics**:
- Rows: ~1.2M transactions
- Avg row size: ~200 bytes
- Update frequency: Daily sync from Shopify

#### platform.dim_archetype_l1 (Dimension Table)

**Purpose**: L1 archetypes (dominant segment per axis)

```sql
CREATE SCHEMA IF NOT EXISTS platform;

CREATE TABLE platform.dim_archetype_l1 (
    archetype_id VARCHAR(50) PRIMARY KEY,
    store_id VARCHAR(255) NOT NULL DEFAULT 'linda_quilting',
    dominant_segments JSONB NOT NULL,      -- {axis: segment_name}
    description TEXT,
    behavioral_traits TEXT[],              -- Array of axis:segment strings
    member_count INTEGER NOT NULL,
    population_percentage DOUBLE PRECISION NOT NULL,
    avg_lifetime_value DOUBLE PRECISION,
    avg_order_frequency DOUBLE PRECISION,
    last_calculated TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    tenant_id UUID
);

CREATE INDEX idx_archetype_l1_store ON platform.dim_archetype_l1(store_id);
CREATE INDEX idx_archetype_l1_traits ON platform.dim_archetype_l1 USING GIN(behavioral_traits);
```

**Metrics**:
- Rows: ~296 unique archetypes
- Avg row size: ~500 bytes
- Update frequency: Weekly regeneration

**Example Row**:
```json
{
  "archetype_id": "arch_l1_a1b2c3",
  "dominant_segments": {
    "purchase_frequency": "high_frequency_loyalists",
    "purchase_value": "premium_spenders",
    "loyalty_trajectory": "stable"
  },
  "behavioral_traits": [
    "purchase_frequency:high_frequency_loyalists",
    "purchase_value:premium_spenders",
    "loyalty_trajectory:stable"
  ],
  "member_count": 320,
  "population_percentage": 0.34
}
```

#### platform.dim_archetype_l2 (Dimension Table)

**Purpose**: L2 archetypes (filtered fuzzy memberships ≥10%)

```sql
CREATE TABLE platform.dim_archetype_l2 (
    archetype_id VARCHAR(50) PRIMARY KEY,
    store_id VARCHAR(255) NOT NULL DEFAULT 'linda_quilting',
    dominant_segments JSONB NOT NULL,
    membership_strengths JSONB NOT NULL,    -- {axis: {segment: score}}
    description TEXT,
    behavioral_traits TEXT[],
    member_count INTEGER NOT NULL,
    population_percentage DOUBLE PRECISION NOT NULL,
    avg_lifetime_value DOUBLE PRECISION,
    avg_order_frequency DOUBLE PRECISION,
    last_calculated TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    tenant_id UUID
);

CREATE INDEX idx_archetype_l2_store ON platform.dim_archetype_l2(store_id);
```

**Metrics**:
- Rows: ~49,266 unique archetypes
- Avg row size: ~800 bytes
- Update frequency: Weekly regeneration

**Example Row**:
```json
{
  "membership_strengths": {
    "purchase_frequency": {
      "high_frequency_loyalists": 0.786,
      "occasional_buyers": 0.175
    },
    "purchase_value": {
      "premium_spenders": 0.650,
      "medium_value": 0.350
    }
  }
}
```

#### platform.dim_archetype_l3 (Dimension Table)

**Purpose**: L3 archetypes (complete fuzzy membership vectors)

```sql
CREATE TABLE platform.dim_archetype_l3 (
    archetype_id VARCHAR(50) PRIMARY KEY,
    store_id VARCHAR(255) NOT NULL DEFAULT 'linda_quilting',
    fuzzy_memberships JSONB NOT NULL,       -- Complete fuzzy vector
    dominant_segments JSONB NOT NULL,
    description TEXT,
    behavioral_traits TEXT[],
    member_count INTEGER NOT NULL,
    population_percentage DOUBLE PRECISION NOT NULL,
    avg_lifetime_value DOUBLE PRECISION,
    avg_order_frequency DOUBLE PRECISION,
    last_calculated TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    tenant_id UUID
);

CREATE INDEX idx_archetype_l3_store ON platform.dim_archetype_l3(store_id);
```

**Metrics**:
- Rows: ~51,612 unique archetypes
- Avg row size: ~1.2 KB
- Update frequency: Weekly regeneration

#### platform.customer_archetypes (Assignment Table)

**Purpose**: Master table linking customers to their L1/L2/L3 archetypes

```sql
CREATE TABLE platform.customer_archetypes (
    customer_id VARCHAR(255) PRIMARY KEY,
    store_id VARCHAR(255) NOT NULL DEFAULT 'linda_quilting',
    archetype_l1_id VARCHAR(50) NOT NULL,
    archetype_l2_id VARCHAR(50) NOT NULL,
    archetype_l3_id VARCHAR(50) NOT NULL,
    assigned_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    tenant_id UUID,

    CONSTRAINT fk_customer_archetype_l1
        FOREIGN KEY (archetype_l1_id)
        REFERENCES platform.dim_archetype_l1(archetype_id),
    CONSTRAINT fk_customer_archetype_l2
        FOREIGN KEY (archetype_l2_id)
        REFERENCES platform.dim_archetype_l2(archetype_id),
    CONSTRAINT fk_customer_archetype_l3
        FOREIGN KEY (archetype_l3_id)
        REFERENCES platform.dim_archetype_l3(archetype_id)
);

CREATE INDEX idx_customer_archetypes_l1 ON platform.customer_archetypes(archetype_l1_id);
CREATE INDEX idx_customer_archetypes_l2 ON platform.customer_archetypes(archetype_l2_id);
CREATE INDEX idx_customer_archetypes_l3 ON platform.customer_archetypes(archetype_l3_id);
CREATE INDEX idx_customer_archetypes_store ON platform.customer_archetypes(store_id);
```

**Metrics**:
- Rows: 94,686 customers
- Avg row size: ~150 bytes
- Update frequency: Weekly regeneration

---

### Operational Tables

#### customers

**Purpose**: Customer contact information and support metadata

```sql
CREATE TABLE customers (
    id VARCHAR(255) PRIMARY KEY,            -- Gorgias customer ID (cust_XXXX)
    email VARCHAR(255) UNIQUE,
    name VARCHAR(255),
    phone VARCHAR(50),
    timezone VARCHAR(100) DEFAULT 'America/Los_Angeles',
    language VARCHAR(10) DEFAULT 'en',
    shopify_customer_id BIGINT,             -- Link to e-commerce ID
    lifetime_value NUMERIC(10, 2),          -- Cached from AI Brain
    churn_risk_score DOUBLE PRECISION,      -- Cached from AI Brain
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_customers_email ON customers(email);
CREATE INDEX idx_customers_shopify ON customers(shopify_customer_id);
```

**Metrics**:
- Rows: ~6 (test customers)
- Growth: +50-100/month (production)

#### tickets

**Purpose**: Support ticket lifecycle management

```sql
CREATE TABLE tickets (
    id VARCHAR(255) PRIMARY KEY,            -- Ticket ID (T-XXXX or Gorgias ID)
    customer_id VARCHAR(255) NOT NULL,
    subject VARCHAR(500) NOT NULL,
    description TEXT,
    status VARCHAR(50) NOT NULL,            -- open, pending, solved, closed
    priority VARCHAR(50) DEFAULT 'normal',  -- low, normal, high, urgent
    channel VARCHAR(50),                    -- email, chat, phone, sms
    via VARCHAR(50),                        -- email, sms, voice, chat, api
    tags TEXT[],
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    closed_at TIMESTAMP,

    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

CREATE INDEX idx_tickets_customer ON tickets(customer_id);
CREATE INDEX idx_tickets_status ON tickets(status);
CREATE INDEX idx_tickets_priority ON tickets(priority);
CREATE INDEX idx_tickets_created ON tickets(created_at DESC);
CREATE INDEX idx_tickets_tags ON tickets USING GIN(tags);
```

**Metrics**:
- Rows: ~4 (test tickets)
- Growth: +500-1000/month (production estimate)

#### messages

**Purpose**: Ticket conversation history

```sql
CREATE TABLE messages (
    id SERIAL PRIMARY KEY,
    ticket_id VARCHAR(255) NOT NULL,
    sender_type VARCHAR(50) NOT NULL,       -- customer, agent
    sender_id VARCHAR(255),                 -- Agent ID if sender_type=agent
    content TEXT NOT NULL,
    from_agent BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),

    FOREIGN KEY (ticket_id) REFERENCES tickets(id)
);

CREATE INDEX idx_messages_ticket ON messages(ticket_id);
CREATE INDEX idx_messages_created ON messages(created_at DESC);
```

#### agents

**Purpose**: Support team members

```sql
CREATE TABLE agents (
    id VARCHAR(255) PRIMARY KEY,            -- Agent ID (agent_XXXX)
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    role VARCHAR(100) DEFAULT 'agent',      -- admin, supervisor, agent
    department VARCHAR(100),                -- billing, technical, general
    status VARCHAR(50) DEFAULT 'offline',   -- online, busy, offline
    specializations TEXT[],                 -- VIP, technical, billing
    created_at TIMESTAMP DEFAULT NOW(),
    last_active_at TIMESTAMP
);

CREATE INDEX idx_agents_status ON agents(status);
CREATE INDEX idx_agents_department ON agents(department);
```

#### ticket_assignments

**Purpose**: Ticket-to-agent routing

```sql
CREATE TABLE ticket_assignments (
    id SERIAL PRIMARY KEY,
    ticket_id VARCHAR(255) NOT NULL,
    agent_id VARCHAR(255) NOT NULL,
    assigned_at TIMESTAMP DEFAULT NOW(),
    reason VARCHAR(100),                    -- auto, manual, transfer
    workload_at_assignment INTEGER,

    FOREIGN KEY (ticket_id) REFERENCES tickets(id),
    FOREIGN KEY (agent_id) REFERENCES agents(id)
);

CREATE INDEX idx_assignments_ticket ON ticket_assignments(ticket_id);
CREATE INDEX idx_assignments_agent ON ticket_assignments(agent_id);
CREATE INDEX idx_assignments_assigned_at ON ticket_assignments(assigned_at DESC);
```

#### sla_tracking

**Purpose**: SLA monitoring and breach detection

```sql
CREATE TABLE sla_tracking (
    id SERIAL PRIMARY KEY,
    ticket_id VARCHAR(255) UNIQUE NOT NULL,
    response_due_at TIMESTAMP NOT NULL,
    response_completed_at TIMESTAMP,
    resolution_due_at TIMESTAMP NOT NULL,
    resolution_completed_at TIMESTAMP,
    paused_at TIMESTAMP,                    -- Pause for pending_customer
    pause_duration_seconds INTEGER DEFAULT 0,
    status VARCHAR(50) DEFAULT 'active',    -- active, paused, breached, met
    created_at TIMESTAMP DEFAULT NOW(),

    FOREIGN KEY (ticket_id) REFERENCES tickets(id)
);

CREATE INDEX idx_sla_response_due ON sla_tracking(response_due_at);
CREATE INDEX idx_sla_resolution_due ON sla_tracking(resolution_due_at);
CREATE INDEX idx_sla_status ON sla_tracking(status);
```

---

## Indexes and Performance

### Performance Optimization Strategy

**Analytics Queries** (AI Brain):
- `customer_id` indexed on all fact/dimension tables
- `order_date` indexed for time-series queries
- `store_id` indexed for multi-tenant filtering
- GIN indexes on JSONB columns for segment filtering

**Operational Queries** (Support Logic):
- `ticket_id` indexed on all ticket-related tables
- `customer_id` indexed for customer history lookups
- `status` and `priority` indexed for queue filtering
- Composite indexes on (agent_id, status) for workload queries

### Query Performance Targets

| Query Type | Target | Actual |
|-----------|--------|--------|
| Customer lookup | <50ms | ~20ms |
| Ticket list (paginated) | <100ms | ~60ms |
| Archetype enrichment | <200ms | ~150ms |
| Complex aggregation | <500ms | ~400ms |

### Database Connection Pooling

```python
# AI Brain (asyncpg)
pool = await asyncpg.create_pool(
    dsn=DATABASE_URL,
    min_size=5,
    max_size=30,
    max_inactive_connection_lifetime=300
)

# Support Logic (SQLAlchemy)
engine = create_async_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True
)
```

---

## Migrations

### AI Brain (Manual SQL)

**Process**:
1. Write SQL migration script
2. Test on staging database
3. Apply to production during maintenance
4. Verify with health check

**Example Migration**:
```sql
-- migrations/2026-01-29_add_tenant_id.sql
BEGIN;

ALTER TABLE combined_sales
ADD COLUMN tenant_id UUID;

CREATE INDEX idx_combined_sales_tenant
ON combined_sales(tenant_id);

COMMIT;
```

### Support Logic (Alembic)

**Process**:
```bash
# Create migration
alembic revision -m "add_sla_tracking_table"

# Apply migration
alembic upgrade head

# Rollback if needed
alembic downgrade -1
```

**Migration File Example**:
```python
# alembic/versions/xxx_add_sla_tracking.py
def upgrade():
    op.create_table(
        'sla_tracking',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('ticket_id', sa.String(255), nullable=False),
        # ... rest of schema
    )
    op.create_index('idx_sla_ticket', 'sla_tracking', ['ticket_id'])

def downgrade():
    op.drop_table('sla_tracking')
```

---

## Data Flow

### Daily Sync (Shopify → combined_sales)

```
1. Cron Job (GitHub Actions)
   │
   ▼
2. Fetch new orders from Shopify API
   │
   ▼
3. Transform to combined_sales schema
   │
   ▼
4. INSERT INTO combined_sales (conflict: skip)
   │
   ▼
5. Log sync results (orders added, skipped)
```

**Frequency**: Daily at 2 AM UTC
**Duration**: ~10-15 minutes
**Volume**: ~100-500 new orders/day

### Weekly Clustering (Customer → Archetypes)

```
1. scripts/generate_l1_l2_l3_archetypes.py
   │
   ├─> Extract features from combined_sales
   ├─> Cluster on N behavioral axes
   ├─> Generate L1/L2/L3 archetypes
   └─> Write JSON file
   │
2. scripts/create_platform_dimension_tables.py
   │
   ├─> DROP platform.dim_archetype_l1/l2/l3
   ├─> CREATE platform.dim_archetype_l1/l2/l3
   └─> INSERT archetype definitions
   │
3. scripts/create_customer_archetype_table.py
   │
   ├─> DROP platform.customer_archetypes
   ├─> CREATE platform.customer_archetypes
   └─> INSERT customer assignments
```

**Frequency**: Weekly (Sunday 3 AM UTC)
**Duration**: ~20-25 minutes
**Output**: 94K+ customer assignments

### Real-Time Ticket Flow (Gorgias → Support Logic)

```
1. Ticket created in Gorgias
   │
2. Webhook → POST /api/gorgias/webhook
   │
3. Support Logic:
   ├─> INSERT INTO tickets
   ├─> INSERT INTO messages
   ├─> INSERT INTO sla_tracking
   ├─> Call AI Brain for customer DNA
   └─> Auto-assign to agent
   │
4. Frontend receives WebSocket event
```

---

## Backup and Recovery

### Railway Automatic Backups

- **Frequency**: Daily snapshots
- **Retention**: 7 days
- **Restore**: Via Railway UI

### Manual Backup

```bash
# Export database
pg_dump $DATABASE_URL > backup_$(date +%Y%m%d).sql

# Restore database
psql $DATABASE_URL < backup_20260129.sql
```

---

## Related Documentation

- [Architecture Overview](../FOR_ENGINEERING/ARCHITECTURE.md)
- [Scaling Playbook](SCALING_PLAYBOOK.md)
- [Monitoring Setup](MONITORING_SETUP.md)

---

**Last Updated**: 2026-01-29
**Maintained By**: Infrastructure Team
