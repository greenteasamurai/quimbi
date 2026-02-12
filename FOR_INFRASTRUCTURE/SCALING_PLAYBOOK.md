# Q_1.0 Scaling Playbook

**Baseline:** 90K customers | **Current Performance:** All systems green
**Last Updated:** 2026-01-26

This playbook provides practical guidance for scaling Q_1.0 infrastructure based on real performance metrics and cost projections.

---

## Table of Contents

1. [Current Architecture Baseline](#current-architecture-baseline)
2. [PostgreSQL Scaling](#postgresql-scaling)
3. [Redis Scaling](#redis-scaling)
4. [Celery Worker Scaling](#celery-worker-scaling)
5. [FastAPI Scaling](#fastapi-scaling)
6. [Cost Projections](#cost-projections)
7. [Monitoring & Alerts](#monitoring--alerts)
8. [Scaling Runbook](#scaling-runbook)

---

## Current Architecture Baseline

**90K Customers (Current State)**

| Component | Configuration | Performance | Status |
|-----------|--------------|-------------|---------|
| PostgreSQL | 2 vCPU, 8GB RAM, 100GB SSD | Vector: 20-50ms p50, FTS: 10-50ms p50 | ✅ Healthy |
| pgvector Index | IVFFlat, lists=300 | Cosine similarity search | ✅ Optimal |
| Redis (Cache) | 2GB memory, maxmemory-policy=allkeys-lru | <1ms cache hits | ✅ Healthy |
| Redis (Broker) | Same instance, 5 streams | Event publish: 1-5ms p50 | ✅ Healthy |
| Celery Workers | 4 workers (1 per queue) | Processes 1000s/day | ✅ Healthy |
| FastAPI | 4 Uvicorn workers | API response: 50-200ms p95 | ✅ Healthy |

**Traffic Patterns:**
- API requests: ~1000-5000/hour (business hours)
- Background tasks: ~500-2000/hour
- Event stream: ~200-800 events/hour
- Search queries: 30-40% of API traffic

---

## PostgreSQL Scaling

### When to Scale

**Vertical Scaling Triggers:**
- CPU usage sustained >70% for 15+ minutes
- Memory usage >85%
- Connection pool exhausted (>80% utilization)
- Query p95 latency >200ms
- Disk I/O wait >20%

**Horizontal Scaling Triggers:**
- Read queries dominate (>70% SELECT)
- Write throughput <20% of total
- Geographic distribution needed

### Scaling Paths

#### Path 1: Vertical Scaling (Recommended First Step)

**100K - 300K customers:**
```yaml
Target: 4 vCPU, 16GB RAM, 200GB SSD
Cost increase: +$50-100/month
Expected performance: Vector 15-40ms, FTS 8-40ms
When: CPU >70% OR query latency p95 >200ms
```

**300K - 1M customers:**
```yaml
Target: 8 vCPU, 32GB RAM, 500GB SSD
Cost increase: +$200-400/month (from baseline)
Expected performance: Vector 10-30ms, FTS 5-30ms
When: Current tier maxed out OR approaching pgvector 500K threshold
```

**Steps to vertically scale:**
1. Schedule maintenance window (off-peak hours)
2. Create database snapshot/backup
3. Resize instance via cloud provider (AWS RDS, GCP Cloud SQL, etc.)
4. Wait for instance to restart (5-15 minutes downtime)
5. Run health checks: `python scripts/benchmark.py`
6. Monitor for 24 hours

#### Path 2: Read Replicas (300K+ customers)

**When to add read replicas:**
- Read/write ratio >3:1 (75% reads)
- Primary database CPU >60% during read-heavy operations
- Need to isolate reporting queries from transactional load

**Configuration:**
```yaml
Primary: Handles all writes, critical reads
Replica 1: Search queries (FTS), analytics
Replica 2: Vector similarity searches, exports
Replication lag target: <100ms
```

**Code changes required:**
```python
# backend/database/session.py
from sqlalchemy.ext.asyncio import create_async_engine

# Primary (read/write)
primary_engine = create_async_engine(os.getenv("DATABASE_URL"))

# Read replicas
replica_engine = create_async_engine(os.getenv("DATABASE_READ_REPLICA_URL"))

# Route reads to replica
async def get_read_session():
    async_session = sessionmaker(replica_engine, class_=AsyncSession)
    async with async_session() as session:
        yield session
```

**Cost:** +$100-200/month per replica

#### Path 3: Migrate pgvector to Pinecone (1M+ customers)

**When to migrate:**
- Dataset exceeds 500K vectors (pgvector performance degrades)
- Need sub-10ms vector search at scale
- Geographic distribution required

**See:** [VECTOR_MIGRATION_GUIDE.md](VECTOR_MIGRATION_GUIDE.md) for migration steps

**Cost:** $70-300/month (Pinecone Standard tier)

### Index Optimization

**IVFFlat list count (for pgvector):**
```sql
-- Recalculate as dataset grows
-- Formula: lists = sqrt(num_vectors)

-- 100K customers: lists = 316
ALTER INDEX customer_vectors_cosine_idx SET (lists = 316);

-- 300K customers: lists = 548
ALTER INDEX customer_vectors_cosine_idx SET (lists = 548);

-- 500K customers: lists = 707 (approaching migration threshold)
ALTER INDEX customer_vectors_cosine_idx SET (lists = 707);
```

**Reindex after list count change:**
```bash
# Runs in background, no downtime
psql -c "REINDEX INDEX CONCURRENTLY customer_vectors_cosine_idx;"
```

### Connection Pool Tuning

**Current:** SQLAlchemy default (5 connections per worker)

**Scale with load:**
```python
# backend/database/session.py
engine = create_async_engine(
    database_url,
    pool_size=10,        # Increase from 5 -> 10 at 200K customers
    max_overflow=20,     # Increase from 10 -> 20 at 200K customers
    pool_pre_ping=True,  # Keep enabled (detects stale connections)
    pool_recycle=3600    # Recycle connections after 1 hour
)
```

**Formula:**
- `pool_size` = (API workers + Celery workers) * 2
- `max_overflow` = pool_size * 2
- Monitor: Connection errors indicate pool exhaustion

---

## Redis Scaling

### When to Scale

**Memory Triggers:**
- Memory usage >75% of maxmemory
- Evictions per second >0 (check `INFO stats`)
- Keyspace growing faster than expected

**Performance Triggers:**
- Cache hit rate <80% (check `INFO stats`)
- Command latency p95 >5ms
- Network bandwidth >70% of NIC capacity

### Scaling Paths

#### Path 1: Increase Memory (Simplest)

**100K - 500K customers:**
```yaml
Target: 4GB memory
Cost increase: +$20-40/month
When: Memory usage >75% OR evictions occurring
```

**500K - 1M customers:**
```yaml
Target: 8GB memory
Cost increase: +$60-100/month
When: 4GB tier maxed out
```

**Steps:**
1. No downtime required for most cloud providers
2. Resize Redis instance via cloud console
3. Monitor `INFO memory` for 24 hours
4. Adjust maxmemory-policy if needed

#### Path 2: Separate Cache and Broker (Recommended at 300K+)

**Why split:**
- Cache evictions don't affect event broker
- Independent scaling and monitoring
- Cache failures don't break background tasks

**Configuration:**
```yaml
Redis Cache:
  Purpose: Customer data, API response caching
  Memory: 4GB
  Eviction: allkeys-lru (evict least recently used)
  Persistence: None (cache is ephemeral)

Redis Broker:
  Purpose: Celery task queue, event streams
  Memory: 2GB
  Eviction: noeviction (never evict tasks)
  Persistence: AOF (append-only file) for durability
```

**Code changes:**
```python
# backend/config.py
REDIS_CACHE_URL = os.getenv("REDIS_CACHE_URL", "redis://localhost:6379/0")
REDIS_BROKER_URL = os.getenv("REDIS_BROKER_URL", "redis://localhost:6379/1")

# backend/cache/redis_cache.py
cache_client = redis.from_url(REDIS_CACHE_URL)

# backend/workers/celery_app.py
app = Celery(broker=REDIS_BROKER_URL, backend=REDIS_BROKER_URL)
```

**Cost:** +$30-50/month for second Redis instance

#### Path 3: Redis Cluster (1M+ customers, high availability)

**When to use:**
- Need >16GB memory (single instance limit)
- Need high availability (automatic failover)
- Geographic distribution required

**Configuration:**
```yaml
Redis Cluster:
  Nodes: 3 masters + 3 replicas
  Memory per node: 4-8GB
  Sharding: Automatic hash slot distribution
  Failover: Automatic (Sentinel or Redis Cluster mode)
```

**Cost:** +$200-400/month (managed cluster)

### Cache Tuning

**Eviction policy:**
```redis
# Current (cache + broker same instance)
CONFIG SET maxmemory-policy allkeys-lru

# After split (cache instance)
CONFIG SET maxmemory-policy allkeys-lru

# After split (broker instance)
CONFIG SET maxmemory-policy noeviction
```

**TTL optimization:**
```python
# backend/cache/redis_cache.py

# High-traffic data (frequently accessed)
await cache.set("customer:123:profile", data, ttl=300)  # 5 min

# Medium-traffic data (moderate access)
await cache.set("customer:123:vectors", data, ttl=1800)  # 30 min

# Low-traffic data (rarely changes)
await cache.set("customer:123:full", data, ttl=3600)  # 1 hour
```

**Monitor hit rate:**
```bash
redis-cli INFO stats | grep keyspace_hits
# Target: >80% hit rate
```

---

## Celery Worker Scaling

### When to Scale

**Horizontal Scaling Triggers:**
- Queue depth sustained >100 tasks for 15+ minutes
- Task wait time p95 >60 seconds
- Worker CPU usage sustained >80%
- Tasks timing out due to resource exhaustion

### Scaling Paths

#### Path 1: Increase Worker Count (Horizontal)

**Current:** 4 workers (1 per queue)

**100K - 300K customers:**
```yaml
Target: 8 workers
  - 3 workers: vectors queue (compute-heavy)
  - 2 workers: events queue
  - 2 workers: notifications queue
  - 1 worker: celery queue (default)
Cost: +$50-100/month (additional compute)
When: Queue depth >100 OR task wait time >60s
```

**300K - 1M customers:**
```yaml
Target: 16 workers
  - 6 workers: vectors queue
  - 4 workers: events queue
  - 4 workers: notifications queue
  - 2 workers: celery queue
Cost: +$200-300/month (from baseline)
When: 8-worker tier maxed out
```

**How to add workers:**
```bash
# On new instance/container
celery -A backend.workers.celery_app worker \
  --loglevel=info \
  --queues=vectors \
  --concurrency=2 \
  --max-tasks-per-child=1000

# Or scale via orchestrator (Kubernetes)
kubectl scale deployment celery-vectors-worker --replicas=3
```

#### Path 2: Vertical Scaling (Per Worker)

**When to use:**
- Tasks are CPU-bound (vector calculations)
- Memory-intensive operations (batch processing)

**Configuration:**
```yaml
Small tasks (current): 1 vCPU, 2GB RAM
Medium tasks (200K+): 2 vCPU, 4GB RAM
Large tasks (500K+): 4 vCPU, 8GB RAM
```

**Adjust concurrency:**
```python
# backend/workers/celery_app.py
app.conf.update(
    worker_concurrency=4,  # Increase from 2 -> 4 with more CPUs
    worker_max_tasks_per_child=1000  # Prevent memory leaks
)
```

### Queue Management

**Monitor queue depth:**
```bash
celery -A backend.workers.celery_app inspect active_queues
celery -A backend.workers.celery_app inspect stats

# Or via Redis
redis-cli LLEN celery  # Default queue
redis-cli LLEN vectors # Vector queue
```

**Alert thresholds:**
- Queue depth >50: Warning (scale soon)
- Queue depth >200: Critical (scale immediately)
- Task age >5 minutes: Investigate bottleneck

### Task Optimization

**Batch processing:**
```python
# Instead of: 1000 individual tasks
for customer_id in range(1, 1001):
    update_customer_vector.delay(customer_id)

# Do: Batch tasks
batch_update_vectors.delay(customer_ids=list(range(1, 1001)))
```

**Rate limiting:**
```python
# Prevent API rate limit exhaustion
@app.task(rate_limit='100/m')  # Max 100/minute
def send_email_notification(customer_id: int):
    pass
```

---

## FastAPI Scaling

### When to Scale

**Horizontal Scaling Triggers:**
- API server CPU >70%
- Request queue depth >100
- Response latency p95 >500ms
- 5xx error rate >0.1%

### Scaling Paths

#### Path 1: Increase Uvicorn Workers

**Current:** 4 Uvicorn workers

**100K - 300K customers:**
```yaml
Target: 8 workers
Formula: workers = (2 * num_cores) + 1
When: CPU >70% OR latency p95 >500ms
```

**How to scale:**
```bash
# Update systemd service or docker-compose
uvicorn backend.main:app --workers 8 --host 0.0.0.0 --port 8000

# Or via environment
export WEB_CONCURRENCY=8
uvicorn backend.main:app
```

**Monitor:**
```bash
# Check worker CPU usage
ps aux | grep uvicorn
top -p $(pgrep -d',' uvicorn)
```

#### Path 2: Horizontal Scaling (Multiple Instances)

**When to use:**
- Single instance maxed out (8+ workers)
- Need high availability (failover)
- Geographic distribution

**Configuration:**
```yaml
Load Balancer (nginx, ALB, etc.):
  - Instance 1: 8 workers, 4 vCPU, 8GB RAM
  - Instance 2: 8 workers, 4 vCPU, 8GB RAM
  - Instance 3: 8 workers, 4 vCPU, 8GB RAM
  Algorithm: Round-robin or least-connections
  Health check: GET /health (10s interval)
```

**Cost:** +$100-200/month per instance

**Nginx config example:**
```nginx
upstream fastapi_backend {
    least_conn;  # Route to least busy server
    server 10.0.1.10:8000 max_fails=3 fail_timeout=30s;
    server 10.0.1.11:8000 max_fails=3 fail_timeout=30s;
    server 10.0.1.12:8000 max_fails=3 fail_timeout=30s;
}

server {
    listen 80;
    location / {
        proxy_pass http://fastapi_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Rate Limiting Adjustment

**Current:** SlowAPI default limits

**Scale with load:**
```python
# backend/main.py
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

# Adjust limits as traffic grows
@app.get("/api/mcp/customers/search")
@limiter.limit("100/minute")  # Increase from 50 -> 100 at 200K customers
async def search_customers():
    pass

# VIP tier (if implemented)
@limiter.limit("500/minute", key_func=get_api_key_tier)
async def search_customers_vip():
    pass
```

---

## Cost Projections

**Baseline (90K customers):** ~$300-500/month

| Customer Scale | PostgreSQL | Redis | Workers | API | Total/Month |
|----------------|------------|-------|---------|-----|-------------|
| 90K (current) | $100 | $30 | $100 | $50 | **$280** |
| 200K | $150 | $50 | $150 | $100 | **$450** |
| 500K | $300 | $100 | $250 | $150 | **$800** |
| 1M | $500 | $150 | $400 | $250 | **$1,300** |
| 1M (optimized) | $400 (replicas) + $200 (Pinecone) | $120 (cluster) | $400 | $250 | **$1,370** |

**Cost optimization strategies:**
- Use reserved instances (30-50% savings)
- Autoscale Celery workers based on queue depth
- Use spot instances for non-critical workers
- Cache aggressively (reduce database load)
- Optimize queries before scaling hardware

**Breakeven analysis:**
- Pinecone migration cost-effective at 500K+ vectors (vs pgvector vertical scaling)
- Read replicas cost-effective when read/write ratio >5:1
- Redis cluster cost-effective when >16GB needed (vs single instance)

---

## Monitoring & Alerts

### Key Metrics to Track

**PostgreSQL:**
```yaml
Metrics:
  - CPU utilization (target: <70%)
  - Memory usage (target: <85%)
  - Active connections (target: <80% of max)
  - Query latency p50, p95, p99
  - Disk I/O (IOPS, throughput)
  - Replication lag (if using replicas, target: <100ms)

Alerts:
  - CPU >80% for 15 minutes
  - Active connections >90% of max
  - Query p95 >500ms
  - Disk space <20% free
```

**Redis:**
```yaml
Metrics:
  - Memory usage (target: <75%)
  - Evictions per second (target: 0)
  - Cache hit rate (target: >80%)
  - Command latency p95 (target: <5ms)
  - Connected clients

Alerts:
  - Memory >85%
  - Evictions >0 (cache) or ANY evictions (broker)
  - Hit rate <70%
  - Command latency p95 >10ms
```

**Celery:**
```yaml
Metrics:
  - Queue depth per queue
  - Task wait time (time in queue)
  - Task execution time
  - Task failure rate
  - Worker CPU/memory

Alerts:
  - Queue depth >100 for 15 minutes
  - Task wait time p95 >120 seconds
  - Task failure rate >5%
  - Worker memory >90%
```

**FastAPI:**
```yaml
Metrics:
  - Request rate (req/sec)
  - Response latency p50, p95, p99
  - 5xx error rate
  - Active connections
  - Worker CPU/memory

Alerts:
  - Response latency p95 >1000ms
  - 5xx error rate >0.5%
  - CPU >80% for 15 minutes
```

### Monitoring Stack

**Option 1: Prometheus + Grafana (Recommended)**
```yaml
Components:
  - Prometheus: Metric collection and storage
  - Grafana: Dashboards and visualization
  - Alertmanager: Alert routing and notification
  - Exporters:
      - postgres_exporter: PostgreSQL metrics
      - redis_exporter: Redis metrics
      - celery_exporter: Celery metrics
      - FastAPI: Built-in /metrics endpoint

Cost: Free (self-hosted) or $50-200/month (managed Grafana Cloud)
```

**Option 2: Cloud-native (AWS CloudWatch, GCP Monitoring)**
```yaml
Pros: Integrated with infrastructure, minimal setup
Cons: Higher cost at scale, vendor lock-in
Cost: ~$50-150/month at 90K customers
```

**Option 3: DataDog / New Relic (Enterprise)**
```yaml
Pros: Full-stack observability, APM, alerting
Cons: Expensive ($300-1000+/month)
Cost: Overkill for current scale
```

---

## Scaling Runbook

### Scenario 1: Database CPU >80%

**Symptoms:**
- PostgreSQL CPU sustained >80%
- Query latency degraded (p95 >200ms)
- Connection pool exhaustion

**Diagnosis:**
```bash
# Check slow queries
psql -c "SELECT * FROM pg_stat_statements ORDER BY total_exec_time DESC LIMIT 10;"

# Check active connections
psql -c "SELECT count(*) FROM pg_stat_activity WHERE state = 'active';"

# Check index usage
psql -c "SELECT * FROM pg_stat_user_indexes WHERE idx_scan = 0;"
```

**Resolution:**
1. **Immediate (stop the bleeding):**
   - Scale up database instance (2x vCPU, 2x RAM)
   - Increase connection pool limits
   - Enable query result caching

2. **Short-term (within 24 hours):**
   - Analyze and optimize slow queries
   - Add missing indexes
   - Review and adjust vacuum settings

3. **Long-term (within 1 week):**
   - Consider read replicas if read-heavy
   - Implement query result caching
   - Review application-level optimizations

**Rollback plan:**
- Database snapshot taken before scaling
- Can downgrade if issue was temporary spike

### Scenario 2: Redis Memory >90%

**Symptoms:**
- Redis memory usage >90%
- Evictions occurring (check `INFO stats`)
- Cache hit rate declining

**Diagnosis:**
```bash
# Check memory usage
redis-cli INFO memory

# Check eviction stats
redis-cli INFO stats | grep evicted

# Check keyspace size
redis-cli DBSIZE

# Find large keys
redis-cli --bigkeys
```

**Resolution:**
1. **Immediate:**
   - Scale Redis memory (double current size)
   - Adjust maxmemory-policy if needed
   - Clear low-value keys manually if critical

2. **Short-term:**
   - Review TTL settings (reduce for low-priority data)
   - Identify and remove unnecessary keys
   - Separate cache and broker to different instances

3. **Long-term:**
   - Implement cache warming strategy
   - Use Redis LRU eviction intelligently
   - Consider Redis Cluster if >16GB needed

### Scenario 3: Celery Queue Depth >200

**Symptoms:**
- Task queue growing continuously
- Task wait time >5 minutes
- Background operations delayed

**Diagnosis:**
```bash
# Check queue depth
celery -A backend.workers.celery_app inspect active_queues

# Check worker status
celery -A backend.workers.celery_app inspect stats

# Check for stuck tasks
celery -A backend.workers.celery_app inspect active
```

**Resolution:**
1. **Immediate:**
   - Add 2-4 additional workers to bottleneck queue
   - Increase worker concurrency if CPU allows
   - Purge low-priority tasks if acceptable

2. **Short-term:**
   - Optimize slow tasks (profiling)
   - Implement task batching
   - Review task retry policies

3. **Long-term:**
   - Implement autoscaling based on queue depth
   - Split large tasks into smaller chunks
   - Use task priorities for critical operations

### Scenario 4: API Latency Spike (p95 >1000ms)

**Symptoms:**
- API response latency p95 >1000ms
- User complaints about slow page loads
- Timeout errors

**Diagnosis:**
```bash
# Check API server CPU/memory
top -p $(pgrep -d',' uvicorn)

# Check slow endpoints (if using APM)
# Or check application logs for slow requests

# Check database connection pool
psql -c "SELECT count(*) FROM pg_stat_activity;"

# Run benchmark
python scripts/benchmark.py
```

**Resolution:**
1. **Immediate:**
   - Add Uvicorn workers if CPU <70%
   - Enable/increase response caching
   - Rate limit abusive clients

2. **Short-term:**
   - Identify slow endpoints (profiling)
   - Optimize database queries
   - Add database indexes if needed
   - Scale database if bottleneck

3. **Long-term:**
   - Horizontal scale API (multiple instances + load balancer)
   - Implement CDN for static assets
   - Use async operations for slow tasks

---

## Pre-emptive Scaling Schedule

**Don't wait for alerts.** Scale proactively based on growth trends.

### 90K → 150K Customers
**Timeline:** Monitor growth rate, scale 2 weeks before reaching 150K

**Actions:**
1. Increase PostgreSQL: 2 vCPU → 4 vCPU, 8GB → 16GB RAM
2. Increase Redis: 2GB → 4GB memory
3. Add 2 Celery workers (total: 6 workers)
4. No API scaling needed yet

**Cost:** +$100/month
**Downtime:** 10-15 minutes (database resize)

### 150K → 300K Customers
**Timeline:** Scale 2 weeks before reaching 300K

**Actions:**
1. PostgreSQL: Consider read replica for search/analytics
2. Redis: Split cache and broker to separate instances
3. Add 4 Celery workers (total: 10 workers)
4. Increase Uvicorn workers: 4 → 8

**Cost:** +$200/month (cumulative: +$300/month from baseline)
**Downtime:** None (read replica added online)

### 300K → 500K Customers
**Timeline:** Scale 3 weeks before reaching 500K

**Actions:**
1. PostgreSQL: Increase to 8 vCPU, 32GB RAM
2. Recalculate IVFFlat lists: 300 → 548
3. Redis: Increase cache to 8GB, broker to 4GB
4. Add 6 Celery workers (total: 16 workers)
5. API: Deploy 2nd instance with load balancer

**Cost:** +$400/month (cumulative: +$700/month from baseline)
**Downtime:** 15 minutes (database resize)

### 500K → 1M Customers
**Timeline:** Plan migration 6 weeks before reaching 500K

**Actions:**
1. **Migrate pgvector → Pinecone** (see VECTOR_MIGRATION_GUIDE.md)
2. PostgreSQL: Keep at 8 vCPU OR add 2nd read replica
3. Redis: Consider Redis Cluster (6 nodes)
4. Celery: Autoscale workers (10-30 workers based on load)
5. API: Deploy 3rd instance

**Cost:** +$600/month (cumulative: +$1,000/month from baseline)
**Downtime:** None (Pinecone migration is dual-run, gradual cutover)

---

## Emergency Contacts

**Escalation Path:**
1. On-call engineer (PagerDuty, OpsGenie, etc.)
2. Database admin (for PostgreSQL issues)
3. Infrastructure lead (for scaling decisions)

**Vendor Support:**
- Cloud provider: AWS Support, GCP Support
- Pinecone Support: support@pinecone.io (if migrated)
- Redis Labs: support@redis.com (if using Redis Enterprise)

**Runbook Updates:**
- Review and update quarterly
- Update after each scaling event
- Document lessons learned

---

## Appendix: Quick Reference

### Performance Baselines (90K Customers)
- Vector search: 20-50ms p50
- Full-text search: 10-50ms p50
- Event publish: 1-5ms p50
- Cache operations: <1ms p50
- API response: 50-200ms p95

### Scale Thresholds
| Metric | Warning | Critical | Action |
|--------|---------|----------|--------|
| DB CPU | >70% | >85% | Scale up |
| DB Connections | >80% max | >95% max | Increase pool |
| Redis Memory | >75% | >90% | Scale up |
| Celery Queue | >100 tasks | >200 tasks | Add workers |
| API Latency p95 | >500ms | >1000ms | Scale up/out |

### Cost at a Glance
- 90K: $280/month
- 200K: $450/month (+61%)
- 500K: $800/month (+186%)
- 1M: $1,300/month (+364%)

### Commands
```bash
# Database
psql -c "SELECT * FROM pg_stat_activity;"
python scripts/benchmark.py

# Redis
redis-cli INFO stats
redis-cli INFO memory

# Celery
celery -A backend.workers.celery_app inspect active_queues
celery -A backend.workers.celery_app inspect stats

# API
curl http://localhost:8000/health
python -m locust -f tests/load/locustfile.py --host=http://localhost:8000
```

---

**Remember:** Scale incrementally, monitor closely, optimize before adding hardware.

**Last Updated:** 2026-01-26
**Next Review:** Quarterly or when approaching 150K customers
