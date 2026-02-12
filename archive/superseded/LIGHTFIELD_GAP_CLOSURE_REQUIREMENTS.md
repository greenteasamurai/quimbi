# Lightfield Gap Closure - Detailed Requirements

**Version**: 1.0
**Created**: January 26, 2026
**Status**: Approved
**Framework**: GSD + Ralph Wiggum

---

## 🎯 **Functional Requirements**

### **FR-1: Vector Search System**

#### **FR-1.1: Vector Storage**
**Requirement**: System must store customer behavioral vectors for semantic similarity search
**Acceptance Criteria**:
- [ ] PostgreSQL has pgvector extension installed and enabled
- [ ] `customer_behavior_vectors` table exists with vector(50) column
- [ ] Table has IVFFlat index on thumbprint_vector for cosine similarity
- [ ] Table has foreign key to fact_customer_current(customer_id)
- [ ] Index build completes successfully on test data (100 customers)

**Verification**:
```sql
SELECT * FROM pg_extension WHERE extname = 'vector';
\d customer_behavior_vectors
\di customer_behavior_vectors
```

---

#### **FR-1.2: Vector Generation**
**Requirement**: System must convert fuzzy_memberships JSONB into flat vectors
**Acceptance Criteria**:
- [ ] VectorService class can flatten fuzzy_memberships to List[float]
- [ ] Vector dimension is consistent (50 dimensions)
- [ ] Axis ordering is deterministic (alphabetical)
- [ ] Segment ordering within axis is deterministic (alphabetical)
- [ ] Missing axes filled with zeros
- [ ] Function handles null/empty fuzzy_memberships gracefully

**Verification**:
```python
# Test case
fuzzy_memberships = {
    "purchase_frequency": {"occasional": 0.1, "active": 0.3, "super": 0.6},
    "purchase_value": {"budget": 0.2, "moderate": 0.6, "high": 0.2}
}
vector = VectorService.flatten_fuzzy_memberships(fuzzy_memberships)
assert len(vector) == 50
assert all(0.0 <= v <= 1.0 for v in vector)
```

---

#### **FR-1.3: Vector Upsert**
**Requirement**: System must generate and store vectors for customers
**Acceptance Criteria**:
- [ ] VectorService.upsert_customer_vector(customer_id) creates/updates vector
- [ ] Function fetches customer profile from customer_profiles table
- [ ] Function extracts fuzzy_memberships from profile
- [ ] Function generates vector and stores in customer_behavior_vectors
- [ ] Upsert operation is idempotent (safe to run multiple times)
- [ ] Function returns success/failure status

**Verification**:
```python
result = await VectorService.upsert_customer_vector(12345)
assert result.success == True
# Verify vector exists in DB
```

---

#### **FR-1.4: Similarity Search**
**Requirement**: System must find customers with similar behavioral patterns
**Acceptance Criteria**:
- [ ] VectorService.find_similar_customers(customer_id, top_k) returns similar customers
- [ ] Results are ordered by similarity (most similar first)
- [ ] Results exclude the query customer
- [ ] Results include similarity score (0.0-1.0, higher = more similar)
- [ ] Function handles customer_id not found gracefully
- [ ] Function handles no vectors in database gracefully
- [ ] Query completes in <100ms for top_k=10 on 27K customers

**Verification**:
```python
similar = await VectorService.find_similar_customers(12345, top_k=10)
assert len(similar) <= 10
assert all(c.customer_id != 12345 for c in similar)
assert all(0.0 <= c.similarity <= 1.0 for c in similar)
assert similar[0].similarity >= similar[-1].similarity  # Descending order
```

---

#### **FR-1.5: Vector Backfill**
**Requirement**: System must populate vectors for all existing customers
**Acceptance Criteria**:
- [ ] Backfill script processes all customers in fact_customer_current
- [ ] Processing happens in batches (1000 customers per batch)
- [ ] Script shows progress (e.g., "Processed 5000/27415")
- [ ] Script handles errors gracefully (logs and continues)
- [ ] Script can be run incrementally (only processes missing vectors)
- [ ] Script completes in <30 minutes for 27K customers

**Verification**:
```bash
python scripts/backfill_customer_vectors.py
# Check coverage
SELECT COUNT(*) FROM customer_behavior_vectors;  -- Should be 27415
```

---

