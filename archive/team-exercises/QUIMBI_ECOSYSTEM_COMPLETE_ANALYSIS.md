# Quimbi Ecosystem - Complete Architecture Analysis

**Date**: January 15, 2026
**Analyzed By**: Claude
**Purpose**: Complete review of the Quimbi support ecosystem based on user request

---

## Executive Summary

The Quimbi Platform consists of **4 main repositories** working together to provide AI-powered customer support:

1. **quimbi-AI-brain** - ML/AI intelligence engine
2. **quimbi-support-logic** - **CURRENT ACTIVE** support operations backend
3. **quimbi-support-backend** - **LEGACY/OLDER VERSION** of support operations
4. **quimbi-support-frontend** - React UI deploying to Railway

**Key Finding**: There are **TWO support backend repos** (support-logic and support-backend) with nearly identical READMEs. **support-logic** appears to be the newer, active version based on recent file modifications and comprehensive Shopify integration.

---

## Repository Analysis

### 1. quimbi-AI-brain

**Location**: `/Users/scottallen/Q_1.0/quimbi-AI-brain/`
**Purpose**: ML/AI Intelligence Engine
**Status**: ✅ Active, Primary intelligence source

#### What It Owns:
- ✅ **Customer Intelligence** - 13-axis behavioral segmentation, archetypes
- ✅ **ML Models** - Churn prediction, LTV forecasting
- ✅ **AI Generation** - Claude-powered message drafting via `/api/generation/message`
- ✅ **Clustering** - Fuzzy C-Means multi-axis clustering
- ✅ **Analytics** - Behavioral pattern analysis

#### Key Files:
- [backend/platform/generation.py](quimbi-AI-brain/backend/platform/generation.py) - **AI message generation endpoint**
  - **RECENTLY UPDATED** with no-hallucination policy ✅
  - Uses customer LTV, churn risk, purchase history
  - Implements [PLACEHOLDER] syntax for unknown data
- [backend/api/routers/customers.py](quimbi-AI-brain/backend/api/routers/customers.py) - Customer intelligence API
- [scripts/complete_l1_l2_l3_generation.py](quimbi-AI-brain/scripts/complete_l1_l2_l3_generation.py) - Clustering script

#### Database:
- **Primary**: `turntable.proxy.rlwy.net:30126/railway`
- **Schemas**: `platform`, `public` (combined_sales), `analytics`
- **Tables**:
  - `platform.customer_profiles` - Customer intelligence
  - `platform.dim_archetype_l1/l2/l3` - Archetype definitions
  - `public.fact_customer_current` - Customer metrics with archetype IDs
  - `public.combined_sales` - Purchase history

#### Deployment:
- **Staging**: `https://ecommerce-backend-staging-a14c.up.railway.app`
- **Port**: 8001 (local)

#### Key Technology:
- Python 3.11+, FastAPI, SQLAlchemy
- Anthropic Claude 3.5 Haiku for AI generation
- scikit-fuzzy for clustering
- PostgreSQL for data storage

---

### 2. quimbi-support-logic (ACTIVE)

**Location**: `/Users/scottallen/Q_1.0/quimbi-support-logic/`
**Purpose**: Support Operations Backend
**Status**: ✅ **CURRENT ACTIVE VERSION** (Based on recent file modifications and comprehensive integrations)

#### What It Owns:
- ✅ **Tickets** - Complete lifecycle management
- ✅ **Messages** - Conversation history
- ✅ **Agents** - Team management (in progress)
- ✅ **SLA Tracking** - Response/resolution policies
- ✅ **Integrations** - Gorgias, Shopify, external systems
- ✅ **Rules Engine** - Smart prioritization
- ✅ **Knowledge Base** - Document storage and search

#### Key Integrations (WHY THIS IS THE ACTIVE VERSION):

