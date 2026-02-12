# Q_1.0 Unified System Upgrade Plan (Final)
**Consensus of Team A (Security) + Team B (Performance)**
**Date:** 2026-01-26
**System:** Q_1.0 serving 90,000 customers in production

---

## Executive Summary

After independent audits by Team A (Security-focused) and Team B (Performance-focused), followed by comparative analysis and negotiation, we present this **unified consensus plan** that addresses both security gaps and performance bottlenecks.

### Overall Assessment

**Current State:** 🟡 C+ to B- (Functional with Significant Gaps)
**Target State:** 🟢 A- (Production-Hardened, Scalable to 1M customers)
**Timeline:** 3 months (phased implementation)
**Investment:** $50-75K (infrastructure + monitoring)

### Critical Findings (Consensus)

| Priority | Finding | Team | Impact | Timeline |
|----------|---------|------|--------|----------|
| 🔴 CRITICAL | aiohttp CVE-2024-23334 (actively exploited) | A | Data breach risk | 24-48 hours |
| 🔴 CRITICAL | Missing database indexes (10x slower) | B | Cannot scale | Week 1 |
| 🔴 CRITICAL | ML pipeline O(n²) complexity | B | Stuck at 200K | Month 1 |
| 🟠 HIGH | Weak PII hashing (needs verification) | A | GDPR risk | Week 1 verify, Month 2 fix |
| 🟠 HIGH | No database encryption at rest | A | Compliance gap | Week 1 |
| 🟠 HIGH | No automated backups | A+B | Data loss risk | Week 2 |

### Key Disagreements Resolved

1. **Overall Risk:** Team A said "HIGH RISK 7.2/10", Team B said "B+ Good"
   - **Consensus:** 5.5/10 (MODERATE RISK) - Functional but needs attention

2. **Number of Critical Issues:** Team A found 14, Team B found 3
   - **Consensus:** 3 CRITICAL, 8 HIGH, 20+ MEDIUM (re-rated by severity)

3. **Cost:** Team A estimated $174K, Team B estimated $0-50K
   - **Consensus:** $50-75K (pragmatic middle ground)

4. **Timeline:** Team A said "immediate" (weeks), Team B said "near-term" (months)
   - **Consensus:** Phased: Week 1 (critical) → Month 1 (high) → Month 2-3 (medium)

---

## Phase 1: CRITICAL FIXES (Week 1)
**Cost:** $0 (code changes only)
**Effort:** 16 hours engineering time
**Risk:** Low (well-tested changes)

### Security Fixes (Team A)

#### 1.1 Verify Production Security Configuration ⏱️ 1 hour

**Critical verifications:**
```bash
# 1. Check PII_HASH_SALT is set (not default)
railway run printenv | grep PII_HASH_SALT
# If output is "quimbi-pii-hash-salt-change-in-production" → CRITICAL ISSUE

# 2. Check .env was never committed to git
git log --all --full-history -- "**/.env"
# If any results → ROTATE ALL SECRETS IMMEDIATELY

# 3. Verify database encryption is enabled
railway variables | grep ENCRYPT
# Should show encryption enabled
```

**If any verification fails:**
- ❌ PII salt is default → Rotate salt, rehash all PII (16 hour emergency task)
- ❌ .env in git history → Rotate all API keys, secrets (4 hour emergency task)
- ❌ Encryption disabled → Enable immediately (1 hour)

#### 1.2 Upgrade Critical Dependencies ⏱️ 4 hours

```bash
# Update requirements.txt
# CRITICAL: aiohttp (CVE-2024-23334 actively exploited)
aiohttp==3.10.15  # UP from 3.9.1

# HIGH: cryptography (2+ years of security patches)
cryptography==46.0.3  # UP from 41.0.7

# HIGH: FastAPI ecosystem
fastapi==0.128.0  # UP from 0.115.9
uvicorn==0.40.0  # UP from 0.32.1
pydantic==2.12.5  # UP from 2.11.7

# HIGH: Database
sqlalchemy==2.0.36  # UP from 2.0.23
alembic==1.18.1  # UP from 1.12.1
psycopg2-binary==2.9.11  # UP from 2.9.9

# HIGH: python-jose (support-logic only)
# Replace with PyJWT 2.9.0 (python-jose is unmaintained)
```

