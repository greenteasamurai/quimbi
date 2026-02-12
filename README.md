# Q 1.0 - Quimbi Platform Workspace

Modular workspace for Quimbi's AI-powered customer intelligence platform.

## Architecture

The Q 1.0 workspace consists of three independent repositories that work together:

```
┌─────────────────────────────────────────────────────────────────┐
│  Q_1.0 Workspace                                                │
│                                                                  │
│  ┌────────────────────┐  ┌────────────────────┐  ┌────────────┐│
│  │ quimbi-AI-brain    │  │ quimbi-support-    │  │ quimbi-    ││
│  │                    │  │ logic              │  │ support-   ││
│  │ ML/AI Engine       │  │                    │  │ frontend   ││
│  │ - Clustering       │  │ Business Logic     │  │            ││
│  │ - Archetypes       │  │ - Support APIs     │  │ UI/UX      ││
│  │ - Analytics        │  │ - Integrations     │  │ - React    ││
│  └────────────────────┘  └────────────────────┘  └────────────┘│
│           │                        │                      │      │
│           └────────────────────────┴──────────────────────┘      │
│                                │                                 │
│                                ▼                                 │
│                    ┌────────────────────────┐                    │
│                    │  Railway PostgreSQL    │                    │
│                    │  - combined_sales      │                    │
│                    │  - dim_archetype_*     │                    │
│                    │  - customer_archetypes │                    │
│                    └────────────────────────┘                    │
└─────────────────────────────────────────────────────────────────┘
```

## Repositories

### 1. [quimbi-AI-brain](https://github.com/Quimbi-ai/quimbi-AI-brain)
**Purpose**: AI/ML backend for customer intelligence
**Language**: Python (FastAPI)
**Status**: ✅ Production Ready

**Features**:
- Hierarchical customer archetype system (L1/L2/L3)
- Multi-axis behavioral clustering (configurable)
- Fuzzy C-Means with hierarchical refinement
- Real-time customer profiling API
- Anomaly detection and fraud scoring

**Key Components**:
- `backend/` - FastAPI application
- `backend/segmentation/` - Clustering algorithms
- `scripts/` - Production clustering scripts
- `docs/` - Complete technical documentation

### 2. [quimbi-support-logic](https://github.com/Quimbi-ai/quimbi-support-logic)
**Purpose**: Business logic backend for support applications
**Language**: Python (FastAPI)
**Status**: 🚧 Under Development

**Planned Features**:
- Customer support ticket management
- Integration with ticketing systems (Gorgias, Zendesk, etc.)
- Knowledge base management
- Business rules engine
- Multi-tenant support

### 3. [quimbi-support-frontend](https://github.com/Quimbi-ai/quimbi-support-frontend)
**Purpose**: Frontend for customer support teams
**Language**: React/TypeScript
**Status**: 🚧 Under Development

**Planned Features**:
- AI-powered customer insights dashboard
- Ticket management interface
- Real-time archetype visualization
- Customer journey analytics
- Agent performance metrics

## Related Repositories

### [Quimbi-ai/cron-jobs](https://github.com/Quimbi-ai/cron-jobs)
**Purpose**: Automated data sync and clustering jobs
**Status**: ✅ Production Ready

**Jobs**:
- **Daily (2 AM UTC)**: Sync Shopify orders to `combined_sales`
- **Weekly (Sunday 3 AM UTC)**: Regenerate customer archetypes

## Railway Deployment

### Project: authentic-comfort

**Production Environment**:
```
├── quimbi-AI-brain       → https://github.com/Quimbi-ai/quimbi-AI-brain
├── quimbi-support-logic  → https://github.com/Quimbi-ai/quimbi-support-logic
└── quimbi-support-frontend → https://github.com/Quimbi-ai/quimbi-support-frontend
```

**Shared Resources**:
- PostgreSQL database (turntable)
- Redis cache (if available)
- Environment variables

## Workspace Benefits

### ✅ Modularity
- Each repo can be deployed independently
- Easy to add new support backends for different markets
- Clear separation of concerns

### ✅ Scalability
- AI brain serves multiple frontends/backends
- Support logic can be customized per company
- Frontend can be white-labeled

### ✅ Flexibility
- Different companies can use different support backends
- Easy to add new markets or product lines
- Independent versioning per component

### ✅ Collaboration
- Teams can work on different repos independently
- Clear API contracts between components
- Simplified code review and testing

## Documentation by Role

The Q 1.0 workspace documentation is organized by team role for efficient navigation:

- **[FOR_ENGINEERING/](FOR_ENGINEERING/)** - Architecture, APIs, deployment, development workflow
- **[FOR_INFRASTRUCTURE/](FOR_INFRASTRUCTURE/)** - Scaling, database, monitoring, disaster recovery
- **[FOR_DATA_SCIENCE/](FOR_DATA_SCIENCE/)** - Clustering methodology, ML models, feature engineering

