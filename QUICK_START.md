# Quick Start: Support Backend Implementation

**Purpose**: Fast reference for starting Phase 2 implementation
**Estimated Time**: 2-3 weeks
**Prerequisites**: Docker, Python 3.11+, PostgreSQL, Redis

---

## Day 1: Repository Setup

### Step 1: Create Repository Structure

```bash
# Create new repository
mkdir quimbi-support-logic
cd quimbi-support-logic
git init

# Create directory structure
mkdir -p app/{api,services,models,schemas,core}
mkdir -p tests/{unit,integration}
mkdir -p alembic/versions

# Create files
touch app/__init__.py
touch app/main.py
touch app/core/{__init__.py,config.py,database.py,security.py}
touch app/api/{__init__.py,tickets.py,ai.py,webhooks.py,health.py}
touch app/services/{__init__.py,ticket_service.py,ai_brain_client.py,scoring_service.py}
touch app/models/{__init__.py,ticket.py}
touch app/schemas/{__init__.py,ticket.py,ai.py}
touch tests/{__init__.py,conftest.py}
touch tests/unit/test_ai_client.py
touch tests/integration/test_ticket_api.py
touch requirements.txt
touch .env.example
touch .gitignore
touch README.md
touch pytest.ini
touch docker-compose.yml
```

### Step 2: Create requirements.txt

```text
# Web framework
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
pydantic-settings==2.1.0

# Database
sqlalchemy==2.0.23
alembic==1.13.0
psycopg2-binary==2.9.9
asyncpg==0.29.0

# HTTP client (for AI Brain)
httpx==0.25.2

# Caching
redis==5.0.1

# Security
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6

# Testing
pytest==7.4.3
pytest-asyncio==0.21.1
pytest-cov==4.1.0
httpx==0.25.2

# Logging
python-json-logger==2.0.7

# Environment
python-dotenv==1.0.0
```

### Step 3: Create .env.example

```bash
# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/quimbi_tickets
REDIS_URL=redis://localhost:6379/1

# AI Brain Integration
AI_BRAIN_URL=http://localhost:8000
AI_BRAIN_API_KEY=your_admin_key_here

# Authentication
JWT_SECRET=your_jwt_secret_here
API_KEY=your_api_key_here

# External APIs (for webhooks)
GORGIAS_API_KEY=
GORGIAS_WEBHOOK_SECRET=
ZENDESK_API_KEY=
ZENDESK_WEBHOOK_SECRET=

# Features
ENABLE_AI_RECOMMENDATIONS=true
CACHE_TTL_SECONDS=300

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173

# Logging
LOG_LEVEL=INFO
JSON_LOGS=false
```

### Step 4: Install Dependencies

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

---

## Day 2-3: Core Infrastructure

### app/core/config.py

```python
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str
    REDIS_URL: str

    # AI Brain
    AI_BRAIN_URL: str = "http://localhost:8000"
    AI_BRAIN_API_KEY: str

    # Security
    API_KEY: str
    JWT_SECRET: str

    # External APIs
    GORGIAS_API_KEY: str = ""
    GORGIAS_WEBHOOK_SECRET: str = ""

    # Features
    ENABLE_AI_RECOMMENDATIONS: bool = True
    CACHE_TTL_SECONDS: int = 300

    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]

    # Logging
    LOG_LEVEL: str = "INFO"
    JSON_LOGS: bool = False

    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
```

### app/core/database.py

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.core.config import settings

engine = create_async_engine(settings.DATABASE_URL, echo=True)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)
Base = declarative_base()

async def get_db_session():
    async with async_session_maker() as session:
        yield session
```

### app/main.py

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import tickets, ai, webhooks, health
from app.core.config import settings

app = FastAPI(
    title="Quimbi Support Backend",
    description="Business logic layer for support ticketing",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/health", tags=["health"])
app.include_router(tickets.router, prefix="/api/tickets", tags=["tickets"])
app.include_router(ai.router, prefix="/api/ai", tags=["ai"])
app.include_router(webhooks.router, prefix="/webhooks", tags=["webhooks"])

@app.get("/")
async def root():
    return {
        "service": "Quimbi Support Backend",
        "version": "1.0.0",
        "status": "operational"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
```

### app/api/health.py

```python
from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def health_check():
    return {
        "status": "healthy",
        "service": "support-backend",
        "version": "1.0.0"
    }
```

---

## Day 4-5: AI Brain Client

### app/services/ai_brain_client.py