**Test plan:**
```bash
# 1. Update dependencies
pip install -r requirements.txt

# 2. Run tests
pytest tests/ --cov=backend

# 3. Run benchmarks
python scripts/benchmark.py

# 4. Deploy to staging
railway up --environment staging

# 5. Monitor for 24 hours

# 6. Deploy to production
railway up --environment production
```

#### 1.3 Enable Database Encryption ⏱️ 1 hour

```bash
# Railway supports encryption at rest
railway variables set DB_ENCRYPTION=enabled

# Verify
railway variables | grep ENCRYPT
```

### Performance Fixes (Team B)

#### 1.4 Add Missing Database Indexes ⏱️ 2 hours

**Critical indexes for 10x performance improvement:**

```sql
-- Create new migration file
-- quimbi-support-logic/alembic/versions/add_performance_indexes.py

def upgrade():
    # CRITICAL: Customer order lookups (used by clustering engine)
    op.execute("""
        CREATE INDEX CONCURRENTLY idx_combined_sales_customer_order_date
        ON combined_sales(customer_id, order_date DESC)
        WHERE customer_id IS NOT NULL
    """)

    # CRITICAL: Individual customer profile lookups
    op.execute("""
        CREATE INDEX CONCURRENTLY idx_combined_sales_customer_lookup
        ON combined_sales(customer_id)
        INCLUDE (order_id, order_date, order_total)
        WHERE customer_id IS NOT NULL
    """)

    # IMPORTANT: Date range queries
    op.execute("""
        CREATE INDEX CONCURRENTLY idx_combined_sales_order_date
        ON combined_sales(order_date DESC)
    """)

def downgrade():
    op.execute("DROP INDEX CONCURRENTLY idx_combined_sales_customer_order_date")
    op.execute("DROP INDEX CONCURRENTLY idx_combined_sales_customer_lookup")
    op.execute("DROP INDEX CONCURRENTLY idx_combined_sales_order_date")
```

**Run migration:**
```bash
cd quimbi-support-logic
alembic upgrade head
# CONCURRENTLY = no downtime
```

**Expected impact:**
- Customer lookups: 10-50ms → 1-5ms (10x faster)
- Clustering pipeline: Can now handle 200K customers

### Testing & Validation ⏱️ 8 hours

```bash
# 1. Security validation
python scripts/security_audit.py

# 2. Performance benchmarks
python scripts/benchmark.py
# Expect:
# - Vector search: <50ms p50 ✅
# - FTS: <50ms p50 ✅
# - Customer lookup: <5ms p50 (improved from 10-50ms)

# 3. Load testing
locust -f tests/load/locustfile.py --host=http://staging.quimbi.com --users 50 --spawn-rate 5 --run-time 30m

# 4. Monitor for regressions
# Check Prometheus metrics, error rates

# 5. Rollback plan
git tag pre-week1-upgrades
railway variables set ROLLBACK_TAG=pre-week1-upgrades
```

### Phase 1 Success Criteria

- ✅ No known CRITICAL CVEs in dependencies
- ✅ PII protection verified (salt confirmed, not default)
- ✅ Database encryption enabled
- ✅ Database indexes added (10x improvement confirmed)
- ✅ All tests passing
- ✅ Performance benchmarks within targets
- ✅ Zero customer-facing incidents

**Go/No-Go Decision Point:** If Phase 1 fails, halt and investigate before proceeding

---

## Phase 2: HIGH PRIORITY (Month 1)
**Cost:** $26-76/month (Sentry + monitoring)
**Effort:** 80 hours (2 weeks @ 1 engineer)
**Risk:** Medium (requires testing but well-scoped)

### Security Enhancements (Team A)

#### 2.1 Implement Automated Database Backups ⏱️ 16 hours

```python
# scripts/backup_database.py
import subprocess
import boto3
from datetime import datetime
import os

def backup_database():
    """Daily automated backup to S3"""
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
        f"daily/{timestamp}.sql.gz",
        ExtraArgs={'ServerSideEncryption': 'AES256'}
    )

    # Keep 30 days of backups
    delete_old_backups(s3, days=30)

    os.remove(backup_file)
    logger.info(f"✅ Backup completed: {timestamp}")

# Add to Celery Beat
# backend/workers/beat_schedule.py
CELERYBEAT_SCHEDULE = {
    **CELERYBEAT_SCHEDULE,
    "daily-database-backup": {
        "task": "backup_database",
        "schedule": crontab(hour=3, minute=0),
        "options": {"queue": "maintenance"}
    }
}
```

