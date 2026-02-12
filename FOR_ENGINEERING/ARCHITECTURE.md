# Q 1.0 Platform Architecture

**Version**: 2.0
**Last Updated**: 2026-01-29
**Status**: AI Brain Production Ready, Support Services Under Development

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [System Overview](#system-overview)
3. [Component Architecture](#component-architecture)
4. [Data Architecture](#data-architecture)
5. [Integration Architecture](#integration-architecture)
6. [API Architecture](#api-architecture)
7. [Deployment Architecture](#deployment-architecture)
8. [Technology Stack](#technology-stack)

---

## Executive Summary

The Q 1.0 Platform is a modular AI-powered customer intelligence system consisting of three independent services:

- **quimbi-AI-brain**: ML/AI engine for behavioral segmentation and prediction
- **quimbi-support-logic**: Operational CRM for customer support workflows
- **quimbi-support-frontend**: React-based UI for support agents

**Key Characteristics**:
- **Architecture Pattern**: Modular microservices with shared database
- **Deployment Model**: Railway PaaS (independent services)
- **Data Scale**: 1.2M+ transactions, 94K+ customers, dynamic behavioral axes
- **Integration Model**: REST APIs + webhooks
- **AI Stack**: Anthropic Claude (Haiku/Sonnet) for NL routing and response generation

---

## System Overview

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     External Integrations                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │ Gorgias  │  │  Slack   │  │ Shopify  │  │Cron Jobs │       │
│  │ Webhooks │  │   Bot    │  │   API    │  │ (GitHub) │       │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘       │
└───────┼─────────────┼─────────────┼─────────────┼──────────────┘
        │             │             │             │
        ▼             ▼             ▼             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Application Layer (Railway)                    │
│                                                                   │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐  │
│  │ quimbi-AI-brain  │  │ quimbi-support-  │  │ quimbi-      │  │
│  │                  │  │ logic            │  │ support-     │  │
│  │ ML/AI Engine     │◄─┤                  │◄─┤ frontend     │  │
│  │ • Clustering     │  │ Operational CRM  │  │              │  │
│  │ • Archetypes     │  │ • Tickets        │  │ React UI     │  │
│  │ • Predictions    │  │ • Agents         │  │ • Agent      │  │
│  │ • Analytics      │  │ • Assignments    │  │   Dashboard  │  │
│  └────────┬─────────┘  └────────┬─────────┘  └──────────────┘  │
└───────────┼─────────────────────┼─────────────────────────────┘
            │                     │
            └──────────┬──────────┘
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Shared Data Layer                             │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  PostgreSQL (Railway "turntable")                          │ │
│  │  • combined_sales (1.2M transactions)                      │ │
│  │  • platform.dim_archetype_l1/l2/l3 (behavioral cohorts)   │ │
│  │  • platform.customer_archetypes (94K+ assignments)         │ │
│  │  • tickets, agents, assignments (operational data)         │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│                   External AI Services                           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Anthropic Claude API                                     │  │
│  │  • Natural Language Understanding                         │  │
│  │  • Response Generation                                    │  │
│  │  • Segment Naming                                         │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Component Architecture

### 1. quimbi-AI-brain (ML/AI Engine)

**Purpose**: Stateless intelligence layer providing behavioral analytics and predictions

**Core Capabilities**:
- Hierarchical customer archetypes (L1/L2/L3)
- Multi-axis behavioral clustering (N axes, dynamically configured)
- Real-time customer profiling
- Churn prediction and LTV forecasting
- Anomaly detection

**Technology Stack**:
- Python 3.11 + FastAPI
- scikit-learn + scikit-learn-extra (Fuzzy C-Means)
- NumPy/Pandas for feature engineering
- Anthropic Claude API for segment naming

**Key Components**:
```
backend/
├── api/routers/
│   ├── customers.py        # Customer profile endpoints
│   ├── segments.py          # Segment analysis endpoints
│   ├── system.py            # System configuration
│   └── drift_analysis.py    # Behavioral drift tracking
├── segmentation/
│   ├── ecommerce_clustering_engine.py    # Main clustering
│   ├── hierarchical_clustering.py        # Hierarchical refinement
│   ├── ecommerce_feature_extraction.py   # Feature engineering
│   └── fuzzy_cmeans_clustering.py        # FCM implementation
├── services/
│   ├── snapshot_service.py               # Temporal snapshots
│   └── drift_analysis_service.py         # Drift detection
└── config/
    └── behavioral_axes_config.py         # Single source of truth for axes
```

**API Endpoints**:
```
GET  /api/v1/customer/{customer_id}/profile
POST /api/v1/customer/{customer_id}/archetype
GET  /api/v1/segments
GET  /api/v1/segments/{segment_id}
POST /api/v1/clustering/generate
GET  /api/system/configuration
```

**Deployment**:
- Railway service: `quimbi-AI-brain`
- Auto-deploy from GitHub main branch
- Health check: `/health`

### 2. quimbi-support-logic (Operational CRM)

**Purpose**: Stateful system of record for customer support operations

**Core Capabilities**:
- Ticket lifecycle management (create, assign, update, close)
- Agent management and workload tracking
- SLA tracking and breach detection
- Integration orchestration (Gorgias, Shopify, Slack)
- Caches AI insights to reduce dependency on AI Brain

**Technology Stack**:
- Python 3.11 + FastAPI
- SQLAlchemy (async ORM) + Alembic (migrations)
- Redis (caching + session storage)
- Celery (background jobs)

**Key Components**:
```
backend/
├── api/routers/
│   ├── tickets.py          # Ticket CRUD + lifecycle
│   ├── customers.py        # Customer management
│   ├── agents.py           # Agent management
│   ├── assignments.py      # Ticket assignment logic
│   └── sla.py              # SLA tracking
├── integrations/
│   ├── gorgias_ai_assistant.py   # Gorgias webhook handler
│   ├── shopify.py                # Shopify API client
│   └── slack_bot.py              # Slack notifications
├── services/
│   ├── ticket_service.py         # Ticket business logic
│   ├── assignment_service.py     # Auto-assignment
│   └── sla_service.py            # SLA calculation
└── models/
    ├── ticket.py           # Ticket SQLAlchemy model
    ├── agent.py            # Agent SQLAlchemy model
    └── assignment.py       # Assignment SQLAlchemy model
```

**API Endpoints**:
```
# Tickets
POST   /api/tickets
GET    /api/tickets
GET    /api/tickets/{id}
PATCH  /api/tickets/{id}
POST   /api/tickets/{id}/assign

# Customers
GET    /api/customers/{id}
GET    /api/customers/{id}/tickets

# Agents
GET    /api/agents
GET    /api/agents/{id}/queue

# SLA
GET    /api/sla/breaches
GET    /api/sla/at-risk

# AI Proxies (call AI Brain)
GET    /api/ai/tickets/{id}/draft
GET    /api/ai/customers/{id}/dna
```

**Deployment**:
- Railway service: `quimbi-support-logic`
- Auto-deploy from GitHub main branch
- Health check: `/health`

### 3. quimbi-support-frontend (Agent UI)

**Purpose**: React-based interface for support agents

**Core Capabilities**:
- Ticket queue management
- Customer profile viewing (enriched with AI insights)
- Real-time ticket updates
- AI draft generation
- Agent performance metrics

**Technology Stack**:
- React 18 + TypeScript
- TanStack Query (data fetching)
- Tailwind CSS (styling)
- WebSockets (real-time updates)

**Deployment**:
- Railway service: `quimbi-support-frontend`
- Auto-deploy from GitHub main branch

---

## Data Architecture

### Database Schema (PostgreSQL)

#### Star Schema Design

```
┌───────────────────────────────────────────────────────────────┐
│                   Fact Table: combined_sales                   │
│  • order_id (PK)                • customer_id (FK)            │
│  • order_date                   • order_value                 │
│  • product_category             • discount_amount             │
│  • store_id                     • tenant_id                   │
└───────────────────────┬───────────────────────────────────────┘
                        │
         ┌──────────────┼──────────────┬──────────────┐
         ▼              ▼              ▼              ▼
┌─────────────────┐ ┌──────────────┐ ┌───────────────┐ ┌──────────────┐
│  Dimension:     │ │ Dimension:   │ │  Dimension:   │ │ Operational: │
│  platform.dim_  │ │  platform.   │ │  platform.    │ │  tickets     │
│  archetype_l1   │ │  customer_   │ │  dim_         │ │              │
│                 │ │  archetypes  │ │  archetype_l2 │ │ • ticket_id  │
│  • archetype_id │ │              │ │               │ │ • customer   │
│  • dominant_    │ │• customer_id │ │ • membership_ │ │ • agent_id   │
│    segments     │ │• l1/l2/l3_id │ │   strengths   │ │ • status     │
│  • member_count │ │• assigned_at │ │ • member_     │ │ • priority   │
│  • avg_ltv      │ │              │ │   count       │ │ • created_at │
└─────────────────┘ └──────────────┘ └───────────────┘ └──────────────┘
```

#### Core Tables

**AI Brain Tables**:
- `combined_sales` - Raw transaction history (1.2M+ rows)
- `platform.dim_archetype_l1` - L1 archetypes (~296 cohorts)
- `platform.dim_archetype_l2` - L2 archetypes (~49K cohorts)
- `platform.dim_archetype_l3` - L3 archetypes (~51K cohorts)
- `platform.customer_archetypes` - Customer archetype assignments (94K+ rows)
- `segments` - Discovered segment definitions per axis
- `customer_segments` - Fuzzy membership scores

**Support Logic Tables**:
- `tickets` - Support tickets
- `messages` - Ticket conversation threads
- `agents` - Support team members
- `ticket_assignments` - Ticket-to-agent assignments
- `sla_tracking` - SLA status per ticket
- `notes` - Internal agent notes

### Data Flow

```
1. Source Data (Shopify/Azure SQL)
   │
   ├─> Cron Job: Daily sync
   │   └─> combined_sales table
   │
2. Clustering (Weekly/Monthly)
   │
   ├─> scripts/generate_l1_l2_l3_archetypes.py
   ├─> scripts/create_platform_dimension_tables.py
   └─> scripts/create_customer_archetype_table.py
   │
   └─> platform.* tables populated
   │
3. Runtime Queries
   │
   ├─> AI Brain: Real-time customer profiling
   ├─> Support Logic: Ticket enrichment with AI insights
   └─> Frontend: Display to agents
```

### Data Retention

- **Transaction Data**: Indefinite retention
- **Customer Metrics**: Recomputed weekly (snapshots stored for drift analysis)
- **Archetypes**: Regenerated weekly, historical versions archived
- **Logs**: 7 days (Railway default)

---

## Integration Architecture

### Service-to-Service Communication

#### Support Logic → AI Brain

**Authentication**: `X-API-Key` header

**Use Cases**:
1. **Customer Profile Enrichment**
   ```
   GET /api/v1/customer/{customer_id}/profile
   Response: {dominant_segments, fuzzy_memberships, churn_risk}
   ```

2. **Segment Analysis**
   ```
   GET /api/v1/segments?axis=loyalty_trajectory
   Response: {segments, member_counts, characteristics}
   ```

**Caching Strategy** (in Support Logic):
- Customer profiles: TTL 15 minutes
- Churn predictions: TTL 1 hour
- Segment definitions: TTL 1 day

#### External Integrations

**Gorgias (Help Desk)**:
- **Direction**: Bidirectional
- **Inbound**: Webhooks for ticket events
- **Outbound**: REST API for posting responses
- **Authentication**: HMAC-SHA256 signature + API key

**Shopify (E-commerce)**:
- **Direction**: Inbound (data sync)
- **Method**: REST API polling
- **Frequency**: Daily sync via cron job

**Slack (Notifications)**:
- **Direction**: Outbound
- **Use**: SLA breach alerts, urgent tickets
- **Method**: Webhooks + Bot API

**Anthropic Claude (AI)**:
- **Direction**: Outbound from AI Brain
- **Use**: Segment naming, response generation
- **Authentication**: API key
- **Models**: claude-3-5-haiku (fast), claude-sonnet-4.5 (quality)

---

## API Architecture

### REST API Standards

**Base URLs**:
- AI Brain: `https://quimbi-AI-brain-production.up.railway.app`
- Support Logic: `https://quimbi-support-logic-production.up.railway.app`

**Authentication**:
- Service-to-service: `X-API-Key` header
- Agent sessions: JWT tokens
- Webhooks: HMAC signature verification

**Request/Response Format**:
```json
// Request
{
  "correlation_id": "abc123...",
  "timestamp": "2026-01-29T10:30:00Z",
  "data": {...}
}

// Success Response
{
  "status": "success",
  "data": {...},
  "metadata": {
    "correlation_id": "abc123...",
    "duration_ms": 150
  }
}

// Error Response
{
  "status": "error",
  "error": {
    "code": "CUSTOMER_NOT_FOUND",
    "message": "Customer with ID C-12345 not found",
    "correlation_id": "abc123..."
  }
}
```

**Rate Limiting**:
- Per-IP: 1000 requests/hour
- Per-endpoint: Varies (health check unlimited, expensive endpoints lower)

### WebSocket API

**Endpoint**: `wss://quimbi-support-logic.up.railway.app/ws/agent/{agent_id}`

**Events**:
```json
// New ticket assigned
{
  "event": "ticket_assigned",
  "data": {
    "ticket_id": "T-123",
    "priority": "high",
    "customer": {...}
  }
}

// SLA warning
{
  "event": "sla_warning",
  "data": {
    "ticket_id": "T-456",
    "minutes_until_breach": 15
  }
}
```

---

## Deployment Architecture

### Railway Platform

**Project**: `authentic-comfort`

**Services**:
```
├── quimbi-AI-brain (Python 3.11)
│   ├── CPU: Shared vCPU
│   ├── Memory: 512 MB - 2 GB
│   └── Build: Nixpacks auto-detect
├── quimbi-support-logic (Python 3.11)
│   ├── CPU: Shared vCPU
│   ├── Memory: 512 MB - 2 GB
│   └── Build: Nixpacks auto-detect
├── quimbi-support-frontend (Node 20)
│   ├── CPU: Shared vCPU
│   ├── Memory: 256 MB - 1 GB
│   └── Build: npm run build
└── PostgreSQL (Shared Database)
    ├── Memory: 1 GB
    ├── Storage: 5 GB SSD
    └── Connection Limit: 100
```

### CI/CD Pipeline

```
Developer → Push to GitHub main
    │
    ▼
GitHub webhook → Railway
    │
    ├─> Build Docker image (Nixpacks)
    ├─> Run health check
    └─> Zero-downtime deployment
    │
    ▼
New version live
```

**Rollback**: Manual via Railway UI or `git revert + push`

### Environment Management

**Environments**:
- **Staging**: `*-staging.up.railway.app`
- **Production**: `*-production.up.railway.app` (AI Brain only)

**Environment Variables**:
```bash
# Shared
DATABASE_URL=postgresql://...
REDIS_URL=redis://...

# AI Brain
ANTHROPIC_API_KEY=sk-ant-...
ADMIN_KEY=<hex>

# Support Logic
GORGIAS_API_KEY=<key>
GORGIAS_WEBHOOK_SECRET=<secret>
SHOPIFY_ACCESS_TOKEN=<token>
SLACK_BOT_TOKEN=xoxb-...

# Frontend
VITE_API_BASE_URL=https://...
```

### Database Migrations

**AI Brain**: Manual SQL scripts
**Support Logic**: Alembic migrations

```bash
# Apply migrations
railway run --service quimbi-support-logic alembic upgrade head

# Check current version
railway run --service quimbi-support-logic alembic current
```

---

## Technology Stack

### Backend (AI Brain + Support Logic)

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| **Language** | Python | 3.11 | Runtime |
| **Web Framework** | FastAPI | 0.128+ | API server |
| **ASGI Server** | Uvicorn | 0.34+ | Production server |
| **Database** | PostgreSQL | 15 | Persistent storage |
| **Cache** | Redis | 7 | Caching + sessions |
| **ORM** | SQLAlchemy | 2.0+ | Database ORM (Support Logic) |
| **Migrations** | Alembic | 1.13+ | Schema migrations (Support Logic) |
| **ML** | scikit-learn | 1.3+ | Clustering algorithms |
| **ML** | scikit-learn-extra | 0.3+ | Fuzzy C-Means |
| **Data** | NumPy/Pandas | 1.24+/2.0+ | Feature engineering |
| **HTTP Client** | HTTPX | 0.27+ | Async HTTP requests |
| **Task Queue** | Celery | 5.3+ | Background jobs (Support Logic) |
| **Logging** | Sentry | 2.20+ | Error tracking |

### Frontend

| Layer | Technology | Version |
|-------|-----------|---------|
| **Framework** | React | 18 |
| **Language** | TypeScript | 5+ |
| **Build** | Vite | 5+ |
| **Styling** | Tailwind CSS | 3+ |
| **Data Fetching** | TanStack Query | 5+ |
| **Routing** | React Router | 6+ |

### Infrastructure

| Component | Technology |
|-----------|-----------|
| **Hosting** | Railway PaaS |
| **CI/CD** | GitHub Actions + Railway webhooks |
| **Monitoring** | Railway logs + Sentry |
| **SSL** | Automatic (Let's Encrypt) |

---

## Performance & Scalability

### Performance Targets

| Operation | Target | Current |
|-----------|--------|---------|
| Customer profile lookup | <100ms | ~80ms |
| Archetype generation (94K) | <30 min | ~20 min |
| API health check | <50ms | ~20ms |
| Ticket enrichment (with AI) | <2s | ~1.5s |

### Scaling Strategy

**Current (Single-Tenant)**:
- Vertical scaling on Railway
- Redis caching for hot paths
- Database connection pooling

**Future (Multi-Tenant)**:
- Horizontal scaling with load balancer
- Database read replicas
- Redis cluster
- Tenant-based data partitioning

---

## Security Architecture

### Authentication & Authorization

- **Service-to-service**: API keys via `X-API-Key` header
- **Agent sessions**: JWT tokens with refresh
- **Webhooks**: HMAC-SHA256 signature verification
- **External APIs**: OAuth2 (Shopify, Gorgias)

### Data Protection

- **Transport**: TLS 1.3 for all connections
- **At Rest**: PostgreSQL encryption
- **PII Handling**: Customer IDs anonymized in responses (`C-XXXXXXXX`)
- **Secrets**: Stored in Railway environment variables (encrypted)

### Network Security

- **Rate Limiting**: Per-IP and per-endpoint limits
- **Input Validation**: Pydantic models for request validation
- **SQL Injection Prevention**: Parameterized queries only
- **CORS**: Configured for frontend origins only

---

## Observability

### Logging

**Format**: Structured JSON (production)

**Fields**:
```json
{
  "timestamp": "2026-01-29T10:30:00Z",
  "level": "INFO",
  "message": "Processing ticket",
  "correlation_id": "abc123...",
  "service": "support-logic",
  "module": "ticket_service",
  "extra": {
    "ticket_id": "T-456",
    "customer_id": "C-789"
  }
}
```

### Health Checks

**Endpoints**:
- AI Brain: `GET /health`
- Support Logic: `GET /health`

**Checks**:
- Database connectivity
- Redis connectivity (if configured)
- Data availability (customer count, segment count)

### Error Tracking

- **Sentry Integration**: Automatic exception reporting
- **Correlation IDs**: Request tracing across services
- **Error Context**: Full stack traces with sanitized data

---

## Future Architecture

### Multi-Tenant Support (Next Phase)

**Required Changes**:

1. **Database**:
   - Add `tenant_id` column to all tables
   - Tenant-aware indexes
   - Row-level security policies

2. **Application**:
   - Tenant context middleware
   - Tenant-scoped queries (automatic `WHERE tenant_id = ?`)
   - Per-tenant configuration

3. **Infrastructure**:
   - Horizontal scaling (load balancer)
   - Database partitioning by tenant
   - Per-tenant usage tracking

---

## Related Documentation

- [Database Schema](../FOR_INFRASTRUCTURE/DATABASE_SCHEMA.md)
- [Clustering Methodology](../FOR_DATA_SCIENCE/CLUSTERING_METHODOLOGY.md)
- [API Contracts](API_CONTRACTS.md)
- [Deployment Guide](DEPLOYMENT_GUIDE.md)

---

**Document Version**: 2.0
**Author**: Q 1.0 Engineering Team
**Review Cycle**: Quarterly
**Next Review**: April 2026