```python
import httpx
from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)

class AIBrainClient:
    """Client for interacting with AI Brain intelligence APIs."""

    def __init__(self, base_url: str, api_key: str, timeout: int = 30):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.client = httpx.AsyncClient(
            timeout=timeout,
            headers={"X-API-Key": api_key}
        )

    async def get_customer_intelligence(self, customer_id: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive customer intelligence."""
        try:
            response = await self.client.get(
                f"{self.base_url}/api/mcp/customer/{customer_id}"
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            logger.error(f"Failed to fetch customer intelligence: {e}")
            return None

    async def get_churn_risk(self, customer_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed churn risk analysis."""
        try:
            response = await self.client.get(
                f"{self.base_url}/api/customers/{customer_id}/churn-risk"
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            logger.error(f"Failed to fetch churn risk: {e}")
            return None

    async def generate_next_best_action(
        self,
        ticket_id: str,
        customer_id: str,
        messages: List[Dict[str, Any]],
        metadata: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Generate AI recommendations for a ticket."""
        try:
            response = await self.client.post(
                f"{self.base_url}/api/ai/next-best-action",
                json={
                    "ticket_id": ticket_id,
                    "customer_id": customer_id,
                    "messages": messages,
                    "metadata": metadata
                }
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            logger.error(f"Failed to generate next best action: {e}")
            return None

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
```

### Test it

```bash
# Terminal 1: Start AI Brain
cd ../quimbi-AI-brain
uvicorn backend.main:app --reload --port 8000

# Terminal 2: Test client
cd quimbi-support-logic
python -m pytest tests/unit/test_ai_client.py -v
```

---

## Week 2: Migrate Endpoints

### Copy Files from AI Brain

```bash
# From quimbi-AI-brain to quimbi-support-logic

# 1. Ticket models
cp ../quimbi-AI-brain/backend/models.py app/models/ticket.py
# Edit to keep only: Ticket, TicketMessage, TicketNote, TicketAIRecommendation

# 2. Ticket API
cp ../quimbi-AI-brain/backend/api/routers/tickets.py app/api/tickets.py
# Edit to use AIBrainClient instead of direct DB queries

# 3. Scoring service
cp ../quimbi-AI-brain/backend/services/scoring_service.py app/services/scoring_service.py

# 4. AI API
cp ../quimbi-AI-brain/backend/api/routers/ai.py app/api/ai.py
```

### Update Imports

In `app/api/tickets.py`, change:

```python
# OLD (AI Brain)
from backend.core.database import get_db_session
from backend.models import Ticket, TicketMessage, TicketNote

# NEW (Support Backend)
from app.core.database import get_db_session
from app.models.ticket import Ticket, TicketMessage, TicketNote
from app.services.ai_brain_client import AIBrainClient
```

### Update Customer Profile Fetching

```python
# OLD (AI Brain) - Direct DB query
async def get_customer_profile(customer_id: str, session):
    result = await session.execute(
        text("SELECT * FROM platform.customer_profiles WHERE customer_id = :customer_id"),
        {"customer_id": customer_id}
    )
    return result.fetchone()

# NEW (Support Backend) - Call AI Brain
async def get_customer_profile(customer_id: str, ai_client: AIBrainClient):
    return await ai_client.get_customer_intelligence(customer_id)
```

---

## Testing

### Run Tests

```bash
# Unit tests
pytest tests/unit/ -v

# Integration tests
pytest tests/integration/ -v

# Coverage report
pytest tests/ --cov=app --cov-report=html
open htmlcov/index.html
```

### Manual Testing

```bash
# Start Support Backend
uvicorn app.main:app --reload --port 8001

# Test health check
curl http://localhost:8001/health

# Test ticket creation (requires AI Brain running)
curl -X POST http://localhost:8001/api/tickets \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -d '{
    "customer_id": "shopify_123",
    "channel": "email",
    "subject": "Order question",
    "initial_message": "Where is my order?",
    "author_name": "Jane Doe",
    "author_email": "jane@example.com"
  }'

# Test ticket listing
curl http://localhost:8001/api/tickets?status=open \
  -H "X-API-Key: your_api_key"
```

---

## Database Setup

### Create Database

```bash
# Create PostgreSQL database
createdb quimbi_tickets

# Or via psql
psql -U postgres
CREATE DATABASE quimbi_tickets;
```

### Initialize Alembic

```bash
# Initialize Alembic
alembic init alembic

# Edit alembic.ini
# sqlalchemy.url = postgresql+asyncpg://user:pass@localhost:5432/quimbi_tickets

# Create first migration
alembic revision --autogenerate -m "Create tickets tables"

# Run migration
alembic upgrade head
```

---

## Docker Compose (Optional)