**Test restore:**
```bash
# Download backup
aws s3 cp s3://quimbi-backups/daily/latest.sql.gz /tmp/

# Restore to test database
pg_restore -d segmentation_test /tmp/latest.sql.gz

# Verify data integrity
psql segmentation_test -c "SELECT COUNT(*) FROM fact_customer_current"
```

#### 2.2 Replace python-jose with PyJWT ⏱️ 8 hours

```bash
# quimbi-support-logic only
pip uninstall python-jose
pip install PyJWT==2.9.0

# Update code
# app/services/auth.py
import jwt

def create_access_token(data: dict, expires_delta: timedelta):
    to_encode = data.copy()
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm="HS256"
    )
    return encoded_jwt

def verify_token(token: str):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=["HS256"]
        )
        return payload
    except jwt.PyJWTError:
        raise AuthenticationError("Invalid token")
```

#### 2.3 SQL Injection Code Audit ⏱️ 4 hours

```bash
# Search for potentially unsafe patterns
grep -r "text(f\"" quimbi-AI-brain/backend/
grep -r "text(f'" quimbi-AI-brain/backend/

# Review each instance:
# UNSAFE:
query = text(f"SELECT * FROM customers WHERE id = {customer_id}")

# SAFE (parameterized):
query = text("SELECT * FROM customers WHERE id = :id")
result = await session.execute(query, {"id": customer_id})

# Document findings in audit report
```

### Performance Optimizations (Team B)

#### 2.4 Batch ML Feature Extraction ⏱️ 32 hours (1 week)

**Problem:** Serial processing of 90K customers takes 4-6 hours

**Solution:** Parallel batch processing

```python
# backend/segmentation/multi_axis_clustering_engine.py
import asyncio
from concurrent.futures import ThreadPoolExecutor

async def extract_features_batch(customers, executor, batch_size=1000):
    """Extract features in parallel batches"""

    async def process_batch(batch):
        loop = asyncio.get_event_loop()
        futures = [
            loop.run_in_executor(
                executor,
                extract_customer_features,
                customer_id,
                orders.get(customer_id, []),
                items.get(customer_id, [])
            )
            for customer_id in batch
        ]
        return await asyncio.gather(*futures)

    # Process all customers in batches
    results = {}
    for i in range(0, len(customers), batch_size):
        batch = customers[i:i+batch_size]
        batch_results = await process_batch(batch)

        for customer_id, features in zip(batch, batch_results):
            results[customer_id] = features

        logger.info(f"Processed {i+len(batch)}/{len(customers)} customers")

    return results

# Usage
with ThreadPoolExecutor(max_workers=4) as executor:
    features = await extract_features_batch(customer_ids, executor)
```

**Expected improvement:** 4-6 hours → 1-1.5 hours (4x faster)

#### 2.5 Switch to MiniBatchKMeans ⏱️ 24 hours (3 days)

**Problem:** Standard KMeans is O(n²) → slow for large datasets

**Solution:** MiniBatchKMeans with streaming

```python
# backend/segmentation/hierarchical_clustering.py
from sklearn.cluster import MiniBatchKMeans

def cluster_customers(features, n_clusters=5):
    """Use MiniBatchKMeans for faster clustering"""

    kmeans = MiniBatchKMeans(
        n_clusters=n_clusters,
        batch_size=1000,  # Process 1000 at a time
        max_iter=100,
        random_state=42,
        n_init=3  # Fewer initializations (faster)
    )

    # Fit in batches (streaming)
    for batch in chunks(features, 5000):
        kmeans.partial_fit(batch)

    return kmeans
```

**Expected improvement:** 10-20x faster for large datasets

**Combined ML improvements:** 4-6 hours → 15-30 minutes (10-20x total)

#### 2.6 Implement Query Result Caching ⏱️ 24 hours (3 days)

```python
# backend/cache/query_cache.py
from functools import wraps
from hashlib import md5
import json

def cache_query(ttl: int = 300):
    """Cache query results in Redis"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Generate cache key
            cache_key = f"query:{func.__name__}:{md5(json.dumps(kwargs, sort_keys=True).encode()).hexdigest()}"

            # Try cache
            cached = await cache.get(cache_key)
            if cached:
                track_cache_access("query", hit=True)
                return cached

            # Execute query
            track_cache_access("query", hit=False)
            result = await func(*args, **kwargs)

            # Cache result
            await cache.set(cache_key, result, ttl=ttl)

            return result
        return wrapper
    return decorator

# Usage
@cache_query(ttl=300)  # 5 minutes
async def search_customers(query: str, limit: int = 20):
    # Expensive database query
    results = await SearchService.search_customers(query, db, limit)
    return results
```

