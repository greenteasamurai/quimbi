# Q_1.0 System Upgrade Proposal
**Date:** 2026-01-26
**Scope:** Comprehensive system review and upgrade recommendations
**Scale:** 90K customers, production-ready infrastructure

---

## Executive Summary

After comprehensive analysis of the Q_1.0 ecosystem (quimbi-AI-brain + quimbi-support-logic), this proposal identifies **24 upgrade opportunities** across 7 categories:

1. **Security & Dependencies** (CRITICAL) - 2 critical CVEs requiring immediate action
2. **Architecture** - 5 improvements to scalability and maintainability
3. **DevOps & Deployment** - 6 enhancements to deployment and CI/CD
4. **Monitoring & Observability** - 4 gaps in production visibility
5. **Performance** - 3 optimizations for 90K scale
6. **Code Quality** - 2 improvements to maintainability
7. **Missing Features** - 2 gaps from infrastructure audit

**Priority Distribution:**
- **CRITICAL** (Immediate): 2 items
- **HIGH** (1-2 weeks): 8 items
- **MEDIUM** (1-2 months): 10 items
- **LOW** (Future): 4 items

---

## Category 1: Security & Dependencies (CRITICAL)

### 1.1 Critical CVE Remediation ⚠️ **IMMEDIATE ACTION REQUIRED**

**Priority:** CRITICAL
**Effort:** Low (2-4 hours)
**Risk:** High (Active exploitation in wild)

#### Problem:
- **aiohttp 3.9.1** has CVE-2024-23334 (CVSS 7.5 - HIGH)
  - Path traversal vulnerability allowing unauthorized file access
  - Actively exploited by ransomware group 'ShadowSyndicate'
  - Multiple additional CVEs: CVE-2024-30251, CVE-2024-23829, CVE-2024-27306

#### Solution:
```bash
# Update requirements.txt
aiohttp==3.10.15  # Changed from 3.9.1
```

**Testing Required:**
- Verify async HTTP clients still work
- Test event publishing (if using aiohttp)
- Check integration tests

**Timeline:** Deploy within 24-48 hours

---

### 1.2 Cryptography Library Upgrade ⚠️

**Priority:** HIGH
**Effort:** Medium (1-2 days including testing)
**Risk:** Medium (2+ years outdated)

#### Problem:
- **cryptography 41.0.7** (Oct 2023) → Latest is 46.0.3 (Jan 2026)
- Missing 2+ years of security patches
- CVEs in versions 2.5-41.0.3 (TLS timing attacks, memory corruption)

#### Solution:
```bash
# Update requirements.txt
cryptography==46.0.3  # Changed from 41.0.7
```

**Breaking Changes:** Review changelog for API changes in 42.x-46.x series

**Testing Required:**
- PII hashing service (backend/services/pii_hash.py)
- Encryption utilities (backend/core/encryption.py)
- JWT token generation/validation
- TLS connections

**Timeline:** Week 1-2

---

### 1.3 Framework & Core Dependencies Upgrade

**Priority:** HIGH
**Effort:** Medium (3-5 days)
**Risk:** Low-Medium

#### Upgrades:

| Package | Current | Target | Notes |
|---------|---------|--------|-------|
| fastapi | 0.115.9 | 0.128.0 | Security fixes, new features |
| uvicorn | 0.32.1 | 0.40.0 | Performance improvements |
| pydantic | 2.11.7 | 2.12.5 | Bug fixes |
| sqlalchemy | 2.0.23 | 2.0.36 | Performance & bug fixes |
| redis | 5.0.1 | 7.1.0 | Major version jump - test thoroughly |
| celery | 5.3.4 | 5.6.0 | Bug fixes |
| alembic | 1.12.1 | 1.18.1 | Migration improvements |
| psycopg2-binary | 2.9.9 | 2.9.11 | Security patches |

**Implementation:**
```bash
# Create requirements-upgraded.txt with new versions
# Test in development environment
# Deploy to staging
# Monitor for 48 hours
# Deploy to production
```

**Timeline:** Week 2-3

---

### 1.4 NumPy 2.0 Migration (Planned)

**Priority:** MEDIUM (EOL but functional)
**Effort:** HIGH (1-2 weeks)
**Risk:** HIGH (Major breaking changes)

#### Problem:
- NumPy 1.26.2 (EOL - End of Life)
- No longer receiving security patches
- NumPy 2.0 has significant breaking changes

#### Solution:
**Staged approach:**
1. **Q1 2026:** Create NumPy 2.0 compatibility branch
2. **Q2 2026:** Test all ML pipelines (clustering, feature extraction)
3. **Q2 2026:** Update scikit-learn, pandas to NumPy 2.0 compatible versions
4. **Q3 2026:** Deploy to production

**Affected Code:**
- [backend/segmentation/](quimbi-AI-brain/backend/segmentation/) - All clustering logic
- [backend/ml/](quimbi-AI-brain/backend/ml/) - Feature extraction
- [scripts/generate_l1_l2_l3_archetypes.py](quimbi-AI-brain/scripts/generate_l1_l2_l3_archetypes.py)

**Timeline:** Q2-Q3 2026 (non-urgent, plan ahead)

---

## Category 2: Architecture Improvements

### 2.1 Implement Read Replicas for Database ⭐

**Priority:** MEDIUM (at 200K+ customers)
**Effort:** Medium (3-5 days)
**Benefit:** 3-5x read performance improvement

#### Current State:
- Single PostgreSQL instance handles all reads + writes
- At 90K customers, still healthy
- Will bottleneck at 200K-300K customers