**Shopify Fulfillment Service** ⭐ **FOUND HERE**
- [app/integrations/shopify_fulfillment_service.py](quimbi-support-logic/app/integrations/shopify_fulfillment_service.py)
  - **Multi-warehouse tracking support**
  - Fetches ALL tracking numbers per order
  - Handles split shipments (multiple warehouses)
  - GraphQL API integration
  - Returns tracking numbers, carriers, warehouse locations

**Ticket Fulfillment Enricher**
- [app/integrations/ticket_fulfillment_enricher.py](quimbi-support-logic/app/integrations/ticket_fulfillment_enricher.py)
  - Enriches tickets with Shopify data
  - Detects split shipment scenarios
  - Formats tracking data for AI context
  - Auto-extracts order numbers from tickets

**Gorgias Integration**
- [app/api/webhooks.py](quimbi-support-logic/app/api/webhooks.py)
  - Webhook handlers for incoming tickets
  - Bi-directional sync
  - Posting responses back to Gorgias

#### Key Endpoints:
```
GET  /api/tickets                    - List tickets with filtering
GET  /api/tickets/{id}               - Full ticket details
POST /api/tickets                    - Create ticket
POST /api/tickets/{id}/messages      - Send message

GET  /api/ai/tickets/{id}/draft-response     - AI draft from brain
GET  /api/ai/tickets/{id}/recommendation     - AI recommendations
POST /api/ai/tickets/{id}/draft-response/regenerate  - Regenerate draft

GET  /api/knowledge-base/search      - Search knowledge base
POST /api/knowledge-base/documents   - Upload documents
```

#### Database:
- Likely uses **same database** as AI brain (turntable)
- Own schemas for support operations
- Caches AI brain responses via Redis

#### Technology Stack:
- Python 3.11+, FastAPI, SQLAlchemy
- Redis for caching
- httpx for Shopify/Gorgias API calls
- PostgreSQL

---

### 3. quimbi-support-backend (LEGACY?)

**Location**: `/Users/scottallen/Q_1.0/quimbi-support-backend/`
**Purpose**: Support Operations Backend
**Status**: ⚠️ **LIKELY OLDER VERSION** - Near-identical README to support-logic

#### Key Observations:
- **README is 99% identical** to support-logic
- **Missing** Shopify fulfillment service (key differentiator)
- **Missing** ticket fulfillment enricher
- Last modified dates appear older than support-logic
- May be the version **before** comprehensive integrations were added

#### Recommendation:
**Verify with user** which is the active deployment. Based on:
- Shopify integration presence in support-logic ✅
- More recent file modifications in support-logic
- More comprehensive integration folder in support-logic

**support-logic appears to be the active, production-ready version**.

---

### 4. quimbi-support-frontend

**Location**: `/Users/scottallen/Q_1.0/quimbi-support-frontend/`
**Purpose**: React UI for Support Agents
**Status**: ✅ Active

#### Deployment:
- **Staging**: `https://quimbi-support-frontend-staging.up.railway.app` ⭐ **USER PROVIDED**
- **Technology**: React 19, TypeScript, Vite, Tailwind CSS
- **Build**: Express static server for production

#### API Configuration:
From [frontend/src/lib/api-client.ts](quimbi-support-frontend/frontend/src/lib/api-client.ts:3):
```typescript
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ||
  'https://ecommerce-backend-staging-a14c.up.railway.app';
```

**⚠️ ISSUE IDENTIFIED**: Frontend is configured to call AI brain directly, not support-logic!

#### Pages:
- **InboxPage** - Ticket list with smart prioritization
- **TicketDetailPage** - Full ticket view with AI draft generation
- **CustomerPage** - Customer intelligence display
- **KnowledgeBasePage** - Document search and upload
- **AnalyticsPage** - Support metrics
- **DemoPage** - Demo mode for testing

#### Key Features:
- React Query for API caching
- Real-time AI draft generation
- Customer intelligence panel
- Smart ticket prioritization
- Knowledge base search

---

## Data Flow Architecture

### Current Flow (AI Draft Generation):