#### **FR-1.6: Vector Search API**
**Requirement**: REST API endpoint for customer similarity search
**Acceptance Criteria**:
- [ ] Endpoint: `GET /api/customers/{customer_id}/similar`
- [ ] Query parameter: `top_k` (default=10, max=100)
- [ ] Query parameter: `min_similarity` (optional, 0.0-1.0)
- [ ] Response includes customer details (id, name, archetype, ltv)
- [ ] Response includes similarity score
- [ ] Endpoint returns 404 if customer not found
- [ ] Endpoint returns 422 if customer has no vector
- [ ] Response time <100ms at p99

**Verification**:
```bash
curl http://localhost:8001/api/customers/12345/similar?top_k=10
# Should return JSON with 10 similar customers
```

---

#### **FR-1.7: Pinecone Infrastructure (Unconnected)**
**Requirement**: Pinecone client library installed with abstraction layer
**Acceptance Criteria**:
- [ ] pinecone-client library in requirements.txt
- [ ] VectorStoreInterface abstract class defined
- [ ] PgVectorStore implementation (active)
- [ ] PineconeVectorStore implementation (feature flag OFF)
- [ ] Environment variable: VECTOR_STORE_BACKEND=pgvector (default)
- [ ] Migration guide documented (pgvector → Pinecone)

**Verification**:
```python
# Code exists but not connected
from backend.services.vector_stores import PineconeVectorStore
assert os.getenv("VECTOR_STORE_BACKEND") == "pgvector"
```

---

### **FR-2: Event Streaming System**

#### **FR-2.1: Redis Streams Setup**
**Requirement**: Redis Streams enabled for event publishing
**Acceptance Criteria**:
- [ ] Redis connection supports Streams commands
- [ ] Event stream created: `customer_events`
- [ ] Consumer group created: `event_processors`
- [ ] Stream has retention policy (max 100K messages or 7 days)
- [ ] Connection pool configured for async operations

**Verification**:
```bash
redis-cli XINFO STREAM customer_events
redis-cli XINFO GROUPS customer_events
```

---

#### **FR-2.2: Event Schema**
**Requirement**: Standardized event message format
**Acceptance Criteria**:
- [ ] Event schema defined as Pydantic models
- [ ] Required fields: event_id, event_type, timestamp, customer_id
- [ ] Optional fields: payload, metadata
- [ ] Event types enum: CUSTOMER_CREATED, SEGMENT_CHANGED, CHURN_RISK_CHANGED, etc.
- [ ] Events serialize to/from JSON
- [ ] Schema validation on publish

**Verification**:
```python
from backend.events.schema import CustomerEvent, EventType
event = CustomerEvent(
    event_type=EventType.SEGMENT_CHANGED,
    customer_id=12345,
    payload={"old": "hobbyist", "new": "power_user"}
)
assert event.event_id is not None
assert event.timestamp is not None
```

---

#### **FR-2.3: Event Publisher**
**Requirement**: Service to publish events to Redis Streams
**Acceptance Criteria**:
- [ ] EventPublisher.publish(event) sends to Redis Stream
- [ ] Events published asynchronously (non-blocking)
- [ ] Failed publishes are logged
- [ ] Publisher respects max payload size (1MB)
- [ ] Publisher adds trace_id for observability
- [ ] Publish latency <10ms at p99

**Verification**:
```python
event = CustomerEvent(event_type=EventType.SEGMENT_CHANGED, customer_id=12345)
await EventPublisher.publish(event)
# Verify event in stream
```

---

#### **FR-2.4: Event Consumer Framework**
**Requirement**: Framework to consume and process events
**Acceptance Criteria**:
- [ ] EventConsumer base class for implementing handlers
- [ ] Consumer reads from Redis Stream with consumer group
- [ ] Consumer processes events in order (FIFO per customer)
- [ ] Consumer acknowledges events after processing
- [ ] Failed events go to dead letter queue
- [ ] Consumer can be stopped gracefully

**Verification**:
```python
class TestConsumer(EventConsumer):
    async def handle_event(self, event):
        # Process event
        pass

consumer = TestConsumer()
await consumer.start()
# Should process events from stream
```

---