### docker-compose.yml

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: quimbi_tickets
      POSTGRES_USER: quimbi
      POSTGRES_PASSWORD: quimbi123
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  support-backend:
    build: .
    ports:
      - "8001:8001"
    environment:
      DATABASE_URL: postgresql+asyncpg://quimbi:quimbi123@postgres:5432/quimbi_tickets
      REDIS_URL: redis://redis:6379/1
      AI_BRAIN_URL: http://host.docker.internal:8000
      AI_BRAIN_API_KEY: ${AI_BRAIN_API_KEY}
    depends_on:
      - postgres
      - redis

volumes:
  postgres_data:
```

### Start Services

```bash
docker-compose up -d
```

---

## Deployment (Railway)

### Create New Service

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Create new project
railway init

# Add PostgreSQL
railway add postgresql

# Add Redis
railway add redis

# Deploy
railway up
```

### Environment Variables (Railway)

Set in Railway dashboard:
- `DATABASE_URL` (auto-configured)
- `REDIS_URL` (auto-configured)
- `AI_BRAIN_URL` (URL of AI Brain service)
- `AI_BRAIN_API_KEY`
- `API_KEY`
- `JWT_SECRET`

---

## Debugging

### Enable Verbose Logging

```bash
# In .env
LOG_LEVEL=DEBUG

# Or at runtime
LOG_LEVEL=DEBUG uvicorn app.main:app --reload --port 8001
```

### Check AI Brain Connection

```python
# Test script: test_connection.py
import asyncio
from app.services.ai_brain_client import AIBrainClient
from app.core.config import settings

async def test_connection():
    client = AIBrainClient(
        base_url=settings.AI_BRAIN_URL,
        api_key=settings.AI_BRAIN_API_KEY
    )

    print("Testing AI Brain connection...")
    result = await client.get_customer_intelligence("test_customer")
    print(f"Result: {result}")

    await client.close()

if __name__ == "__main__":
    asyncio.run(test_connection())
```

```bash
python test_connection.py
```

---

## Common Issues

### Issue 1: "Connection refused" to AI Brain
**Solution**: Make sure AI Brain is running on port 8000

```bash
cd ../quimbi-AI-brain
uvicorn backend.main:app --reload --port 8000
```

### Issue 2: Database connection error
**Solution**: Check DATABASE_URL format

```bash
# Correct format
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/dbname
```

### Issue 3: Import errors
**Solution**: Add project root to PYTHONPATH

```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Issue 4: Alembic can't find models
**Solution**: Import all models in `alembic/env.py`

```python
from app.models.ticket import Base
target_metadata = Base.metadata
```

---

## Checklist

### Day 1-2: Setup ✓
- [ ] Create repository structure
- [ ] Install dependencies
- [ ] Create configuration files
- [ ] Set up database connection
- [ ] Create main.py with FastAPI app
- [ ] Test health check endpoint

### Day 3-5: AI Client ✓
- [ ] Implement AIBrainClient
- [ ] Add unit tests
- [ ] Test connection to AI Brain
- [ ] Handle errors gracefully

### Week 2: Migration ✓
- [ ] Copy ticket models from AI Brain
- [ ] Copy ticket API endpoints
- [ ] Update imports
- [ ] Replace direct DB queries with AI client calls
- [ ] Add database migrations
- [ ] Test all endpoints

### Week 2-3: Testing ✓
- [ ] Write unit tests (80% coverage)
- [ ] Write integration tests (60% coverage)
- [ ] Load test (1000 req/min)
- [ ] Manual testing

### Week 3: Deployment ✓
- [ ] Deploy to Railway staging
- [ ] Test end-to-end flows
- [ ] Monitor for errors
- [ ] Deploy to production

---

## Resources

### Documentation
- [ARCHITECTURE_INTEGRATION.md](ARCHITECTURE_INTEGRATION.md) - Full architecture
- [MIGRATION_PLAN.md](MIGRATION_PLAN.md) - Detailed migration plan
- [SESSION_SUMMARY.md](SESSION_SUMMARY.md) - High-level summary

### External Docs
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Async](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [Railway Documentation](https://docs.railway.app/)

---

## Support

If you get stuck:
1. Check the detailed migration plan: [MIGRATION_PLAN.md](MIGRATION_PLAN.md)
2. Review architecture: [ARCHITECTURE_INTEGRATION.md](ARCHITECTURE_INTEGRATION.md)
3. Check AI Brain code for reference: `../quimbi-AI-brain/backend/`

---

**Good luck! 🚀**

Estimated time to complete Phase 2: **2-3 weeks**