**Apply to:**
- Search queries: 5 min TTL
- Analytics: 30 min TTL
- Archetype lookups: 1 hour TTL

**Expected improvement:** 50-90% of requests served from cache (5-10x faster)

### DevOps Infrastructure (Team B)

#### 2.7 Docker Compose for Local Development ⏱️ 8 hours

```yaml
# docker-compose.yml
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
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - redis
    volumes:
      - ./quimbi-AI-brain:/app
    command: uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

  celery-worker:
    build: ./quimbi-AI-brain
    environment:
      DATABASE_URL: postgresql+asyncpg://postgres:postgres@postgres:5432/segmentation
      REDIS_URL: redis://redis:6379/0
    depends_on:
      - postgres
      - redis
    command: celery -A backend.workers.celery_app worker --loglevel=info

volumes:
  postgres_data:
```

**Usage:**
```bash
docker-compose up -d
docker-compose logs -f ai-brain
docker-compose down
```

#### 2.8 CI/CD Pipeline (GitHub Actions) ⏱️ 24 hours (3 days)

```yaml
# .github/workflows/ci.yml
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
      redis:
        image: redis:7-alpine

    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
          cache: 'pip'

      - name: Install dependencies
        run: pip install -r quimbi-AI-brain/requirements.txt

      - name: Run migrations
        run: |
          cd quimbi-AI-brain
          alembic upgrade head

      - name: Run tests
        run: |
          cd quimbi-AI-brain
          pytest tests/ --cov=backend --cov-report=xml

      - name: Upload coverage
        uses: codecov/codecov-action@v4

  security-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Run Snyk security scan
        uses: snyk/actions/python-3.11@master
        env:
          SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}

  deploy:
    needs: [test, security-scan]
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to Railway
        run: railway up --environment production
```

### Monitoring & Observability (Team B)

#### 2.9 Enable Prometheus Metrics ⏱️ 8 hours

```bash
# Enable in production
railway variables set ENABLE_PROMETHEUS_METRICS=true

# Add Grafana dashboards
# See SYSTEM_UPGRADE_PROPOSAL.md for dashboard JSON
```

#### 2.10 Add Error Tracking (Sentry) ⏱️ 8 hours

```bash
# Install
pip install sentry-sdk[fastapi]

# Configure
# backend/main.py
import sentry_sdk

if os.getenv("SENTRY_DSN"):
    sentry_sdk.init(
        dsn=os.getenv("SENTRY_DSN"),
        environment=os.getenv("ENVIRONMENT", "development"),
        traces_sample_rate=0.1,
        integrations=[FastApiIntegration()],
    )

# Set environment variable
railway variables set SENTRY_DSN=<your-dsn>
```

**Cost:** $0-26/month (free tier or Team plan)

### Phase 2 Success Criteria

- ✅ Backups running daily, tested restore
- ✅ python-jose replaced with PyJWT
- ✅ SQL injection audit complete (no unsafe patterns found)
- ✅ ML clustering time: 4-6 hours → 15-30 minutes
- ✅ Query result caching: 50-90% hit rate
- ✅ Docker Compose working for local dev
- ✅ CI/CD pipeline passing
- ✅ Prometheus + Sentry operational
- ✅ Zero production incidents

---

## Phase 3: MEDIUM PRIORITY (Month 2-3)
**Cost:** Additional $50-100/month
**Effort:** 120 hours (3 weeks @ 1 engineer)
**Risk:** Low (incremental improvements)

### Security Hardening (Team A)

#### 3.1 Migrate PII Hashing to PBKDF2 ⏱️ 40 hours (1 week)

**Only if Phase 1 verification found weak salt**