#### **FR-2.5: Example Event Workflow**
**Requirement**: Working example of event-driven workflow
**Acceptance Criteria**:
- [ ] Customer segment change publishes event
- [ ] SegmentChangeConsumer receives and processes event
- [ ] Consumer logs segment transition
- [ ] (Optional) Consumer triggers downstream action (log only, no actual action)
- [ ] End-to-end latency <100ms

**Verification**:
```python
# Trigger segment change
await update_customer_segment(customer_id=12345, new_segment="power_user")
# Check event was published and consumed (check logs)
```

---

#### **FR-2.6: Kafka Infrastructure (Unconnected)**
**Requirement**: Kafka client library installed with abstraction layer
**Acceptance Criteria**:
- [ ] aiokafka library in requirements.txt
- [ ] EventStreamInterface abstract class defined
- [ ] RedisStreamBackend implementation (active)
- [ ] KafkaStreamBackend implementation (feature flag OFF)
- [ ] Environment variable: EVENT_STREAM_BACKEND=redis (default)
- [ ] Migration guide documented (Redis Streams → Kafka)

**Verification**:
```python
from backend.events.backends import KafkaStreamBackend
assert os.getenv("EVENT_STREAM_BACKEND") == "redis"
```

---

### **FR-3: Full-Text Search (PostgreSQL FTS)**

#### **FR-3.1: FTS Schema Setup**
**Requirement**: PostgreSQL full-text search configured for customers
**Acceptance Criteria**:
- [ ] customer_search_index table created
- [ ] Table has tsvector column for search content
- [ ] GIN index on tsvector column
- [ ] Trigger to auto-update tsvector on customer changes
- [ ] Search content includes: name, email, notes, archetype
- [ ] Index build completes on test data (100 customers)

**Verification**:
```sql
\d customer_search_index
\di customer_search_index
SELECT to_tsvector('english', 'test content');
```

---

#### **FR-3.2: Search Indexing Service**
**Requirement**: Service to populate and update search indexes
**Acceptance Criteria**:
- [ ] SearchIndexer.index_customer(customer_id) creates/updates index
- [ ] Function fetches customer data from fact_customer_current
- [ ] Function builds search document (name + email + archetype + metadata)
- [ ] Function stores tsvector in customer_search_index
- [ ] Indexer handles missing fields gracefully
- [ ] Bulk indexing supports batches (1000 customers at a time)

**Verification**:
```python
await SearchIndexer.index_customer(12345)
# Verify index entry exists
```

---

#### **FR-3.3: Search Query Service**
**Requirement**: Full-text search with ranking and filtering
**Acceptance Criteria**:
- [ ] SearchService.search(query, filters, limit) performs FTS
- [ ] Supports PostgreSQL FTS query syntax (AND, OR, phrase search)
- [ ] Results ranked by ts_rank
- [ ] Supports filters: churn_risk, ltv_min, ltv_max, archetype
- [ ] Supports pagination (offset, limit)
- [ ] Query completes in <50ms for 27K customers
- [ ] Returns customer details + relevance score

**Verification**:
```python
results = await SearchService.search(
    query="high value quilter",
    filters={"churn_risk_min": 0.3},
    limit=20
)
assert len(results) <= 20
assert all(hasattr(r, 'relevance_score') for r in results)
```

---

#### **FR-3.4: Search API Endpoint**
**Requirement**: REST API for full-text search
**Acceptance Criteria**:
- [ ] Endpoint: `GET /api/search/customers`
- [ ] Query parameter: `q` (search query, required)
- [ ] Query parameter: `limit` (default=20, max=100)
- [ ] Query parameter: `offset` (default=0)
- [ ] Filter parameters: `churn_risk_min`, `ltv_min`, `archetype`
- [ ] Response includes customers + relevance scores
- [ ] Response includes total count (for pagination)
- [ ] Response time <50ms at p99

**Verification**:
```bash
curl "http://localhost:8001/api/search/customers?q=power+user&limit=10"
```

---

#### **FR-3.5: Search Backfill**
**Requirement**: Populate search index for all existing customers
**Acceptance Criteria**:
- [ ] Backfill script processes all customers in fact_customer_current
- [ ] Processing happens in batches (1000 customers per batch)
- [ ] Script shows progress
- [ ] Script handles errors gracefully
- [ ] Script can be run incrementally
- [ ] Script completes in <20 minutes for 27K customers

**Verification**:
```bash
python scripts/backfill_search_index.py
SELECT COUNT(*) FROM customer_search_index;  -- Should be 27415
```