#### Solution:
Implement read replica routing for query-heavy operations:

**File:** [backend/core/database.py](quimbi-AI-brain/backend/core/database.py)

```python
# Add read replica engine
READ_REPLICA_URL = os.getenv("DATABASE_READ_REPLICA_URL", DATABASE_URL)

if READ_REPLICA_URL != DATABASE_URL:
    read_replica_engine = create_async_engine(
        READ_REPLICA_URL,
        pool_size=DB_POOL_SIZE,
        max_overflow=DB_MAX_OVERFLOW,
        pool_pre_ping=DB_POOL_PRE_PING
    )
    logger.info("✅ Read replica configured")
else:
    read_replica_engine = engine
    logger.info("ℹ️  No read replica - using primary for all queries")

# Session makers
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession)  # Read/write
AsyncSessionRead = async_sessionmaker(read_replica_engine, class_=AsyncSession)  # Read-only

# Dependency for read-only operations
async def get_db_read():
    async with AsyncSessionRead() as session:
        yield session
```

**Usage:**
```python
# In routers - use get_db_read for search, analytics
@router.get("/customers/search")
async def search_customers(db: AsyncSession = Depends(get_db_read)):
    # Routes to read replica
    pass

# Use get_db for writes
@router.post("/customers")
async def create_customer(db: AsyncSession = Depends(get_db)):
    # Routes to primary
    pass
```

**When to Implement:** When primary DB CPU >60% from read queries

**Cost:** +$100-200/month for replica instance

**Timeline:** Before reaching 150K customers

---

### 2.2 Separate Redis Instances for Cache vs Broker

**Priority:** MEDIUM (at 300K+ customers)
**Effort:** Low (1-2 days)
**Benefit:** Improved reliability, independent scaling

#### Current State:
- Single Redis instance for cache + Celery broker
- [backend/cache/redis_cache.py](quimbi-AI-brain/backend/cache/redis_cache.py) + [backend/workers/celery_app.py](quimbi-AI-brain/backend/workers/celery_app.py) share instance
- Cache evictions could affect task queue

#### Solution:
```python
# backend/cache/redis_cache.py
REDIS_CACHE_URL = os.getenv("REDIS_CACHE_URL", "redis://localhost:6379/0")

# backend/workers/celery_app.py
REDIS_BROKER_URL = os.getenv("REDIS_BROKER_URL", "redis://localhost:6379/1")
```

**Configuration:**
```yaml
Redis Cache:
  Memory: 4GB
  Eviction: allkeys-lru
  Persistence: None

Redis Broker:
  Memory: 2GB
  Eviction: noeviction  # CRITICAL: Never evict tasks
  Persistence: AOF (append-only file)
```

**Cost:** +$30-50/month for second instance

**Timeline:** Before reaching 300K customers

---

### 2.3 Implement Event-Driven Architecture for Customer Updates ⭐

**Priority:** HIGH
**Effort:** Medium (5-7 days)
**Benefit:** Decoupled services, async processing

#### Current Gap:
Vector updates, search reindexing, and cache invalidation are tightly coupled

#### Solution:
Use Redis Streams (already implemented!) for all customer state changes:

**Create unified event bus:**
```python
# When customer is updated
await publisher.publish_customer_updated(
    customer_id=customer_id,
    changes={"email": "new@example.com"},
    source=EventSource.API
)

# Consumers automatically:
# 1. Update vector (backend/workers/tasks.py::update_customer_vector)
# 2. Reindex search (backend/workers/tasks.py::reindex_customer_search)
# 3. Invalidate cache (new consumer)
# 4. Trigger AI re-profiling (new consumer)
```

**New Consumers Needed:**
```python
# backend/services/events/consumers/cache_invalidator.py
async def cache_invalidation_consumer():
    """Invalidate cache when customer updated"""
    async for event in consumer.consume("customer.updated"):
        await cache.delete(f"customer:{event.customer_id}:*")
        await consumer.acknowledge(event.message_id)

# backend/services/events/consumers/ai_profiler.py
async def ai_profiling_consumer():
    """Re-calculate AI insights when customer updated"""
    async for event in consumer.consume("customer.updated"):
        if significant_change(event.changes):
            await AIService.profile_customer(event.customer_id)
```

**Timeline:** Week 3-4

---

### 2.4 Add API Versioning

**Priority:** MEDIUM
**Effort:** Low (2-3 days)
**Benefit:** Breaking changes without downtime

#### Current State:
All endpoints at `/api/mcp/*` with no versioning

#### Solution:
```python
# backend/main.py
app.include_router(customers_router, prefix="/api/v1/customers", tags=["customers-v1"])
app.include_router(mcp_router, prefix="/api/v2/mcp", tags=["mcp-v2"])

# Maintain v1 for backward compatibility
app.include_router(customers_router_v1, prefix="/api/v1/customers", tags=["customers-v1-legacy"])
```

**Implementation Plan:**
1. Create `/api/v1/` namespace for all current endpoints
2. Maintain `/api/mcp/` as alias to v1 (deprecated)
3. New features go to `/api/v2/`
4. Add deprecation headers to v1:
   ```python
   response.headers["X-API-Version"] = "v1"
   response.headers["X-API-Deprecated"] = "Use /api/v2/"
   ```

**Timeline:** Week 4-5

---

### 2.5 Implement Circuit Breaker for External APIs

**Priority:** MEDIUM
**Effort:** Medium (3-4 days)
**Benefit:** Graceful degradation, prevent cascade failures

#### Current Gap:
No circuit breaker for Anthropic, Shopify, Gorgias API calls