Each directory contains a README with links to relevant documentation for that role.

---

## Getting Started

### Clone All Repositories

```bash
cd /Users/scottallen/Q_1.0

# Clone AI brain
git clone https://github.com/Quimbi-ai/quimbi-AI-brain.git

# Clone support logic
git clone https://github.com/Quimbi-ai/quimbi-support-logic.git

# Clone support frontend
git clone https://github.com/Quimbi-ai/quimbi-support-frontend.git
```

### Local Development

```bash
# Start AI brain
cd quimbi-AI-brain
pip install -r requirements.txt
export DATABASE_URL="postgresql://..."
python -m uvicorn backend.main:app --reload --port 8000

# Start support logic (when available)
cd ../quimbi-support-logic
# TBD

# Start support frontend (when available)
cd ../quimbi-support-frontend
# TBD
```

## Environment Variables

### Required for All Services

```bash
DATABASE_URL=postgresql://user:password@host:port/database
```

### AI Brain Specific

```bash
ANTHROPIC_API_KEY=<api-key>  # Optional, for AI naming
REDIS_URL=<redis-url>        # Optional, for caching
```

### Support Logic Specific

```bash
GORGIAS_API_KEY=<api-key>           # For Gorgias integration
SHOPIFY_ACCESS_TOKEN=<token>        # For Shopify integration
SHOPIFY_SHOP_NAME=<shop-name>       # For Shopify integration
```

## API Architecture

### AI Brain APIs

```
POST /api/v1/customer/{customer_id}/profile
GET  /api/v1/customer/{customer_id}/archetype
GET  /api/v1/segments
POST /api/v1/clustering/generate
```

### Support Logic APIs (Planned)

```
GET  /api/v1/tickets
POST /api/v1/tickets
GET  /api/v1/tickets/{ticket_id}
GET  /api/v1/customers/{customer_id}/insights
```

## Database Schema

### Shared Tables (Used by All Services)

```
combined_sales              - Raw order/sales data
platform.dim_archetype_l1   - L1 archetypes
platform.dim_archetype_l2   - L2 archetypes
platform.dim_archetype_l3   - L3 archetypes
platform.customer_archetypes - Customer assignments
```

### AI Brain Tables

```
segments                    - Segment definitions
customer_segments           - Customer segment assignments
clustering_models           - Model metadata
```

### Support Logic Tables (Planned)

```
tickets                     - Support tickets
ticket_messages             - Ticket conversation history
knowledge_base              - KB articles
```

## Deployment Workflow

1. **AI Brain Changes**:
   - Push to `Quimbi-ai/quimbi-AI-brain`
   - Railway auto-deploys to `quimbi-AI-brain` service
   - No impact on other services

2. **Support Logic Changes**:
   - Push to `Quimbi-ai/quimbi-support-logic`
   - Railway auto-deploys to `quimbi-support-logic` service
   - No impact on other services

3. **Frontend Changes**:
   - Push to `Quimbi-ai/quimbi-support-frontend`
   - Railway auto-deploys to `quimbi-support-frontend` service
   - No impact on other services

## Future Expansion

The modular architecture allows easy addition of:

- **quimbi-ecommerce-backend** - E-commerce specific logic
- **quimbi-analytics-frontend** - Analytics dashboard
- **quimbi-mobile-app** - Mobile application
- **quimbi-{market}-backend** - Market-specific backends

## Support

- **Documentation**: See individual repo READMEs
- **Issues**: File in respective GitHub repositories
- **Technical Docs**: [quimbi-AI-brain/docs/](https://github.com/Quimbi-ai/quimbi-AI-brain/tree/main/docs)

## License

Proprietary - Quimbi, Inc.

---

## Recent Updates

**2026-01-29**: Documentation Consolidation & Configuration Refactor
- ✅ Fixed hardcoded axis counts in documentation and production code
- ✅ Created single source of truth: `backend/config/behavioral_axes_config.py`
- ✅ Organized documentation by role (Engineering, Infrastructure, Data Science)
- ✅ Consolidated 1,243 files into focused role-based structure
- ✅ Archived historical documentation with searchable index

**2026-01-26**: Security & Performance Upgrades
- ✅ CVE-2024-23334 patched (aiohttp 3.10.15)
- ✅ 8 dependency upgrades for security
- ✅ Sentry error tracking integrated
- ✅ Database performance indexes (10x speedup)
- ✅ PII_HASH_SALT secured in Railway

**See [DEPLOYMENT_READY.md](DEPLOYMENT_READY.md) for deployment instructions**

---

**Last Updated**: 2026-01-29
**Version**: 1.0.1
**Status**: AI Brain Production Ready, Support Services Under Development