---

### **FR-4: Workflow Orchestration (Celery Beat)**

#### **FR-4.1: Celery Configuration**
**Requirement**: Celery configured with Beat scheduler
**Acceptance Criteria**:
- [ ] Celery app initialized in backend/celery_app.py
- [ ] Redis configured as broker and result backend
- [ ] Celery worker starts without errors
- [ ] Celery Beat starts without errors
- [ ] Worker can execute test task successfully
- [ ] Beat can schedule test task successfully

**Verification**:
```bash
celery -A backend.celery_app worker --loglevel=info
celery -A backend.celery_app beat --loglevel=info
```

---

#### **FR-4.2: Task Definitions**
**Requirement**: Celery tasks for existing CRON operations
**Acceptance Criteria**:
- [ ] Task: sync_shopify_orders (incremental sync)
- [ ] Task: sync_customer_emails
- [ ] Task: monthly_resegmentation
- [ ] Task: backfill_vectors (weekly)
- [ ] Task: backfill_search_index (weekly)
- [ ] Each task has retry logic (max 3 attempts)
- [ ] Each task has timeout (prevents hanging)
- [ ] Tasks emit structured logs

**Verification**:
```python
from backend.tasks.sync_tasks import sync_shopify_orders
result = sync_shopify_orders.delay()
assert result.get(timeout=60) is not None
```

---

#### **FR-4.3: Beat Schedule**
**Requirement**: Scheduled execution of tasks
**Acceptance Criteria**:
- [ ] Schedule defined in celery_app.py beat_schedule
- [ ] sync_shopify_orders: daily at 2 AM UTC
- [ ] sync_customer_emails: daily at 3 AM UTC
- [ ] monthly_resegmentation: 1st of month at 2 AM UTC
- [ ] backfill_vectors: weekly on Sunday at 1 AM UTC
- [ ] Schedule persisted in Redis (uses redis beat scheduler)
- [ ] Tasks execute on schedule (verify in logs)

**Verification**:
```bash
# Check schedule
celery -A backend.celery_app inspect scheduled
# Wait for scheduled time and verify execution
```

---

#### **FR-4.4: Task Monitoring**
**Requirement**: Observability for Celery tasks
**Acceptance Criteria**:
- [ ] Task execution logged with structured logging
- [ ] Failed tasks logged with stack trace
- [ ] Task metrics: duration, success rate, retry count
- [ ] Flower dashboard installed and accessible (optional)
- [ ] Dead letter queue for failed tasks
- [ ] Alert mechanism for repeated failures (log-based initially)

**Verification**:
```bash
# Check task logs
grep "sync_shopify_orders" celery.log
# Check Flower (if installed)
open http://localhost:5555
```

---

#### **FR-4.5: Temporal Infrastructure (Unconnected)**
**Requirement**: Temporal client library installed
**Acceptance Criteria**:
- [ ] temporalio library in requirements.txt
- [ ] Temporal workflow example defined (commented out)
- [ ] Documentation comparing Celery vs Temporal
- [ ] Migration guide: when to use Temporal over Celery

**Verification**:
```python
from temporalio import workflow
# Library imports successfully
```

---

### **FR-5: Performance & Scale**

#### **FR-5.1: Load Testing Suite**
**Requirement**: Automated load testing with Locust
**Acceptance Criteria**:
- [ ] Locust installed in requirements.txt
- [ ] Load test scenarios for key endpoints:
  - Vector similarity search
  - Full-text search
  - Customer profile fetch
  - Event publishing
- [ ] Test can simulate 100 concurrent users
- [ ] Test generates performance report (HTML)
- [ ] Test identifies bottlenecks

**Verification**:
```bash
locust -f tests/load/locustfile.py --headless -u 100 -r 10 --run-time 5m
```

---

#### **FR-5.2: Performance Benchmarks**
**Requirement**: Documented performance baselines
**Acceptance Criteria**:
- [ ] Vector search: p99 latency documented
- [ ] Full-text search: p99 latency documented
- [ ] API throughput: req/sec documented
- [ ] Database query performance: slow queries identified
- [ ] Results documented in PERFORMANCE_BENCHMARKS.md
- [ ] Benchmarks run on production-like data (27K customers)