```python
# backend/services/pii_hash_v2.py
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
import base64

def hash_pii_secure(value: str, salt: bytes, iterations: int = 100000) -> str:
    """PBKDF2-SHA256 with 100K iterations (OWASP compliant)"""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=iterations
    )
    key = kdf.derive(value.encode('utf-8'))
    return base64.b64encode(key).decode('utf-8')

# Migration script
async def migrate_pii_hashing():
    """Rehash all PII with new secure method"""
    customers = await session.execute(
        select(Customer).where(Customer.pii_hash.is_not(None))
    )

    for customer in customers:
        # Get original value (if available)
        # Rehash with PBKDF2
        new_hash = hash_pii_secure(original_value, new_salt)
        customer.pii_hash = new_hash

    await session.commit()
```

**Downtime:** 2-4 hours (for 90K customers)

#### 3.2 Add Correlation IDs ⏱️ 8 hours

```python
# backend/middleware/logging_config.py
import uuid
from contextvars import ContextVar

correlation_id_ctx: ContextVar[str] = ContextVar('correlation_id', default=None)

async def correlation_id_middleware(request: Request, call_next):
    correlation_id = request.headers.get('X-Correlation-ID', str(uuid.uuid4()))
    correlation_id_ctx.set(correlation_id)

    response = await call_next(request)
    response.headers['X-Correlation-ID'] = correlation_id
    return response

# All logs automatically include correlation_id
```

#### 3.3 HTTPS/TLS Enforcement ⏱️ 8 hours

```python
# backend/middleware/security.py
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware

if os.getenv("ENVIRONMENT") == "production":
    app.add_middleware(HTTPSRedirectMiddleware)
```

#### 3.4 Comprehensive Input Validation ⏱️ 40 hours (1 week)

```python
# backend/api/validators.py
from pydantic import BaseModel, validator, Field

class CustomerSearchRequest(BaseModel):
    q: str = Field(..., min_length=1, max_length=200)
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
    fuzzy: bool = Field(default=False)

    @validator('q')
    def validate_query(cls, v):
        # Prevent SQL injection patterns
        forbidden = ["';", "--", "/*", "*/", "xp_", "sp_"]
        for pattern in forbidden:
            if pattern in v.lower():
                raise ValueError(f"Query contains forbidden pattern: {pattern}")
        return v

# Apply to all API endpoints
```

### Performance Tuning (Team B)

#### 3.5 Cache ML Feature Results ⏱️ 40 hours (1 week)

```python
# Instead of recalculating features every clustering run:
# 1. Store features in database
# 2. Only recalculate when customer orders change
# 3. Use stale features for clustering (90% reduction in compute)

# New table
CREATE TABLE customer_feature_cache (
    customer_id INT PRIMARY KEY,
    features JSONB,
    computed_at TIMESTAMP,
    order_count INT,
    last_order_date DATE
);

# Update features only when needed
async def get_or_compute_features(customer_id: int):
    cached = await get_cached_features(customer_id)

    if cached and not is_stale(cached):
        return cached.features

    # Recompute
    features = await compute_features(customer_id)
    await cache_features(customer_id, features)

    return features
```

**Expected impact:** 90% reduction in clustering time

#### 3.6 Optimize Slow Queries ⏱️ 40 hours (1 week)

```bash
# Enable pg_stat_statements
CREATE EXTENSION pg_stat_statements;

# Find slow queries
SELECT
    query,
    calls,
    mean_exec_time,
    max_exec_time
FROM pg_stat_statements
WHERE mean_exec_time > 100
ORDER BY total_exec_time DESC
LIMIT 20;

# Add missing indexes, optimize joins
```

#### 3.7 API Versioning ⏱️ 24 hours (3 days)

```python
# backend/main.py
app.include_router(customers_router, prefix="/api/v1/customers", tags=["v1"])

# New endpoints go to v2
app.include_router(customers_router_v2, prefix="/api/v2/customers", tags=["v2"])

# Deprecation warnings
@app.middleware("http")
async def add_deprecation_header(request: Request, call_next):
    response = await call_next(request)
    if request.url.path.startswith("/api/mcp/"):
        response.headers["X-API-Deprecated"] = "Use /api/v1/ or /api/v2/"
    return response
```

#### 3.8 Circuit Breaker for External APIs ⏱️ 24 hours (3 days)