#### Solution:
Use `tenacity` (already in dependencies!) with circuit breaker pattern:

```python
# backend/integrations/circuit_breaker.py
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log
)
import logging

logger = logging.getLogger(__name__)

# Circuit breaker state
class CircuitBreaker:
    def __init__(self, failure_threshold=5, timeout=60):
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
        self.last_failure_time = None

    def call(self, func, *args, **kwargs):
        if self.state == "OPEN":
            if time.time() - self.last_failure_time > self.timeout:
                self.state = "HALF_OPEN"
            else:
                raise CircuitBreakerOpenError(f"{func.__name__} circuit breaker is OPEN")

        try:
            result = func(*args, **kwargs)
            if self.state == "HALF_OPEN":
                self.state = "CLOSED"
                self.failure_count = 0
            return result
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()

            if self.failure_count >= self.failure_threshold:
                self.state = "OPEN"
                logger.error(f"Circuit breaker OPEN for {func.__name__}")

            raise

# Usage
anthropic_breaker = CircuitBreaker(failure_threshold=5, timeout=60)

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type(AnthropicAPIError)
)
async def call_anthropic_with_retry(prompt: str):
    return anthropic_breaker.call(anthropic_client.messages.create, ...)
```

**Affected Services:**
- [backend/services/ai_service.py](quimbi-AI-brain/backend/services/ai_service.py) - Anthropic calls
- [quimbi-support-logic/app/integrations/](quimbi-support-logic/app/integrations/) - Shopify, Gorgias

**Timeline:** Week 5-6

---

## Category 3: DevOps & Deployment

### 3.1 Add Docker Compose for Local Development ⭐

**Priority:** HIGH
**Effort:** Low (1 day)
**Benefit:** Consistent dev environment, onboarding speed

#### Current State:
- No docker-compose.yml
- Developers must manually install PostgreSQL, Redis, Python
- Inconsistent local environments

#### Solution:
```yaml
# docker-compose.yml (root of Q_1.0)
version: '3.8'

services:
  postgres:
    image: ankane/pgvector:latest
    environment:
      POSTGRES_DB: segmentation
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    command: redis-server --maxmemory 2gb --maxmemory-policy allkeys-lru

  ai-brain:
    build: ./quimbi-AI-brain
    environment:
      DATABASE_URL: postgresql+asyncpg://postgres:postgres@postgres:5432/segmentation
      REDIS_URL: redis://redis:6379/0
      ADMIN_KEY: test-admin-key-local
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - redis
    volumes:
      - ./quimbi-AI-brain:/app
    command: uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

  support-logic:
    build: ./quimbi-support-logic
    environment:
      DATABASE_URL: postgresql://postgres:postgres@postgres:5432/segmentation
      REDIS_URL: redis://redis:6379/1
    ports:
      - "8001:8000"
    depends_on:
      - postgres
      - redis
      - ai-brain

  celery-worker:
    build: ./quimbi-AI-brain
    environment:
      DATABASE_URL: postgresql+asyncpg://postgres:postgres@postgres:5432/segmentation
      REDIS_URL: redis://redis:6379/0
    depends_on:
      - postgres
      - redis
    command: celery -A backend.workers.celery_app worker --loglevel=info

  celery-beat:
    build: ./quimbi-AI-brain
    environment:
      DATABASE_URL: postgresql+asyncpg://postgres:postgres@postgres:5432/segmentation
      REDIS_URL: redis://redis:6379/0
    depends_on:
      - postgres
      - redis
    command: celery -A backend.workers.celery_app beat --loglevel=info

volumes:
  postgres_data:
```

**Usage:**
```bash
# Start entire stack
docker-compose up -d

# View logs
docker-compose logs -f ai-brain

# Run migrations
docker-compose exec ai-brain alembic upgrade head

# Stop
docker-compose down
```

**Timeline:** Week 1

---

### 3.2 Implement CI/CD Pipeline

**Priority:** HIGH
**Effort:** Medium (2-3 days)
**Benefit:** Automated testing, deployment

#### Current State:
- No CI/CD configuration
- Manual testing before deployment
- No automated security scanning

#### Solution:
**Create `.github/workflows/ci.yml`:**

```yaml
name: CI/CD Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: ankane/pgvector:latest
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
      redis:
        image: redis:7-alpine
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
          cache: 'pip'

      - name: Install dependencies
        run: |
          pip install -r quimbi-AI-brain/requirements.txt
          pip install pytest pytest-asyncio pytest-cov

      - name: Run migrations
        env:
          DATABASE_URL: postgresql+asyncpg://postgres:postgres@localhost:5432/postgres
        run: |
          cd quimbi-AI-brain
          alembic upgrade head

      - name: Run tests
        env:
          DATABASE_URL: postgresql+asyncpg://postgres:postgres@localhost:5432/postgres
          REDIS_URL: redis://localhost:6379/0
        run: |
          cd quimbi-AI-brain
          pytest tests/ --cov=backend --cov-report=xml

      - name: Upload coverage
        uses: codecov/codecov-action@v4
        with:
          file: ./quimbi-AI-brain/coverage.xml

  security-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Run Snyk security scan
        uses: snyk/actions/python-3.11@master
        env:
          SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}
        with:
          args: --severity-threshold=high

      - name: Run Trivy vulnerability scanner
        uses: aquasecurity/trivy-action@master
        with:
          scan-type: 'fs'
          scan-ref: 'quimbi-AI-brain'
          severity: 'CRITICAL,HIGH'

  deploy:
    needs: [test, security-scan]
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Deploy to Railway
        run: |
          # Railway deployment logic
          echo "Deploying to production..."
```