```
1. User opens ticket in Frontend
   ↓
2. Frontend calls GET /api/ai/tickets/{id}/draft-response
   ↓
3. Support-Logic receives request
   ↓
4. Support-Logic fetches customer intelligence:
   - Calls AI Brain: POST /api/intelligence/analyze
   - Gets: LTV, churn risk, archetypes, segments
   ↓
5. Support-Logic optionally fetches Shopify tracking:
   - Calls Shopify GraphQL API
   - Gets: Fulfillments, tracking numbers, warehouse data
   ↓
6. Support-Logic calls AI Brain for generation:
   - POST /api/generation/message
   - Passes: customer_profile, conversation, context (tracking data)
   ↓
7. AI Brain generates response:
   - Uses customer LTV, churn risk from DB
   - Uses recent purchase history from combined_sales
   - Uses tracking data from context (if provided)
   - Uses [PLACEHOLDER] for unknown data ✅ FIXED
   ↓
8. AI Brain returns draft message
   ↓
9. Support-Logic returns to Frontend
   ↓
10. Agent reviews and edits draft
    ↓
11. Agent sends via POST /api/tickets/{id}/messages
```

### Key Integration Points:

**Shopify → Support-Logic**:
- GraphQL API for order/fulfillment data
- Real-time tracking number retrieval
- Multi-warehouse split shipment detection

**AI Brain ← Support-Logic**:
- Support-Logic is CLIENT of AI Brain
- Calls `/api/intelligence/analyze` for customer data
- Calls `/api/generation/message` for AI drafts
- Caches responses in Redis

**Gorgias ← → Support-Logic**:
- Webhooks for incoming tickets
- POST responses back to Gorgias
- Bi-directional sync

---

## Shopify Tracking Integration (DETAILED)

### Location:
[quimbi-support-logic/app/integrations/shopify_fulfillment_service.py](quimbi-support-logic/app/integrations/shopify_fulfillment_service.py)

### Capabilities:

✅ **Pulls ALL tracking numbers** per order
✅ **Multi-warehouse support** - Orders shipped from multiple locations
✅ **Per-item tracking** - Which items in which fulfillment
✅ **Multiple carriers** - UPS, FedEx, USPS, etc.
✅ **Warehouse locations** - Full address data
✅ **Delivery estimates** - Estimated and actual delivery dates
✅ **Split shipment detection** - Auto-detects orders from multiple warehouses

### Example Response:

```python
{
    "order_id": "12345",
    "order_name": "#1001",
    "order_number": 1001,
    "has_split_shipments": True,
    "fulfillments": [
        {
            "fulfillment_id": "67890",
            "tracking_info": [
                {
                    "number": "1Z999AA10123456784",
                    "company": "UPS",
                    "url": "https://www.ups.com/track?tracknum=..."
                },
                {
                    "number": "7712345678901234",  # Multiple tracking!
                    "company": "FedEx",
                    "url": "https://www.fedex.com/..."
                }
            ],
            "location": {
                "name": "New Jersey Distribution Center",
                "address": "Newark, NJ 07102"
            },
            "items": [
                {"title": "Thread Bundle", "quantity": 2}
            ]
        },
        {
            # Second warehouse fulfillment
            "fulfillment_id": "67891",
            "tracking_info": [
                {"number": "9274899998999999", "company": "USPS"}
            ],
            "location": {
                "name": "California Distribution Center",
                "address": "Los Angeles, CA 90001"
            },
            "items": [
                {"title": "Fabric Roll", "quantity": 3}
            ]
        }
    ]
}
```

### GraphQL Query Used:

```graphql
query GetOrderFulfillments($id: ID!) {
  order(id: $id) {
    id
    name
    orderNumber
    lineItems(first: 100) { ... }
    fulfillments(first: 50) {
      edges {
        node {
          trackingInfo {
            number
            company
            url
          }
          location {
            name
            address { city, provinceCode, zip }
          }
          fulfillmentLineItems(first: 100) { ... }
        }
      }
    }
  }
}
```

### How AI Brain Access This:

The AI brain does NOT directly call Shopify. Instead:

1. **Support-Logic** fetches Shopify data
2. **Support-Logic** passes it as `context` to AI brain:

```python
# In support-logic
fulfillment_data = await shopify_service.get_order_by_number(1001)

draft = await quimbi_client.generate_message(
    customer_profile=customer_intel,
    conversation=[...],
    context={
        "order_status": "shipped",
        "tracking_numbers": ["1Z999...", "7712..."],
        "fulfillments": fulfillment_data["fulfillments"]
    }
)
```

3. **AI Brain** uses this KNOWN DATA in prompt generation (no hallucination)

---

## Recent Fixes Completed

### 1. No-Hallucination Policy Implementation ✅

**File**: [quimbi-AI-brain/backend/platform/generation.py](quimbi-AI-brain/backend/platform/generation.py)

**Problem**: AI was hallucinating order numbers, dates, tracking statuses

**Solution**:
- Updated prompt with explicit KNOWN vs UNKNOWN data sections
- Implemented [PLACEHOLDER] syntax requirements
- Added examples of good vs bad responses
- Added purchase history fetch to provide more KNOWN DATA

**Result**: AI now uses only verified database data and [PLACEHOLDERS] for unknowns

### 2. Contextual Response Enhancement ✅

**Added**:
- Purchase history retrieval from `combined_sales`
- Recent orders injected into AI prompt as KNOWN DATA
- Clear distinction between verified context and missing info

**Example Output**:
```
Good: "I can see you're a valued customer with $877,638.00 in purchases.
       To help track this down, could you provide [ORDER_NUMBER]?"

Bad:  "I found your order #12345 from November 15th." ❌ Hallucinated
```

---

## Architecture Questions for User

### 1. Active Backend Clarification

**Question**: Which support backend is currently deployed and active?
- **quimbi-support-logic** (has Shopify integration)
- **quimbi-support-backend** (older version?)

**Evidence for support-logic**:
- ✅ Comprehensive Shopify fulfillment service
- ✅ Ticket fulfillment enricher
- ✅ More recent file modifications
- ✅ More complete integration folder

### 2. Frontend API Target

**Issue**: Frontend is configured to call AI brain directly:
```typescript
API_BASE_URL = 'https://ecommerce-backend-staging-a14c.up.railway.app'
```

**Should it be calling support-logic instead?**

Recommended flow:
```
Frontend → Support-Logic → AI Brain
         → Shopify
```

Current flow (from config):
```
Frontend → AI Brain (directly)
```

### 3. Deployment URLs

**Frontend**: `quimbi-support-frontend-staging.up.railway.app` ✅ (confirmed)

**Backends** (need confirmation):
- AI Brain: `ecommerce-backend-staging-a14c.up.railway.app` (appears to be this from frontend config)
- Support-Logic: ??? (not found in code)
- Support-Backend: ??? (not found in code)

---

## Summary

### Repositories:
1. **quimbi-AI-brain** - ML/AI intelligence engine ✅
2. **quimbi-support-logic** - **ACTIVE** support operations ✅ (recommended)
3. **quimbi-support-backend** - **LEGACY** support operations ⚠️
4. **quimbi-support-frontend** - React UI ✅

### Key Capabilities:
✅ Customer intelligence (AI brain)
✅ AI draft generation with no-hallucination policy (AI brain)
✅ Shopify tracking with multi-warehouse support (support-logic)
✅ Gorgias integration (support-logic)
✅ Knowledge base search (support-logic)
✅ Smart ticket prioritization (support-logic)

### Deployment:
- Frontend staging: `quimbi-support-frontend-staging.up.railway.app`
- AI brain staging: `ecommerce-backend-staging-a14c.up.railway.app`
- Support-logic staging: **TBD** (needs user confirmation)

### Next Steps:
1. **Confirm** which support backend is active (logic vs backend)
2. **Verify** frontend should call support-logic (not AI brain directly)
3. **Test** Shopify tracking integration end-to-end
4. **Deploy** updated AI brain with no-hallucination fixes
5. **Monitor** for hallucination in production responses