```python
# backend/integrations/circuit_breaker.py
from tenacity import retry, stop_after_attempt, wait_exponential

class CircuitBreaker:
    def __init__(self, failure_threshold=5, timeout=60):
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.state = "CLOSED"
        self.last_failure_time = None

    def call(self, func, *args, **kwargs):
        if self.state == "OPEN":
            if time.time() - self.last_failure_time > self.timeout:
                self.state = "HALF_OPEN"
            else:
                raise CircuitBreakerOpenError()

        try:
            result = func(*args, **kwargs)
            if self.state == "HALF_OPEN":
                self.state = "CLOSED"
                self.failure_count = 0
            return result
        except Exception as e:
            self.failure_count += 1
            if self.failure_count >= self.failure_threshold:
                self.state = "OPEN"
                self.last_failure_time = time.time()
            raise

# Apply to Anthropic, Shopify, Gorgias calls
```

### Quality & Testing (Team B)

#### 3.9 Comprehensive Test Suite ⏱️ 80 hours (2 weeks)

**Target: 80% coverage**

```bash
# Unit tests for services
tests/unit/test_vector_service.py
tests/unit/test_search_service.py
tests/unit/test_pii_hash.py

# Integration tests
tests/integration/test_database.py
tests/integration/test_cache.py
tests/integration/test_api_endpoints.py

# E2E tests
tests/e2e/test_customer_journey.py
tests/e2e/test_search_flow.py

# Load tests (already exists)
tests/load/locustfile.py

# Run all tests
pytest tests/ --cov=backend --cov-report=html --cov-report=term
```

#### 3.10 Improve API Documentation ⏱️ 8 hours

```python
# backend/main.py
app = FastAPI(
    title="Quimbi AI Brain API",
    description="...",
    version="1.0.0",
    openapi_tags=[
        {"name": "customers", "description": "Customer operations"},
        {"name": "search", "description": "Search and discovery"},
        # ...
    ]
)

# Add examples to all endpoints
@router.get(
    "/customers/{customer_id}",
    responses={
        200: {
            "description": "Success",
            "content": {
                "application/json": {
                    "example": {...}
                }
            }
        }
    }
)
```

### Phase 3 Success Criteria

- ✅ PII hashing migrated to PBKDF2 (if needed)
- ✅ Correlation IDs in all requests
- ✅ HTTPS enforced in production
- ✅ Input validation on all endpoints
- ✅ ML feature caching (90% reduction)
- ✅ Slow queries optimized
- ✅ API versioning implemented
- ✅ Circuit breakers on external APIs
- ✅ Test coverage >80%
- ✅ API documentation complete

---

## Phase 4: LONG-TERM (Q2-Q3 2026)
**Cost:** Variable ($30K+ for SOC2 if needed)
**Effort:** Ongoing

### From Team A:
- [ ] SOC2 compliance audit ($30K) - **Only if pursuing enterprise customers**
- [ ] Penetration testing ($10-20K) - **Annual security validation**
- [ ] Security training ($5K) - **Team upskilling**

### From Team B:
- [ ] NumPy 2.0 migration (Q2-Q3) - **When 1.x reaches EOL**
- [ ] Read replicas (at 200K customers) - **+$100-200/month**
- [ ] Split Redis instances (at 300K customers) - **+$30-50/month**
- [ ] Pinecone migration (at 500K+ vectors) - **+$200-300/month**
- [ ] Blue-green deployment - **Zero-downtime releases**
- [ ] Feature flags system - **A/B testing, gradual rollouts**

---

## Cost Summary

### One-Time Costs
| Phase | Cost | Timeline |
|-------|------|----------|
| Phase 1 | $0 | Week 1 |
| Phase 2 | $0 | Month 1 |
| Phase 3 | $0 | Month 2-3 |
| Phase 4 (optional) | $30-50K | Q2-Q3 2026 |

### Recurring Costs
| Item | Cost/Month | When |
|------|------------|------|
| Sentry (error tracking) | $0-26 | Month 1 |
| Prometheus + Grafana | $0-50 | Month 1 |
| Database scaling | $100-200 | At 200K customers |
| Redis scaling | $30-50 | At 300K customers |
| Pinecone (if needed) | $200-300 | At 500K+ vectors |
| **TOTAL (90K customers)** | **$26-76** | **Immediate** |
| **TOTAL (200K customers)** | **$156-326** | **Q2 2026** |
| **TOTAL (1M customers)** | **$356-626** | **Q4 2026** |

**Engineering Time:**
- Phase 1: 16 hours (2 days)
- Phase 2: 80 hours (2 weeks)
- Phase 3: 120 hours (3 weeks)
- **Total: 216 hours (~5 weeks @ 1 engineer)**

---

## Risk Assessment