**Timeline:** Week 2

---

### 3.3 Add Health Check Endpoints with Dependencies

**Priority:** MEDIUM
**Effort:** Low (1 day)
**Benefit:** Better monitoring, faster incident detection

#### Current State:
[backend/api/routers/health.py](quimbi-AI-brain/backend/api/routers/health.py) has basic health check

#### Enhancement:
```python
# backend/api/routers/health.py
@router.get("/health/detailed", status_code=200)
async def health_check_detailed(db: AsyncSession = Depends(get_db)):
    """Detailed health check including dependencies"""
    health = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
        "checks": {}
    }

    # Database check
    try:
        await db.execute(text("SELECT 1"))
        health["checks"]["database"] = {"status": "healthy", "latency_ms": 5}
    except Exception as e:
        health["checks"]["database"] = {"status": "unhealthy", "error": str(e)}
        health["status"] = "degraded"

    # Redis check
    try:
        await cache.client.ping()
        health["checks"]["redis"] = {"status": "healthy"}
    except Exception as e:
        health["checks"]["redis"] = {"status": "unhealthy", "error": str(e)}
        health["status"] = "degraded"

    # pgvector check
    try:
        result = await db.execute(text("SELECT COUNT(*) FROM customer_behavior_vectors"))
        count = result.scalar()
        health["checks"]["pgvector"] = {"status": "healthy", "vectors": count}
    except Exception as e:
        health["checks"]["pgvector"] = {"status": "unhealthy", "error": str(e)}

    # Celery check
    try:
        inspector = celery_app.control.inspect()
        stats = inspector.stats()
        health["checks"]["celery"] = {
            "status": "healthy" if stats else "unhealthy",
            "workers": len(stats) if stats else 0
        }
    except Exception as e:
        health["checks"]["celery"] = {"status": "unknown", "error": str(e)}

    return health

@router.get("/health/liveness")
async def liveness():
    """Kubernetes liveness probe - is process running?"""
    return {"status": "alive"}

@router.get("/health/readiness")
async def readiness(db: AsyncSession = Depends(get_db)):
    """Kubernetes readiness probe - can handle traffic?"""
    try:
        await db.execute(text("SELECT 1"))
        return {"status": "ready"}
    except Exception:
        raise HTTPException(status_code=503, detail="Not ready")
```

**Timeline:** Week 2

---

### 3.4 Implement Blue-Green Deployment Strategy

**Priority:** LOW (Future)
**Effort:** High (1-2 weeks)
**Benefit:** Zero-downtime deployments

#### Current State:
Single deployment environment, downtime during updates

#### Solution:
Use Railway's multiple environments + load balancer:

```yaml
# railway.json
{
  "environments": {
    "production-blue": {
      "branch": "main",
      "healthcheck": "/health/readiness"
    },
    "production-green": {
      "branch": "main",
      "healthcheck": "/health/readiness"
    }
  }
}
```

**Deployment Process:**
1. Deploy to inactive environment (e.g., green)
2. Run smoke tests
3. Switch traffic to green
4. Monitor for 15 minutes
5. If issues, instant rollback to blue
6. If healthy, blue becomes standby

**Timeline:** Q2 2026 (after CI/CD is stable)

---

### 3.5 Add Environment-Specific Configuration

**Priority:** MEDIUM
**Effort:** Low (1 day)
**Benefit:** Better environment management

#### Current State:
Single .env file, manual configuration changes

#### Solution:
```python
# backend/core/settings.py
from pydantic_settings import BaseSettings
from typing import Literal

class Settings(BaseSettings):
    # Environment
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"

    # Database
    DATABASE_URL: str
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 5

    # Redis
    REDIS_CACHE_URL: str
    REDIS_BROKER_URL: str

    # API
    ADMIN_KEY: str
    API_RATE_LIMIT: str = "100/minute"

    # Features
    ENABLE_PROMETHEUS_METRICS: bool = False
    ENABLE_SALES_SYNC: bool = False
    SKIP_DATA_LOAD: bool = False

    # Logging
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    JSON_LOGS: bool = False

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

# Create settings instance
settings = Settings()

# Environment-specific overrides
if settings.ENVIRONMENT == "production":
    settings.DB_POOL_SIZE = 20
    settings.JSON_LOGS = True
    settings.LOG_LEVEL = "WARNING"
```

**Environment files:**
```bash
.env.development
.env.staging
.env.production
```

**Timeline:** Week 3

---

### 3.6 Add Database Backup & Restore Automation

**Priority:** MEDIUM
**Effort:** Low (2 days)
**Benefit:** Disaster recovery, peace of mind

#### Current State:
Manual backups via Railway dashboard

#### Solution:
```python
# scripts/backup_database.py
import subprocess
import boto3
from datetime import datetime
import os

def backup_database():
    """
    Automated daily database backup to S3

    Run via Celery Beat daily at 3 AM UTC
    """
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    backup_file = f"/tmp/quimbi_backup_{timestamp}.sql.gz"

    # Create backup
    subprocess.run([
        "pg_dump",
        os.getenv("DATABASE_URL"),
        "-f", backup_file,
        "--format=custom",
        "--compress=9"
    ], check=True)

    # Upload to S3
    s3 = boto3.client('s3')
    s3.upload_file(
        backup_file,
        "quimbi-backups",
        f"daily/{timestamp}.sql.gz"
    )

    # Cleanup local file
    os.remove(backup_file)

    logger.info(f"✅ Database backup completed: {timestamp}")

# Add to Celery Beat schedule
# backend/workers/beat_schedule.py
CELERYBEAT_SCHEDULE = {
    **CELERYBEAT_SCHEDULE,
    "daily-database-backup": {
        "task": "backup_database",
        "schedule": crontab(hour=3, minute=0),  # 3 AM UTC daily
        "options": {"queue": "maintenance"}
    }
}
```