**Verification**:
```bash
# Read benchmark doc
cat PERFORMANCE_BENCHMARKS.md
# Should show all metrics
```

---

#### **FR-5.3: Database Optimization**
**Requirement**: Database queries optimized for performance
**Acceptance Criteria**:
- [ ] All queries use appropriate indexes
- [ ] Connection pooling configured (min=10, max=50)
- [ ] Slow query logging enabled (>1000ms)
- [ ] EXPLAIN ANALYZE run on critical queries
- [ ] N+1 query problems identified and fixed
- [ ] Query plan changes documented

**Verification**:
```sql
EXPLAIN ANALYZE SELECT ... FROM customer_behavior_vectors ...;
-- Should use index scan, not sequential scan
```

---

#### **FR-5.4: Scaling Documentation**
**Requirement**: Playbook for scaling to 10x and 100x
**Acceptance Criteria**:
- [ ] Current capacity documented (27K customers)
- [ ] 10x scaling plan documented (270K customers)
  - What changes are needed
  - When to migrate infrastructure
  - Cost implications
- [ ] 100x scaling plan documented (2.7M customers)
  - Database sharding strategy
  - Pinecone migration
  - Kafka migration
- [ ] Migration runbooks for each infrastructure piece

**Verification**:
```bash
cat docs/SCALING_PLAYBOOK.md
# Should have detailed 10x and 100x plans
```

---

## 🛡️ **Non-Functional Requirements**

### **NFR-1: Performance**
- Vector similarity search: <100ms at p99 (27K customers)
- Full-text search: <50ms at p99 (27K customers)
- Event publish latency: <10ms at p99
- API throughput: ≥100 requests/sec sustained
- Database connection pool: <50 active connections

### **NFR-2: Reliability**
- Celery task success rate: ≥99%
- Event delivery: At-least-once semantics
- System uptime: ≥99% (Railway SLA)
- Data consistency: Strong consistency for writes
- Graceful degradation: System works if vector search unavailable

### **NFR-3: Maintainability**
- All code has type hints (mypy strict mode)
- All public functions have docstrings
- Test coverage ≥80% for new code
- Architecture Decision Records (ADRs) for major choices
- Migration guides for infrastructure changes

### **NFR-4: Security**
- API authentication required (existing auth system)
- No sensitive data in logs
- Vector data encrypted at rest (PostgreSQL encryption)
- Event payloads don't include PII unless necessary
- Rate limiting on search endpoints

### **NFR-5: Observability**
- Structured logging for all services
- Prometheus metrics for key operations
- Request tracing with correlation IDs
- Error tracking with stack traces
- Performance monitoring for slow operations

---

## ✅ **Acceptance Testing**

### **System Integration Test**
```python
async def test_end_to_end_workflow():
    # 1. Create customer with behavioral data
    customer_id = await create_test_customer()

    # 2. Generate and store vector
    await VectorService.upsert_customer_vector(customer_id)

    # 3. Find similar customers
    similar = await VectorService.find_similar_customers(customer_id, top_k=5)
    assert len(similar) == 5

    # 4. Search for customer
    results = await SearchService.search(query="test customer")
    assert any(r.customer_id == customer_id for r in results)

    # 5. Publish event
    event = CustomerEvent(event_type=EventType.CUSTOMER_CREATED, customer_id=customer_id)
    await EventPublisher.publish(event)

    # 6. Verify event consumed (check logs)
    # Wait for consumer processing
    await asyncio.sleep(1)

    # Cleanup
    await delete_test_customer(customer_id)
```

---

## 📊 **Success Metrics**

### **Technical Metrics**
- [ ] All acceptance criteria met
- [ ] All tests passing (unit + integration)
- [ ] Performance benchmarks meet targets
- [ ] Zero regressions in existing functionality
- [ ] Code review approved

### **Documentation Metrics**
- [ ] Architecture diagrams created
- [ ] API documentation updated
- [ ] Migration guides written
- [ ] ADRs for major decisions
- [ ] Demo script ready

### **Interview Readiness**
- [ ] Can demo vector search live
- [ ] Can explain event architecture
- [ ] Can discuss Celery vs Temporal
- [ ] Can show performance benchmarks
- [ ] Can walk through scaling plan

---

**Next**: See LIGHTFIELD_GAP_CLOSURE_TASKS.md for atomic task breakdown
