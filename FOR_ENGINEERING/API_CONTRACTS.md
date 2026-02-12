# API Contracts

**Last Updated**: 2026-01-29
**OpenAPI Spec**: Available at `/docs` endpoint on each service

---

## Overview

The Q 1.0 platform exposes REST APIs from two backend services:

- **quimbi-AI-brain**: ML/AI intelligence endpoints
- **quimbi-support-logic**: Operational CRM endpoints

All APIs use **JSON** for request/response bodies and follow **RESTful conventions**.

---

## Interactive Documentation

**FastAPI Auto-Generated Docs**:
- AI Brain: `https://quimbi-AI-brain-production.up.railway.app/docs`
- Support Logic: `https://quimbi-support-logic-production.up.railway.app/docs`

These interactive docs provide:
- Complete endpoint specifications
- Request/response schemas
- Try-it-out functionality
- Example requests/responses

---

## Authentication

### API Key Authentication

**Header**: `X-API-Key`
**Value**: Admin API key (stored in Railway environment)

```bash
curl -H "X-API-Key: YOUR_API_KEY" \
    https://service.up.railway.app/api/endpoint
```

**Protected Endpoints**:
- Admin operations
- Clustering triggers
- Configuration changes

**Public Endpoints**:
- Health checks (`/health`)
- System configuration (`/api/system/configuration`)

---

## AI Brain API

### Base URL
```
Production: https://quimbi-AI-brain-production.up.railway.app
Staging: https://quimbi-AI-brain-staging.up.railway.app
```

### Core Endpoints

#### Customer Intelligence

```
GET /api/v1/customer/{customer_id}/profile
```

**Description**: Get complete customer behavioral profile

**Response**:
```json
{
  "customer_id": "C-12345",
  "dominant_segments": {
    "purchase_frequency": "high_frequency_loyalists",
    "purchase_value": "premium_spenders"
  },
  "fuzzy_memberships": {
    "purchase_frequency": {
      "high_frequency_loyalists": 0.786,
      "occasional_buyers": 0.175
    }
  },
  "churn_risk": 0.15,
  "lifetime_value": 1250.00
}
```

#### Archetype Analysis

```
GET /api/v1/customer/{customer_id}/archetype
POST /api/v1/customer/{customer_id}/archetype
```

**Description**: Get or calculate customer archetype assignment

**Response**:
```json
{
  "customer_id": "C-12345",
  "archetype_l1_id": "arch_l1_a1b2c3",
  "archetype_l2_id": "arch_l2_x4y5z6",
  "archetype_l3_id": "arch_l3_m7n8o9",
  "assigned_at": "2026-01-29T10:30:00Z"
}
```

#### Segment Discovery

```
GET /api/v1/segments
GET /api/v1/segments/{segment_id}
```

**Description**: Get discovered segments per axis

**Query Parameters**:
- `axis` (optional): Filter by axis name
- `store_id` (optional): Filter by store

#### System Configuration

```
GET /api/system/configuration
```

**Description**: Get dynamic system configuration (axes, segments)

**Response**:
```json
{
  "version": "1.0.0",
  "axis_count": 13,
  "axes": [
    {
      "name": "purchase_frequency",
      "display_name": "Purchase Frequency",
      "description": "How often the customer makes purchases",
      "category": "purchase",
      "segments": [...]
    }
  ]
}
```

---

## Support Logic API

### Base URL
```
Production: https://quimbi-support-logic-production.up.railway.app
Staging: https://quimbi-support-logic-staging.up.railway.app
```

### Core Endpoints

#### Tickets

```
POST   /api/tickets                      # Create ticket
GET    /api/tickets                      # List tickets
GET    /api/tickets/{id}                 # Get ticket details
PATCH  /api/tickets/{id}                 # Update ticket
POST   /api/tickets/{id}/messages        # Add message
POST   /api/tickets/{id}/assign          # Assign to agent
```

**Create Ticket Request**:
```json
{
  "customer_id": "cust_3535104cbde4",
  "subject": "Question about order #12345",
  "description": "When will my order ship?",
  "channel": "email",
  "priority": "normal"
}
```

**Get Ticket Response**:
```json
{
  "id": "T-456",
  "customer_id": "cust_3535104cbde4",
  "subject": "Question about order #12345",
  "status": "open",
  "priority": "normal",
  "channel": "email",
  "created_at": "2026-01-29T10:00:00Z",
  "customer": {
    "name": "Emily Chen",
    "email": "emily.chen@example.com"
  },
  "ai_insights": {
    "dominant_segments": {...},
    "churn_risk": 0.15
  }
}
```