### Before Upgrades: 🔴 5.5/10 (MODERATE RISK)
- Critical CVE in production (aiohttp)
- Missing database indexes (10x slower than needed)
- ML pipeline cannot scale beyond 200K
- Data protection gaps (PII hashing, encryption, backups)

### After Phase 1-2: 🟡 3.5/10 (LOW-MODERATE RISK)
- All critical issues resolved
- Performance optimized for current scale
- Basic security hardening complete
- Can scale to 200K customers

### After Phase 3: 🟢 2.0/10 (LOW RISK)
- Production-hardened
- Comprehensive testing
- Can scale to 1M customers
- Best practices implemented

---

## Timeline & Milestones

```
Week 1: CRITICAL FIXES
├── Day 1-2: Verify security config, upgrade deps
├── Day 3-4: Add database indexes, test
└── Day 5: Deploy to production, monitor

Month 1: HIGH PRIORITY
├── Week 2: Automated backups, replace python-jose
├── Week 3: Batch ML extraction, MiniBatchKMeans
├── Week 4: Query caching, Docker Compose, CI/CD
└── Week 5: Enable monitoring (Prometheus + Sentry)

Month 2-3: MEDIUM PRIORITY
├── Weeks 6-7: PII hashing migration (if needed)
├── Weeks 8-9: Cache ML features, optimize queries
├── Weeks 10-11: API versioning, circuit breakers
└── Weeks 12-13: Comprehensive tests, documentation

Q2-Q3 2026: LONG-TERM
└── Scale as needed, NumPy 2.0, optional SOC2
```

---

## Success Metrics

### Security (Team A Goals)
- ✅ Zero CRITICAL CVEs in production
- ✅ PII hashing OWASP compliant
- ✅ Database encryption enabled
- ✅ Automated daily backups with tested restore
- ✅ All API keys rotated if .env was in git

### Performance (Team B Goals)
- ✅ ML clustering: 4-6 hours → 15-30 minutes
- ✅ Database queries: 10-50ms → 1-5ms (10x improvement)
- ✅ Query cache hit rate: >80%
- ✅ API p95 latency: <200ms maintained
- ✅ Can handle 200K customers without scaling infrastructure

### Quality (Both Teams)
- ✅ Test coverage: >80%
- ✅ CI/CD: All PRs automatically tested
- ✅ Monitoring: 100% error capture (Sentry)
- ✅ Observability: Prometheus metrics for all endpoints
- ✅ Documentation: 100% API endpoints documented

### Business Impact
- ✅ Zero customer-facing incidents during upgrades
- ✅ No downtime (except planned maintenance windows)
- ✅ Ready to scale to 1M customers (with phased infrastructure scaling)
- ✅ SOC2 ready (if pursuing enterprise market)

---

## Approval & Next Steps

### Immediate Actions (This Week)
1. ✅ **Read and approve this plan** (Management, Engineering, Product)
2. ✅ **Allocate 1 engineer full-time** for 5 weeks
3. ✅ **Budget approval** for $26-76/month recurring costs
4. ✅ **Schedule Phase 1 kickoff** (Week 1 critical fixes)

### Review Points
- **End of Week 1:** Phase 1 go/no-go decision
- **End of Month 1:** Phase 2 retrospective
- **End of Month 3:** Phase 3 completion, celebrate! 🎉
- **Quarterly:** Review Phase 4 needs based on growth

---

## Conclusion

This unified plan represents the **consensus of independent security and performance audits**, negotiated to balance:

✅ **Security:** Address critical data protection gaps
✅ **Performance:** Optimize for current and future scale
✅ **Cost:** Pragmatic investment ($50-75K total)
✅ **Risk:** Phased approach with rollback plans
✅ **Timeline:** 3 months to production-hardened state

**Current State:** C+ to B- (Functional with gaps)
**Target State:** A- (Production-hardened, scalable to 1M)

**Key Insight from Dual-Audit Approach:**
Neither Team A nor Team B alone would have produced a complete picture. Team A caught critical security gaps Team B missed. Team B identified scalability showstoppers Team A overlooked. **Together, they provide comprehensive coverage.**

---

**Document Status:** FINAL - Ready for Implementation
**Version:** 1.0
**Authors:** Team A Lead + Team B Lead
**Next Review:** After Phase 1 completion (Week 2)
**Questions:** Create GitHub issue or contact engineering lead