**Timeline:** Week 4

---

## Category 4: Monitoring & Observability

### 4.1 Enable Prometheus Metrics in Production ⭐

**Priority:** HIGH
**Effort:** Low (1 day)
**Benefit:** Production visibility, SLO tracking

#### Current State:
Prometheus metrics implemented but disabled (`ENABLE_PROMETHEUS_METRICS=false`)

#### Solution:
```bash
# Enable in production .env
ENABLE_PROMETHEUS_METRICS=true
```

**Add Grafana dashboards:**
```yaml
# grafana/dashboards/api-performance.json
{
  "title": "Q_1.0 API Performance",
  "panels": [
    {
      "title": "Request Rate",
      "targets": [
        "rate(http_requests_total[5m])"
      ]
    },
    {
      "title": "Response Latency (p50, p95, p99)",
      "targets": [
        "histogram_quantile(0.50, http_request_duration_seconds)",
        "histogram_quantile(0.95, http_request_duration_seconds)",
        "histogram_quantile(0.99, http_request_duration_seconds)"
      ]
    },
    {
      "title": "Error Rate",
      "targets": [
        "rate(http_requests_total{status_code=~\"5..\"}[5m])"
      ]
    },
    {
      "title": "Database Query Performance",
      "targets": [
        "histogram_quantile(0.95, db_query_duration_seconds)"
      ]
    },
    {
      "title": "Cache Hit Rate",
      "targets": [
        "cache_hit_rate"
      ]
    }
  ]
}
```

**Setup Prometheus + Grafana:**
```yaml
# docker-compose.monitoring.yml
services:
  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'

  grafana:
    image: grafana/grafana:latest
    ports:
      - "3001:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana_data:/var/lib/grafana
      - ./grafana/dashboards:/etc/grafana/provisioning/dashboards
```

**Timeline:** Week 2

---

### 4.2 Add Structured Logging with Correlation IDs

**Priority:** MEDIUM
**Effort:** Low (1 day)
**Benefit:** Easier debugging, request tracing

#### Current State:
Structured logging exists but not fully utilized

#### Enhancement:
```python
# backend/middleware/logging_config.py
import uuid
from contextvars import ContextVar

# Correlation ID context
correlation_id_ctx: ContextVar[str] = ContextVar('correlation_id', default=None)

def correlation_id_middleware(request: Request, call_next):
    """Add correlation ID to all requests"""
    correlation_id = request.headers.get('X-Correlation-ID', str(uuid.uuid4()))
    correlation_id_ctx.set(correlation_id)

    response = await call_next(request)
    response.headers['X-Correlation-ID'] = correlation_id
    return response

# Update logger formatter to include correlation ID
# All log messages automatically include correlation_id field
logger.info("Processing customer", extra={
    "customer_id": 123,
    "operation": "vector_update",
    "correlation_id": correlation_id_ctx.get()
})
```

**Timeline:** Week 3

---

### 4.3 Implement Error Tracking (Sentry)

**Priority:** MEDIUM
**Effort:** Low (1 day)
**Benefit:** Automatic error reporting, stack traces

#### Current State:
No error tracking beyond logs

#### Solution:
```bash
pip install sentry-sdk[fastapi]
```

```python
# backend/main.py
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

if os.getenv("SENTRY_DSN"):
    sentry_sdk.init(
        dsn=os.getenv("SENTRY_DSN"),
        environment=os.getenv("ENVIRONMENT", "development"),
        traces_sample_rate=0.1,  # 10% performance monitoring
        profiles_sample_rate=0.1,  # 10% profiling
        integrations=[
            FastApiIntegration(),
        ],
        before_send=filter_sensitive_data,  # Custom data scrubbing
    )
```

**Cost:** Free tier (5K errors/month) or $26/month (Sentry Team plan)

**Timeline:** Week 3

---

### 4.4 Add APM (Application Performance Monitoring)

**Priority:** LOW (Future)
**Effort:** Low (1 day)
**Benefit:** Detailed performance traces

#### Current State:
No APM, only Prometheus metrics

#### Solution Options:
1. **DataDog APM** - $31/host/month (full-featured)
2. **New Relic APM** - $25/host/month (full-featured)
3. **Elastic APM** - Open source (self-hosted)
4. **Grafana Tempo** - Open source (self-hosted)

**Recommendation:** Start with Sentry Performance Monitoring (included in Team plan)

**Timeline:** Q2 2026

---

## Category 5: Performance Optimizations

### 5.1 Implement Query Result Caching ⭐

**Priority:** HIGH
**Effort:** Low (2-3 days)
**Benefit:** 5-10x faster for repeated queries

#### Current State:
Redis cache used for customer profiles, but not query results

#### Solution:
```python
# backend/api/routers/customers.py
from functools import wraps
from hashlib import md5

def cache_query_result(ttl: int = 300):
    """Decorator to cache query results"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Generate cache key from function name + args
            cache_key = f"query:{func.__name__}:{md5(str(kwargs).encode()).hexdigest()}"

            # Try cache first
            cached = await cache.get(cache_key)
            if cached:
                return cached

            # Execute query
            result = await func(*args, **kwargs)

            # Cache result
            await cache.set(cache_key, result, ttl=ttl)

            return result
        return wrapper
    return decorator

# Usage
@router.get("/customers/search")
@cache_query_result(ttl=300)  # Cache for 5 minutes
async def search_customers(q: str, db: AsyncSession = Depends(get_db)):
    results = await SearchService.search_customers(q, db, limit=20)
    return results
```