#### Customers

```
GET    /api/customers                    # List customers
GET    /api/customers/{id}               # Get customer (enriched with AI)
GET    /api/customers/{id}/tickets       # Get customer ticket history
PATCH  /api/customers/{id}               # Update customer
```

#### Agents

```
GET    /api/agents                       # List agents
GET    /api/agents/{id}                  # Get agent details
GET    /api/agents/{id}/queue            # Get agent's ticket queue
POST   /api/agents/{id}/login            # Agent login
```

#### SLA Tracking

```
GET    /api/sla/breaches                 # List breached tickets
GET    /api/sla/at-risk                  # List tickets near breach
GET    /api/sla/dashboard                # SLA metrics dashboard
```

---

## Webhooks

### Gorgias Webhook (Support Logic)

```
POST /api/gorgias/webhook
```

**Description**: Receives ticket events from Gorgias

**Authentication**: HMAC-SHA256 signature verification

**Supported Events**:
- `ticket.message.created`
- `ticket.created`
- `ticket.updated`

**Request Body**:
```json
{
  "event": "ticket.message.created",
  "ticket": {
    "id": "235000484",
    "customer": {...},
    "messages": [...]
  }
}
```

---

## Error Handling

### Standard Error Response

```json
{
  "status": "error",
  "error": {
    "code": "CUSTOMER_NOT_FOUND",
    "message": "Customer with ID C-12345 not found",
    "correlation_id": "abc123-def456-ghi789",
    "timestamp": "2026-01-29T10:30:00Z"
  }
}
```

### HTTP Status Codes

| Code | Meaning | Usage |
|------|---------|-------|
| 200 | OK | Successful request |
| 201 | Created | Resource created successfully |
| 400 | Bad Request | Invalid request parameters |
| 401 | Unauthorized | Missing or invalid API key |
| 404 | Not Found | Resource does not exist |
| 422 | Unprocessable Entity | Validation error |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Unexpected server error |
| 503 | Service Unavailable | Service temporarily down |

---

## Rate Limiting

**Limits**:
- Default: 1000 requests/hour per IP
- Health checks: Unlimited
- Webhook endpoints: 1000 requests/hour

**Headers**:
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 847
X-RateLimit-Reset: 1706529600
```

**Rate Limit Exceeded Response**:
```json
{
  "status": "error",
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "Too many requests. Please try again in 3600 seconds.",
    "retry_after": 3600
  }
}
```

---

## Pagination

**Query Parameters**:
```
?page=1&page_size=50
```

**Response Format**:
```json
{
  "data": [...],
  "pagination": {
    "page": 1,
    "page_size": 50,
    "total_count": 1250,
    "total_pages": 25,
    "has_next": true,
    "has_prev": false
  }
}
```

---

## Versioning

**Current Version**: `v1`

**URL Structure**: `/api/v1/endpoint`

**Breaking Changes**: Will introduce new API version (`v2`) while maintaining `v1` for backward compatibility.

**Deprecation Policy**: Minimum 6 months notice before removing old API version.

---

## Testing APIs

### Using cURL

```bash
# Health check
curl https://quimbi-AI-brain-production.up.railway.app/health

# Get customer profile (with API key)
curl -H "X-API-Key: YOUR_KEY" \
    https://quimbi-AI-brain-production.up.railway.app/api/v1/customer/C-12345/profile

# Create ticket
curl -X POST \
    -H "Content-Type: application/json" \
    -H "X-API-Key: YOUR_KEY" \
    -d '{"customer_id":"cust_123","subject":"Test","description":"Test ticket"}' \
    https://quimbi-support-logic-production.up.railway.app/api/tickets
```

### Using Python

```python
import httpx

# AI Brain client
class AIBrainClient:
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.headers = {"X-API-Key": api_key}

    async def get_customer_profile(self, customer_id: str):
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/v1/customer/{customer_id}/profile",
                headers=self.headers
            )
            return response.json()

# Usage
client = AIBrainClient(
    base_url="https://quimbi-AI-brain-production.up.railway.app",
    api_key="YOUR_API_KEY"
)
profile = await client.get_customer_profile("C-12345")
```

---

## Related Documentation

- [Architecture](ARCHITECTURE.md) - System architecture overview
- [Development Workflow](DEVELOPMENT_WORKFLOW.md) - Git workflow and deployment
- [OpenAPI Specs](https://SERVICE.up.railway.app/docs) - Interactive API documentation

---

Last Updated: 2026-01-29