**Apply to:**
- Search queries (5 min TTL)
- Analytics aggregations (30 min TTL)
- Archetype lookups (1 hour TTL)
- Segment lists (15 min TTL)

**Timeline:** Week 2-3

---

### 5.2 Add Database Query Optimization

**Priority:** MEDIUM
**Effort:** Medium (3-5 days)
**Benefit:** 2-3x faster queries

#### Current State:
No query performance monitoring beyond Prometheus metrics

#### Solution:
**Enable pg_stat_statements:**
```sql
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

-- Find slow queries
SELECT
    query,
    calls,
    total_exec_time,
    mean_exec_time,
    max_exec_time
FROM pg_stat_statements
WHERE mean_exec_time > 100  -- Queries averaging >100ms
ORDER BY total_exec_time DESC
LIMIT 20;
```

**Add missing indexes:**
```sql
-- Analyze table for missing indexes
SELECT
    schemaname,
    tablename,
    attname,
    n_distinct,
    correlation
FROM pg_stats
WHERE tablename = 'fact_customer_current'
AND n_distinct > 100  -- High cardinality columns need indexes
AND correlation < 0.1;  -- Low correlation = random access pattern

-- Example: Add index if email lookups are slow
CREATE INDEX CONCURRENTLY idx_customer_email
ON fact_customer_current(email)
WHERE email IS NOT NULL;
```

**Create query optimization script:**
```python
# scripts/optimize_queries.py
async def analyze_slow_queries():
    """Find and optimize slow queries"""
    async with get_db_session() as session:
        result = await session.execute(text("""
            SELECT query, mean_exec_time, calls
            FROM pg_stat_statements
            WHERE mean_exec_time > 100
            ORDER BY total_exec_time DESC
            LIMIT 20
        """))

        for row in result:
            logger.warning(f"Slow query: {row.query} (avg: {row.mean_exec_time}ms)")
```

**Timeline:** Week 4-5

---

### 5.3 Implement Connection Pooling for Redis

**Priority:** MEDIUM
**Effort:** Low (1 day)
**Benefit:** Reduced connection overhead

#### Current State:
[backend/cache/redis_cache.py](quimbi-AI-brain/backend/cache/redis_cache.py) creates new connections

#### Solution:
```python
# backend/cache/redis_cache.py
from redis.asyncio import ConnectionPool

class RedisCache:
    def __init__(self):
        self.pool = ConnectionPool.from_url(
            REDIS_URL,
            max_connections=20,  # Pool size
            decode_responses=True
        )
        self.client = None

    async def connect(self):
        self.client = redis.Redis(connection_pool=self.pool)

    async def disconnect(self):
        await self.pool.disconnect()
```

**Timeline:** Week 3

---

## Category 6: Code Quality

### 6.1 Add Comprehensive Test Suite

**Priority:** MEDIUM
**Effort:** High (2-3 weeks)
**Benefit:** Confidence in deployments, catch regressions

#### Current State:
- Basic tests exist in [tests/](quimbi-AI-brain/tests/) but incomplete coverage
- No integration tests
- No load tests (locust added, but not run)

#### Solution:
**Target coverage: 80%**

```bash
# Run tests with coverage
pytest tests/ --cov=backend --cov-report=html --cov-report=term

# Coverage goals:
# - Services: 90% (backend/services/)
# - API routes: 80% (backend/api/routers/)
# - ML pipelines: 70% (backend/segmentation/, backend/ml/)
# - Utilities: 85% (backend/core/, backend/middleware/)
```

**Test types to add:**
1. **Unit tests** - All services, utilities
2. **Integration tests** - Database operations, API endpoints
3. **Load tests** - Use locust suite created in Phase 5
4. **E2E tests** - Critical user journeys

**Create test data factories:**
```python
# tests/factories.py
import factory
from backend.models.tenant import Customer

class CustomerFactory(factory.Factory):
    class Meta:
        model = Customer

    customer_id = factory.Sequence(lambda n: n)
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')
    email = factory.Faker('email')
    segment = factory.Faker('random_element', elements=['VIP', 'Standard', 'Churned'])
```

**Timeline:** Week 6-8

---

### 6.2 Add Pre-commit Hooks

**Priority:** LOW
**Effort:** Low (1 day)
**Benefit:** Code quality enforcement

#### Current State:
pre-commit in requirements.txt but not configured

#### Solution:
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.12.0
    hooks:
      - id: black
        language_version: python3.11

  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.1.7
    hooks:
      - id: ruff
        args: [--fix, --exit-non-zero-on-fix]

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.7.1
    hooks:
      - id: mypy
        additional_dependencies: [types-all]

  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
        args: ['--maxkb=1000']
      - id: detect-private-key

  - repo: https://github.com/PyCQA/bandit
    rev: 1.7.5
    hooks:
      - id: bandit
        args: [-ll, -r, backend/]
```

**Install:**
```bash
pre-commit install
```

**Timeline:** Week 4

---

## Category 7: Missing Features

### 7.1 Add API Documentation with OpenAPI/Swagger

**Priority:** MEDIUM
**Effort:** Low (1 day)
**Benefit:** Better API discovery, integration testing

#### Current State:
FastAPI auto-generates docs at `/docs` but not customized

#### Solution:
```python
# backend/main.py
app = FastAPI(
    title="Quimbi AI Brain API",
    description="""
    AI/ML backend for customer intelligence and behavioral segmentation.

    ## Features
    - **Customer Profiling**: Behavioral segmentation across 9 axes
    - **Vector Search**: Find similar customers
    - **Full-Text Search**: Search customers by name, email, tags
    - **Churn Prediction**: AI-powered churn risk scoring
    - **MCP Tools**: 6 AI agent tools

    ## Authentication
    All endpoints require `X-API-Key` header.

    Get your API key from your Quimbi account dashboard.
    """,
    version="1.0.0",
    contact={
        "name": "Quimbi Support",
        "email": "support@quimbi.com",
    },
    license_info={
        "name": "Proprietary",
    },
    openapi_tags=[
        {"name": "customers", "description": "Customer operations"},
        {"name": "search", "description": "Search and discovery"},
        {"name": "analytics", "description": "Analytics and reporting"},
        {"name": "mcp", "description": "MCP tools for AI agents"},
    ],
)

# Add examples to endpoints
@router.get(
    "/customers/{customer_id}",
    response_model=CustomerProfile,
    responses={
        200: {
            "description": "Customer found",
            "content": {
                "application/json": {
                    "example": {
                        "customer_id": 12345,
                        "email": "john@example.com",
                        "segment": "VIP",
                        "archetypes": {
                            "l1": "High Value Loyal",
                            "l2": "Premium Repeat Buyer",
                            "l3": "vip_repeat_premium_explorer"
                        }
                    }
                }
            }
        },
        404: {"description": "Customer not found"},
    },
)
async def get_customer(customer_id: int):
    pass
```

**Timeline:** Week 3

---

### 7.2 Implement Feature Flags

**Priority:** LOW (Future)
**Effort:** Medium (2-3 days)
**Benefit:** Gradual rollouts, A/B testing

#### Current State:
Environment variables used for feature toggles (SKIP_DATA_LOAD, ENABLE_SALES_SYNC)

#### Solution:
Use LaunchDarkly or simple Redis-based feature flags:

```python
# backend/core/feature_flags.py
import redis.asyncio as redis

class FeatureFlags:
    def __init__(self):
        self.client = redis.from_url(REDIS_URL)
        self.cache = {}

    async def is_enabled(self, flag: str, user_id: int = None) -> bool:
        """Check if feature is enabled for user"""
        # Check cache
        if flag in self.cache:
            return self.cache[flag]

        # Check Redis
        value = await self.client.get(f"feature_flag:{flag}")

        if value is None:
            # Default to disabled
            return False

        # Percentage rollout
        if ":" in value:
            percentage = int(value.split(":")[1])
            if user_id:
                return (user_id % 100) < percentage

        # Boolean flag
        return value.lower() == "true"

# Usage
feature_flags = FeatureFlags()

@router.get("/customers/{customer_id}")
async def get_customer(customer_id: int):
    if await feature_flags.is_enabled("new_profiling_algorithm", customer_id):
        # Use new algorithm for 10% of users
        profile = await new_profiling_service.profile_customer(customer_id)
    else:
        # Use old algorithm
        profile = await profiling_service.profile_customer(customer_id)
```

**Flags to implement:**
- `enable_vector_search_v2` - New vector algorithm rollout
- `enable_ai_insights` - AI-generated customer insights
- `enable_churn_prediction_v2` - Improved churn model
- `enable_new_search_ranking` - Updated FTS ranking

**Timeline:** Q2 2026

---

## Implementation Roadmap

### Week 1: Critical Security Fixes
- [ ] Upgrade aiohttp 3.9.1 → 3.10.15 (CRITICAL)
- [ ] Add docker-compose.yml for local dev
- [ ] Create Dockerfile for AI Brain

### Week 2-3: High Priority Upgrades
- [ ] Upgrade cryptography 41.0.7 → 46.0.3
- [ ] Upgrade FastAPI, Uvicorn, Pydantic, SQLAlchemy, Redis
- [ ] Enable Prometheus metrics in production
- [ ] Add detailed health check endpoints
- [ ] Implement CI/CD pipeline (GitHub Actions)
- [ ] Implement query result caching

### Week 4-5: Architecture Improvements
- [ ] Implement event-driven architecture for customer updates
- [ ] Add API versioning (/api/v1/, /api/v2/)
- [ ] Implement circuit breaker for external APIs
- [ ] Add database backup automation
- [ ] Optimize slow queries (pg_stat_statements)

### Week 6-8: Quality & Observability
- [ ] Add comprehensive test suite (target 80% coverage)
- [ ] Add structured logging with correlation IDs
- [ ] Implement error tracking (Sentry)
- [ ] Add pre-commit hooks
- [ ] Improve API documentation (OpenAPI/Swagger)

### Q2 2026: Medium Priority
- [ ] Implement read replicas for database (at 200K+ customers)
- [ ] Separate Redis instances for cache vs broker (at 300K+ customers)
- [ ] Add environment-specific configuration management
- [ ] Implement connection pooling for Redis
- [ ] Plan NumPy 2.0 migration

### Q3 2026: Future Enhancements
- [ ] Implement blue-green deployment strategy
- [ ] Add APM (Application Performance Monitoring)
- [ ] Implement feature flags system
- [ ] NumPy 2.0 migration (if dataset growth requires)

---

## Cost Impact Summary

| Item | Timeline | One-time Cost | Monthly Cost | Notes |
|------|----------|---------------|--------------|-------|
| **Immediate (Week 1-3)** |
| Dependency upgrades | Week 1-3 | $0 | $0 | No cost, security critical |
| CI/CD (GitHub Actions) | Week 2 | $0 | $0 | Free tier sufficient |
| Sentry (error tracking) | Week 3 | $0 | $0-26 | Free tier or Team plan |
| Docker Compose | Week 1 | $0 | $0 | Local dev only |
| **Medium-term (Month 2-3)** |
| Prometheus + Grafana | Month 2 | $0 | $0-50 | Self-hosted or Cloud |
| Database backups (S3) | Month 2 | $0 | $5-10 | S3 storage costs |
| **Long-term (Q2-Q3)** |
| Read replica (at 200K) | Q2 2026 | $0 | $100-200 | At scale only |
| Redis split (at 300K) | Q2 2026 | $0 | $30-50 | At scale only |
| APM (DataDog/New Relic) | Q3 2026 | $0 | $0-100 | Optional, future |
| **TOTAL** | | **$0** | **$0-386** |

**Cost Breakdown by Priority:**
- **Immediate (Critical):** $0/month (all free/included)
- **High Priority:** $26-76/month (Sentry + monitoring)
- **Medium Priority:** $135-260/month (added at scale)
- **Future:** $0-100/month (optional APM)

**Recommendation:** Start with $0-26/month (critical fixes + Sentry free tier), scale costs as customer base grows.

---

## Risks & Mitigation

### Risk 1: Breaking Changes from Dependency Upgrades

**Risk Level:** Medium
**Impact:** Downtime, bugs in production

**Mitigation:**
- Comprehensive testing in development environment
- Staged rollout: dev → staging → production
- Feature flags for gradual enablement
- Rollback plan for each upgrade
- Monitor error rates closely post-deployment

### Risk 2: NumPy 2.0 Migration Breaking ML Pipelines

**Risk Level:** High
**Impact:** Incorrect customer segmentation, broken archetypes

**Mitigation:**
- Create dedicated migration branch
- Run parallel pipelines (NumPy 1.x vs 2.x) for validation
- Compare outputs for 1000 customers
- Gradual rollout starting with non-critical workflows
- Keep NumPy 1.x available for 3 months post-migration

### Risk 3: Redis Split Causing Cache Misses

**Risk Level:** Low
**Impact:** Temporary performance degradation

**Mitigation:**
- Pre-warm cache on new instance before cutover
- Monitor cache hit rates during migration
- Keep both instances running during transition
- Gradual traffic shift using feature flags

### Risk 4: CI/CD Pipeline Blocking Deployments

**Risk Level:** Medium
**Impact:** Delayed releases, developer friction

**Mitigation:**
- Start with non-blocking warnings
- Gradual enforcement (linting → tests → security scans)
- Emergency override process for critical fixes
- Comprehensive documentation

---

## Success Metrics

### Security
- [ ] All CRITICAL and HIGH CVEs resolved within 2 weeks
- [ ] Automated security scanning in CI/CD
- [ ] Zero known vulnerabilities in production dependencies

### Performance
- [ ] API p95 latency <200ms (current baseline)
- [ ] Database query p95 <100ms
- [ ] Cache hit rate >80%
- [ ] Vector search p50 <50ms

### Reliability
- [ ] 99.9% uptime (measured by health checks)
- [ ] Mean Time to Recovery (MTTR) <15 minutes
- [ ] Zero data loss events
- [ ] All deployments have rollback plan

### Quality
- [ ] Test coverage >80%
- [ ] All code passes linting (black, ruff, mypy)
- [ ] 100% of API endpoints documented
- [ ] All database migrations reversible

### Observability
- [ ] 100% of errors automatically reported (Sentry)
- [ ] All critical endpoints have metrics (Prometheus)
- [ ] All requests have correlation IDs
- [ ] Grafana dashboards for all key metrics

---

## Approval & Sign-off

This upgrade proposal requires review and approval from:

- [ ] **Technical Lead** - Architecture changes, roadmap
- [ ] **DevOps Lead** - Infrastructure, deployment strategy
- [ ] **Security Team** - Dependency upgrades, CVE remediation
- [ ] **Product Manager** - Timeline, resource allocation

---

## Appendix A: Dependency Upgrade Details

See full security report from automated scanning tool (agent a1cbf75) for:
- Current vs latest versions for all 25 major dependencies
- Known CVEs with CVSS scores
- Breaking changes analysis
- Upgrade priority matrix

---

## Appendix B: Database Schema Review

Current schema (from Alembic migrations):
- `fact_customer_current` - Customer master table
- `customer_behavior_vectors` - pgvector embeddings (50-dim)
- `search_vector` - tsvector full-text search index
- `platform.dim_archetype_l1/l2/l3` - Archetype dimension tables
- `platform.customer_archetypes` - Customer archetype assignments

No schema changes required for upgrades, all improvements are additive.

---

## Appendix C: Rollback Procedures

### Dependency Rollback
```bash
# Revert to previous requirements.txt
git checkout HEAD~1 requirements.txt
pip install -r requirements.txt
railway up
```

### Database Rollback
```bash
# Revert migration
alembic downgrade -1

# Or restore from backup
pg_restore -d segmentation /tmp/backup_20260126.sql.gz
```

### Feature Flag Rollback
```bash
# Disable feature instantly
redis-cli SET feature_flag:new_feature false
```

---

**Document Version:** 1.0
**Last Updated:** 2026-01-26
**Next Review:** 2026-02-26 (monthly)

**Questions?** Contact technical lead or create GitHub issue in quimbi-AI-brain repository.
