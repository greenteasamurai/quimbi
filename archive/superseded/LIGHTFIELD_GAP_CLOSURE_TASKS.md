# Lightfield Gap Closure - Atomic Tasks

**Version**: 1.0
**Created**: January 26, 2026
**Framework**: GSD + Ralph Wiggum
**Status**: Ready for Execution

---

## 📋 **Task Execution Order**

Tasks are organized by phase. Execute in sequence or parallel where independent.

---

## **PHASE 1: VECTOR SEARCH**

### **Task VS-001: Install pgvector Extension**

```xml
<task type="auto" id="vs-001">
  <name>Install pgvector extension in PostgreSQL</name>

  <context>
    Need vector similarity search for customer behavioral patterns.
    PostgreSQL already running on Railway at turntable.proxy.rlwy.net.
    This is foundational - all vector features depend on this.
  </context>

  <files>
    - quimbi-AI-brain/alembic/versions/XXX_add_pgvector.py (create new)
    - quimbi-AI-brain/requirements.txt
  </files>

  <action>
    1. Add pgvector to requirements.txt (version 0.3.6 or latest)
    2. Create Alembic migration file:
       - Migration name: "add_pgvector_extension"
       - upgrade(): CREATE EXTENSION IF NOT EXISTS vector;
       - downgrade(): DROP EXTENSION IF EXISTS vector CASCADE;
    3. Test migration can be generated: alembic revision --autogenerate -m "add pgvector"
    4. Do NOT run migration yet (will run in next task)
  </action>

  <verify>
    - [ ] pgvector appears in requirements.txt
    - [ ] Migration file exists in alembic/versions/
    - [ ] Migration file contains CREATE EXTENSION vector
    - [ ] Migration file has upgrade() and downgrade() functions
    - [ ] No syntax errors in migration file
  </verify>

  <done>
    When all verification passes, output: <promise>PGVECTOR_MIGRATION_READY</promise>
  </done>

  <max_iterations>10</max_iterations>
</task>
```

---

### **Task VS-002: Create Vector Storage Tables**

```xml
<task type="auto" id="vs-002">
  <name>Create customer_behavior_vectors table with indexes</name>

  <context>
    pgvector extension will be installed.
    Need table to store 50-dimensional behavioral vectors.
    Use IVFFlat index for fast cosine similarity search.
  </context>

  <files>
    - quimbi-AI-brain/alembic/versions/XXX_create_vector_tables.py (create new)
  </files>

  <action>
    1. Create Alembic migration file: "create_vector_tables"
    2. In upgrade():
       CREATE TABLE customer_behavior_vectors (
           customer_id BIGINT PRIMARY KEY REFERENCES fact_customer_current(customer_id),
           thumbprint_vector vector(50) NOT NULL,
           snapshot_date DATE DEFAULT CURRENT_DATE,
           created_at TIMESTAMP DEFAULT NOW(),
           updated_at TIMESTAMP DEFAULT NOW()
       );
    3. Create IVFFlat index for cosine similarity:
       CREATE INDEX customer_vectors_idx ON customer_behavior_vectors
       USING ivfflat (thumbprint_vector vector_cosine_ops)
       WITH (lists = 100);
    4. In downgrade():
       DROP TABLE IF EXISTS customer_behavior_vectors CASCADE;
    5. Test migration syntax is valid
  </action>

  <verify>
    - [ ] Migration file created
    - [ ] Table definition includes vector(50) column
    - [ ] Primary key on customer_id
    - [ ] Foreign key to fact_customer_current
    - [ ] IVFFlat index created with cosine ops
    - [ ] Downgrade function drops table
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>VECTOR_TABLES_READY</promise>
  </done>

  <max_iterations>15</max_iterations>
</task>
```

---

### **Task VS-003: Create Vector Service Module**

```xml
<task type="auto" id="vs-003">
  <name>Create VectorService for vector operations</name>

  <context>
    Need service layer to handle vector generation and similarity search.
    Service will flatten fuzzy_memberships JSONB into vectors.
    Must be testable and follow existing code patterns.
  </context>

  <files>
    - quimbi-AI-brain/backend/services/vector_service.py (create new)
    - quimbi-AI-brain/backend/services/__init__.py (update)
  </files>

  <action>
    1. Create backend/services/vector_service.py
    2. Define VectorService class with methods:
       - flatten_fuzzy_memberships(fuzzy_memberships: Dict) -> List[float]
         * Extract all axes alphabetically
         * For each axis, extract segments alphabetically
         * Append membership scores to vector
         * Pad to 50 dimensions if needed
         * Return List[float] of length 50

       - async upsert_customer_vector(customer_id: int, session: AsyncSession) -> bool
         * Fetch customer profile from customer_profiles or fact_customer_current
         * Extract fuzzy_memberships JSONB field
         * Call flatten_fuzzy_memberships()
         * Insert/update into customer_behavior_vectors
         * Return True on success, False on failure

       - async find_similar_customers(customer_id: int, top_k: int, session: AsyncSession) -> List[SimilarCustomer]
         * Get query customer's vector
         * Use pgvector <=> operator for cosine distance
         * Order by distance ASC (smaller = more similar)
         * Exclude query customer from results
         * Return top_k results with similarity scores

    3. Add type hints to all functions
    4. Add docstrings to all functions
    5. Follow async/await patterns used in existing services
  </action>

  <verify>
    - [ ] File created at correct path
    - [ ] VectorService class defined
    - [ ] flatten_fuzzy_memberships method exists with correct signature
    - [ ] upsert_customer_vector method exists with async
    - [ ] find_similar_customers method exists with async
    - [ ] All methods have type hints
    - [ ] All methods have docstrings
    - [ ] No syntax errors (python -m py_compile)
  </verify>

  <done>
    When all verification passes, output: <promise>VECTOR_SERVICE_READY</promise>
  </done>

  <max_iterations>20</max_iterations>
</task>
```

---

### **Task VS-004: Add Vector Search API Endpoint**

```xml
<task type="auto" id="vs-004">
  <name>Add /api/customers/{id}/similar endpoint</name>

  <context>
    Vector service is ready. Need REST API endpoint for similarity search.
    Endpoint should integrate with existing FastAPI router structure.
  </context>

  <files>
    - quimbi-AI-brain/backend/api/routers/customers.py (update)
  </files>

  <action>
    1. Open backend/api/routers/customers.py
    2. Import VectorService from backend.services.vector_service
    3. Add new endpoint:
       @router.get("/api/customers/{customer_id}/similar")
       async def find_similar_customers(
           customer_id: int,
           top_k: int = Query(default=10, le=100),
           min_similarity: Optional[float] = Query(default=None, ge=0.0, le=1.0),
           db: AsyncSession = Depends(get_db)
       ):
           # Get similar customers using VectorService
           # Filter by min_similarity if provided
           # Return JSON response with customer details + similarity scores
    4. Add proper error handling (404 if customer not found, 422 if no vector)
    5. Add response model if needed
    6. Follow existing endpoint patterns in the file
  </action>

  <verify>
    - [ ] Endpoint added to customers router
    - [ ] Uses VectorService.find_similar_customers
    - [ ] Has query parameters: top_k, min_similarity
    - [ ] Returns proper JSON response
    - [ ] Has error handling
    - [ ] Follows existing code style
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>VECTOR_API_READY</promise>
  </done>

  <max_iterations>15</max_iterations>
</task>
```

---

### **Task VS-005: Create Vector Backfill Script**

```xml
<task type="auto" id="vs-005">
  <name>Create script to backfill vectors for existing customers</name>

  <context>
    27K+ customers exist in fact_customer_current.
    Need to generate vectors for all of them.
    Process in batches to avoid memory issues.
  </context>

  <files>
    - quimbi-AI-brain/scripts/backfill_customer_vectors.py (create new)
  </files>

  <action>
    1. Create scripts/backfill_customer_vectors.py
    2. Script should:
       - Connect to database using DATABASE_URL
       - Query all customer_ids from fact_customer_current (or customer_profiles)
       - Process in batches of 1000
       - For each batch:
         * Call VectorService.upsert_customer_vector for each customer
         * Log progress: "Processed 5000/27415 (18%)"
         * Handle errors gracefully (log and continue)
       - Show summary at end:
         * Total processed
         * Success count
         * Error count
         * Duration
    3. Add argparse for options:
       --batch-size (default 1000)
       --dry-run (test mode)
       --resume (skip existing vectors)
    4. Use asyncio for async database operations
  </action>

  <verify>
    - [ ] Script file created
    - [ ] Uses VectorService for vector generation
    - [ ] Processes in batches
    - [ ] Shows progress messages
    - [ ] Handles errors gracefully
    - [ ] Has command-line arguments
    - [ ] Can run in dry-run mode
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>BACKFILL_SCRIPT_READY</promise>
  </done>

  <max_iterations>20</max_iterations>
</task>
```

---

### **Task VS-006: Add Pinecone Infrastructure (Unconnected)**

```xml
<task type="auto" id="vs-006">
  <name>Add Pinecone client library and abstraction layer</name>

  <context>
    Vector search working with pgvector.
    Add Pinecone infrastructure for future migration.
    DO NOT connect it - just create the abstraction.
  </context>

  <files>
    - quimbi-AI-brain/requirements.txt (update)
    - quimbi-AI-brain/backend/services/vector_stores/__init__.py (create new)
    - quimbi-AI-brain/backend/services/vector_stores/base.py (create new)
    - quimbi-AI-brain/backend/services/vector_stores/pgvector_store.py (create new)
    - quimbi-AI-brain/backend/services/vector_stores/pinecone_store.py (create new)
    - quimbi-AI-brain/docs/VECTOR_MIGRATION_GUIDE.md (create new)
  </files>

  <action>
    1. Add pinecone-client==5.0.1 to requirements.txt
    2. Create vector_stores package directory structure
    3. Create base.py with VectorStoreInterface (ABC):
       - abstract methods: upsert, search, delete
    4. Create pgvector_store.py implementing VectorStoreInterface:
       - Move VectorService logic here
       - This is the ACTIVE implementation
    5. Create pinecone_store.py implementing VectorStoreInterface:
       - Implement methods but with feature flag check
       - If VECTOR_STORE_BACKEND != "pinecone", raise NotImplementedError
       - Add TODO comments for actual implementation
    6. Create VECTOR_MIGRATION_GUIDE.md:
       - When to migrate (customer count thresholds)
       - How to migrate (step-by-step)
       - Cost comparison
    7. Update VectorService to use factory pattern:
       - get_vector_store() returns pgvector by default
  </action>

  <verify>
    - [ ] pinecone-client in requirements.txt
    - [ ] VectorStoreInterface defined with abstract methods
    - [ ] PgVectorStore implements all interface methods
    - [ ] PineconeStore has stub implementations
    - [ ] Factory function returns pgvector by default
    - [ ] Migration guide exists and has content
    - [ ] No breaking changes to existing VectorService usage
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>PINECONE_INFRA_READY</promise>
  </done>

  <max_iterations>25</max_iterations>
</task>
```

---

## **PHASE 2: EVENT STREAMING**

### **Task ES-001: Setup Redis Streams**

```xml
<task type="auto" id="es-001">
  <name>Configure Redis Streams for event publishing</name>

  <context>
    Redis already installed and configured for caching.
    Need to enable Streams module and create event streams.
  </context>

  <files>
    - quimbi-AI-brain/backend/core/redis_client.py (update or create)
    - quimbi-AI-brain/requirements.txt (verify redis[streams])
  </files>

  <action>
    1. Verify redis dependency supports streams: redis[streams]==5.2.0
    2. Create or update redis_client.py:
       - Add async Redis client for Streams
       - Add connection pool configuration
       - Add stream creation function
    3. Add initialization code:
       - Create stream: "customer_events"
       - Create consumer group: "event_processors"
       - Set max length: 100000 (with MAXLEN ~)
    4. Add health check function (ping stream)
  </action>

  <verify>
    - [ ] redis dependency supports streams
    - [ ] Redis client configured for async operations
    - [ ] Stream creation function exists
    - [ ] Consumer group creation function exists
    - [ ] Health check function exists
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>REDIS_STREAMS_READY</promise>
  </done>

  <max_iterations>15</max_iterations>
</task>
```

---

### **Task ES-002: Define Event Schema**

```xml
<task type="auto" id="es-002">
  <name>Create Pydantic models for event messages</name>

  <context>
    Need standardized event format for all events in the system.
    Use Pydantic for validation and serialization.
  </context>

  <files>
    - quimbi-AI-brain/backend/events/__init__.py (create new)
    - quimbi-AI-brain/backend/events/schema.py (create new)
  </files>

  <action>
    1. Create backend/events/ package
    2. Create schema.py with:
       - EventType enum (CUSTOMER_CREATED, SEGMENT_CHANGED, CHURN_RISK_CHANGED, etc.)
       - BaseEvent (Pydantic model):
         * event_id: UUID (auto-generated)
         * event_type: EventType
         * timestamp: datetime (auto-generated)
         * trace_id: Optional[str]
       - CustomerEvent(BaseEvent):
         * customer_id: int
         * payload: Dict[str, Any]
         * metadata: Optional[Dict]
    3. Add serialization methods:
       - to_dict() -> Dict
       - from_dict(data: Dict) -> CustomerEvent
    4. Add validation logic
  </action>

  <verify>
    - [ ] events package created
    - [ ] EventType enum defined with at least 5 event types
    - [ ] BaseEvent model defined with required fields
    - [ ] CustomerEvent model defined
    - [ ] Serialization methods exist
    - [ ] Models have type hints
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>EVENT_SCHEMA_READY</promise>
  </done>

  <max_iterations>15</max_iterations>
</task>
```

---

### **Task ES-003: Create Event Publisher**

```xml
<task type="auto" id="es-003">
  <name>Create EventPublisher service for Redis Streams</name>

  <context>
    Event schema defined. Redis Streams configured.
    Need service to publish events to stream.
  </context>

  <files>
    - quimbi-AI-brain/backend/events/publisher.py (create new)
  </files>

  <action>
    1. Create publisher.py with EventPublisher class
    2. Implement async publish(event: CustomerEvent) method:
       - Serialize event to dict
       - Add trace_id if not present
       - Publish to Redis Stream using XADD
       - Return event_id
       - Handle errors (log and optionally retry)
    3. Add batch publishing: publish_batch(events: List[CustomerEvent])
    4. Add max payload size check (1MB limit)
    5. Add metrics/logging for published events
  </action>

  <verify>
    - [ ] EventPublisher class created
    - [ ] publish() method exists with async
    - [ ] Uses Redis XADD command
    - [ ] Handles errors gracefully
    - [ ] Has batch publishing method
    - [ ] Has payload size validation
    - [ ] Has logging
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>EVENT_PUBLISHER_READY</promise>
  </done>

  <max_iterations>15</max_iterations>
</task>
```

---

### **Task ES-004: Create Event Consumer Framework**

```xml
<task type="auto" id="es-004">
  <name>Create base EventConsumer class for processing events</name>

  <context>
    Publisher ready. Need consumer framework.
    Consumers read from Redis Stream and process events.
  </context>

  <files>
    - quimbi-AI-brain/backend/events/consumer.py (create new)
  </files>

  <action>
    1. Create consumer.py with EventConsumer base class
    2. Implement:
       - __init__(consumer_group: str, consumer_name: str)
       - async start() - main event loop
       - async handle_event(event: CustomerEvent) - abstract method
       - async acknowledge(event_id: str)
       - async handle_error(event: CustomerEvent, error: Exception)
    3. Consumer should:
       - Read from stream using XREADGROUP
       - Deserialize events from dict to CustomerEvent
       - Call handle_event() for each event
       - Acknowledge successful events
       - Move failed events to dead letter queue
       - Support graceful shutdown
    4. Add logging for all operations
  </action>

  <verify>
    - [ ] EventConsumer base class created
    - [ ] start() method implements event loop with XREADGROUP
    - [ ] handle_event() is abstract method
    - [ ] Acknowledgment logic exists
    - [ ] Error handling exists
    - [ ] Graceful shutdown support
    - [ ] Logging in place
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>EVENT_CONSUMER_READY</promise>
  </done>

  <max_iterations>20</max_iterations>
</task>
```

---

### **Task ES-005: Create Example Event Workflow**

```xml
<task type="auto" id="es-005">
  <name>Implement segment change event workflow</name>

  <context>
    Publisher and consumer ready. Create working example.
    When customer segment changes, publish event and log it.
  </context>

  <files>
    - quimbi-AI-brain/backend/events/consumers/segment_change_consumer.py (create new)
    - quimbi-AI-brain/backend/services/customer_service.py (update - add event publishing)
  </files>

  <action>
    1. Create SegmentChangeConsumer(EventConsumer):
       - Implement handle_event() to log segment transitions
       - Extract old_segment and new_segment from payload
       - Log: "Customer {id} transitioned: {old} -> {new}"
       - (Optional) Add TODO comment for future actions (campaigns, alerts)
    2. Update customer segment update logic:
       - Find where segments are updated in codebase
       - After segment update, publish SEGMENT_CHANGED event
       - Include old and new segment in payload
    3. Add integration test:
       - Update customer segment
       - Verify event published to stream
       - Verify consumer processes it (check logs)
  </action>

  <verify>
    - [ ] SegmentChangeConsumer created
    - [ ] handle_event() logs segment transitions
    - [ ] Event publishing added to segment update logic
    - [ ] Integration test exists
    - [ ] Test can verify end-to-end flow
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>EVENT_WORKFLOW_READY</promise>
  </done>

  <max_iterations>20</max_iterations>
</task>
```

---

### **Task ES-006: Add Kafka Infrastructure (Unconnected)**

```xml
<task type="auto" id="es-006">
  <name>Add Kafka client library and abstraction layer</name>

  <context>
    Event streaming working with Redis Streams.
    Add Kafka infrastructure for future migration.
    DO NOT connect it - just create the abstraction.
  </context>

  <files>
    - quimbi-AI-brain/requirements.txt (update)
    - quimbi-AI-brain/backend/events/backends/__init__.py (create new)
    - quimbi-AI-brain/backend/events/backends/base.py (create new)
    - quimbi-AI-brain/backend/events/backends/redis_backend.py (create new)
    - quimbi-AI-brain/backend/events/backends/kafka_backend.py (create new)
    - quimbi-AI-brain/docs/EVENT_MIGRATION_GUIDE.md (create new)
  </files>

  <action>
    1. Add aiokafka==0.11.0 to requirements.txt
    2. Create event backends package
    3. Create EventStreamInterface (ABC):
       - abstract methods: publish, consume, acknowledge
    4. Create RedisStreamBackend implementing interface:
       - Move Redis Streams logic here
       - This is the ACTIVE implementation
    5. Create KafkaStreamBackend implementing interface:
       - Stub implementations with feature flag check
       - If EVENT_STREAM_BACKEND != "kafka", raise NotImplementedError
    6. Create EVENT_MIGRATION_GUIDE.md:
       - When to migrate (throughput thresholds)
       - How to migrate
       - Comparison table (Redis vs Kafka)
    7. Update EventPublisher/Consumer to use factory pattern
  </action>

  <verify>
    - [ ] aiokafka in requirements.txt
    - [ ] EventStreamInterface defined
    - [ ] RedisStreamBackend implements all methods
    - [ ] KafkaStreamBackend has stub implementations
    - [ ] Factory returns Redis by default
    - [ ] Migration guide exists
    - [ ] No breaking changes
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>KAFKA_INFRA_READY</promise>
  </done>

  <max_iterations>25</max_iterations>
</task>
```

---

## **PHASE 3: FULL-TEXT SEARCH (PostgreSQL FTS)**

### **Task FTS-001: Create Search Index Schema**

```xml
<task type="auto" id="fts-001">
  <name>Create PostgreSQL full-text search index tables</name>

  <context>
    Using PostgreSQL FTS (not Typesense) per user preference.
    Need tsvector column and GIN index for fast search.
  </context>

  <files>
    - quimbi-AI-brain/alembic/versions/XXX_create_search_index.py (create new)
  </files>

  <action>
    1. Create Alembic migration: "create_search_index"
    2. In upgrade():
       CREATE TABLE customer_search_index (
           customer_id BIGINT PRIMARY KEY REFERENCES fact_customer_current(customer_id),
           search_vector tsvector NOT NULL,
           customer_name TEXT,
           customer_email TEXT,
           archetype_name TEXT,
           notes TEXT,
           updated_at TIMESTAMP DEFAULT NOW()
       );
    3. Create GIN index on search_vector:
       CREATE INDEX customer_search_idx ON customer_search_index
       USING gin(search_vector);
    4. Create trigger function to auto-update tsvector:
       CREATE FUNCTION update_customer_search_vector() RETURNS trigger AS $$
       BEGIN
         NEW.search_vector :=
           setweight(to_tsvector('english', coalesce(NEW.customer_name, '')), 'A') ||
           setweight(to_tsvector('english', coalesce(NEW.customer_email, '')), 'B') ||
           setweight(to_tsvector('english', coalesce(NEW.archetype_name, '')), 'C') ||
           setweight(to_tsvector('english', coalesce(NEW.notes, '')), 'D');
         RETURN NEW;
       END;
       $$ LANGUAGE plpgsql;
    5. Create trigger:
       CREATE TRIGGER update_search_vector
       BEFORE INSERT OR UPDATE ON customer_search_index
       FOR EACH ROW EXECUTE FUNCTION update_customer_search_vector();
    6. Add downgrade() to drop everything
  </action>

  <verify>
    - [ ] Migration file created
    - [ ] Table has tsvector column
    - [ ] GIN index on search_vector
    - [ ] Trigger function defined
    - [ ] Trigger attached to table
    - [ ] Weighted search (A=name, B=email, C=archetype, D=notes)
    - [ ] Downgrade function exists
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>SEARCH_SCHEMA_READY</promise>
  </done>

  <max_iterations>20</max_iterations>
</task>
```

---

### **Task FTS-002: Create Search Indexing Service**

```xml
<task type="auto" id="fts-002">
  <name>Create SearchIndexer service</name>

  <context>
    Search schema ready. Need service to populate and update indexes.
  </context>

  <files>
    - quimbi-AI-brain/backend/services/search_service.py (create new)
  </files>

  <action>
    1. Create search_service.py with SearchIndexer class
    2. Implement:
       - async index_customer(customer_id: int, session: AsyncSession)
         * Fetch customer from fact_customer_current
         * Extract name, email, archetype, notes
         * Insert/update into customer_search_index
         * Trigger will auto-update tsvector

       - async index_batch(customer_ids: List[int], session: AsyncSession)
         * Batch process multiple customers
         * Use bulk insert for performance

       - async delete_customer_index(customer_id: int, session: AsyncSession)
         * Remove from search index
    3. Add error handling and logging
  </action>

  <verify>
    - [ ] SearchIndexer class created
    - [ ] index_customer() method exists
    - [ ] index_batch() method exists
    - [ ] delete_customer_index() method exists
    - [ ] All methods have type hints
    - [ ] Error handling in place
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>SEARCH_INDEXER_READY</promise>
  </done>

  <max_iterations>15</max_iterations>
</task>
```

---

### **Task FTS-003: Create Search Query Service**

```xml
<task type="auto" id="fts-003">
  <name>Create SearchService for querying</name>

  <context>
    Search index populated. Need query service with ranking and filtering.
  </context>

  <files>
    - quimbi-AI-brain/backend/services/search_service.py (update)
  </files>

  <action>
    1. Add SearchService class to search_service.py
    2. Implement:
       - async search(
           query: str,
           filters: Optional[Dict] = None,
           limit: int = 20,
           offset: int = 0,
           session: AsyncSession
         ) -> SearchResults
         * Parse query into tsquery
         * Use ts_rank for relevance scoring
         * Apply filters (churn_risk, ltv, archetype) via JOINs
         * Order by relevance (ts_rank DESC)
         * Support pagination (LIMIT, OFFSET)
         * Return results with relevance scores
    3. Add support for operators:
       - AND: "power user"
       - OR: "power | super"
       - Phrase: "'power user'"
    4. Add filter support by joining fact_customer_current
  </action>

  <verify>
    - [ ] SearchService class created
    - [ ] search() method exists
    - [ ] Uses to_tsquery for query parsing
    - [ ] Uses ts_rank for relevance
    - [ ] Supports filters (churn_risk, ltv, archetype)
    - [ ] Supports pagination
    - [ ] Returns relevance scores
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>SEARCH_QUERY_READY</promise>
  </done>

  <max_iterations>20</max_iterations>
</task>
```

---

### **Task FTS-004: Add Search API Endpoint**

```xml
<task type="auto" id="fts-004">
  <name>Add /api/search/customers endpoint</name>

  <context>
    Search service ready. Need REST API endpoint.
  </context>

  <files>
    - quimbi-AI-brain/backend/api/routers/search.py (create new)
    - quimbi-AI-brain/backend/main.py (update to include router)
  </files>

  <action>
    1. Create search.py router
    2. Add endpoint:
       @router.get("/api/search/customers")
       async def search_customers(
           q: str = Query(..., min_length=1),
           limit: int = Query(default=20, le=100),
           offset: int = Query(default=0, ge=0),
           churn_risk_min: Optional[float] = None,
           ltv_min: Optional[float] = None,
           archetype: Optional[str] = None,
           db: AsyncSession = Depends(get_db)
       ):
           # Use SearchService.search()
           # Build filters dict from query params
           # Return results with total count
    3. Add response model for type safety
    4. Add error handling
    5. Include router in main.py
  </action>

  <verify>
    - [ ] search.py router created
    - [ ] Endpoint defined with all query params
    - [ ] Uses SearchService
    - [ ] Returns JSON response with results + total
    - [ ] Router included in main.py
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>SEARCH_API_READY</promise>
  </done>

  <max_iterations>15</max_iterations>
</task>
```

---

### **Task FTS-005: Create Search Backfill Script**

```xml
<task type="auto" id="fts-005">
  <name>Create script to backfill search index</name>

  <context>
    27K customers need to be indexed.
    Process in batches for performance.
  </context>

  <files>
    - quimbi-AI-brain/scripts/backfill_search_index.py (create new)
  </files>

  <action>
    1. Create backfill_search_index.py
    2. Script should:
       - Fetch all customer_ids from fact_customer_current
       - Process in batches of 1000
       - Use SearchIndexer.index_batch()
       - Show progress
       - Handle errors gracefully
       - Show summary
    3. Add argparse options (--batch-size, --dry-run)
  </action>

  <verify>
    - [ ] Script created
    - [ ] Uses SearchIndexer.index_batch
    - [ ] Processes in batches
    - [ ] Shows progress
    - [ ] Has command-line options
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>SEARCH_BACKFILL_READY</promise>
  </done>

  <max_iterations>15</max_iterations>
</task>
```

---

## **PHASE 4: WORKFLOW ORCHESTRATION (CELERY BEAT)**

### **Task WF-001: Configure Celery**

```xml
<task type="auto" id="wf-001">
  <name>Initialize Celery app with Beat scheduler</name>

  <context>
    Celery already in requirements.txt but not configured.
    Need celery_app.py with Beat schedule.
  </context>

  <files>
    - quimbi-AI-brain/backend/celery_app.py (create new)
    - quimbi-AI-brain/backend/__init__.py (verify imports work)
  </files>

  <action>
    1. Create backend/celery_app.py
    2. Initialize Celery:
       from celery import Celery
       from celery.schedules import crontab

       app = Celery('quimbi_brain')
       app.config_from_object({
           'broker_url': os.getenv('REDIS_URL'),
           'result_backend': os.getenv('REDIS_URL'),
           'task_serializer': 'json',
           'accept_content': ['json'],
           'result_serializer': 'json',
           'timezone': 'UTC',
           'enable_utc': True,
       })
    3. Define beat_schedule (empty for now, will add in next task)
    4. Add task discovery:
       app.autodiscover_tasks(['backend.tasks'])
    5. Test Celery can start:
       celery -A backend.celery_app worker --loglevel=info
  </action>

  <verify>
    - [ ] celery_app.py created
    - [ ] Celery app initialized
    - [ ] Config includes broker and backend
    - [ ] Autodiscovery configured
    - [ ] No syntax errors
    - [ ] Worker can start without errors
  </verify>

  <done>
    When all verification passes, output: <promise>CELERY_CONFIGURED</promise>
  </done>

  <max_iterations>15</max_iterations>
</task>
```

---

### **Task WF-002: Create Celery Tasks**

```xml
<task type="auto" id="wf-002">
  <name>Create Celery tasks for scheduled operations</name>

  <context>
    Celery configured. Need task definitions for CRON operations.
    Migrate existing scripts to Celery tasks.
  </context>

  <files>
    - quimbi-AI-brain/backend/tasks/__init__.py (create new)
    - quimbi-AI-brain/backend/tasks/sync_tasks.py (create new)
    - quimbi-AI-brain/backend/tasks/ml_tasks.py (create new)
  </files>

  <action>
    1. Create backend/tasks/ package
    2. Create sync_tasks.py with:
       @app.task(bind=True, max_retries=3)
       def sync_shopify_orders(self):
           # Call existing sync script logic
           # Use incremental sync
           # Return success/failure

       @app.task(bind=True, max_retries=3)
       def sync_customer_emails(self):
           # Call existing sync script logic
           # Return success/failure
    3. Create ml_tasks.py with:
       @app.task(bind=True, max_retries=3)
       def monthly_resegmentation(self):
           # Call existing segmentation script
           # Return success/failure

       @app.task(bind=True, max_retries=3)
       def backfill_vectors(self):
           # Call vector backfill script
           # Return success/failure
    4. Add error handling and logging to each task
    5. Add task timeouts (prevent hanging)
  </action>

  <verify>
    - [ ] tasks package created
    - [ ] sync_tasks.py exists with 2 tasks
    - [ ] ml_tasks.py exists with 2 tasks
    - [ ] All tasks have retry logic
    - [ ] All tasks have error handling
    - [ ] All tasks have logging
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>CELERY_TASKS_READY</promise>
  </done>

  <max_iterations>20</max_iterations>
</task>
```

---

### **Task WF-003: Configure Beat Schedule**

```xml
<task type="auto" id="wf-003">
  <name>Add Beat schedule for task scheduling</name>

  <context>
    Celery tasks defined. Need Beat schedule for automatic execution.
  </context>

  <files>
    - quimbi-AI-brain/backend/celery_app.py (update)
  </files>

  <action>
    1. Update celery_app.py to add beat_schedule:
       app.conf.beat_schedule = {
           'sync-shopify-orders-daily': {
               'task': 'backend.tasks.sync_tasks.sync_shopify_orders',
               'schedule': crontab(hour=2, minute=0),  # 2 AM UTC daily
           },
           'sync-customer-emails-daily': {
               'task': 'backend.tasks.sync_tasks.sync_customer_emails',
               'schedule': crontab(hour=3, minute=0),  # 3 AM UTC daily
           },
           'monthly-resegmentation': {
               'task': 'backend.tasks.ml_tasks.monthly_resegmentation',
               'schedule': crontab(hour=2, minute=0, day_of_month=1),  # 1st of month, 2 AM
           },
           'weekly-vector-backfill': {
               'task': 'backend.tasks.ml_tasks.backfill_vectors',
               'schedule': crontab(hour=1, minute=0, day_of_week=0),  # Sunday 1 AM
           },
       }
    2. Test Beat can start:
       celery -A backend.celery_app beat --loglevel=info
    3. Verify schedule shows in Beat startup logs
  </action>

  <verify>
    - [ ] beat_schedule defined in celery_app.py
    - [ ] 4 scheduled tasks configured
    - [ ] Crontab schedules correct
    - [ ] Beat starts without errors
    - [ ] Schedule visible in Beat logs
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>BEAT_SCHEDULE_READY</promise>
  </done>

  <max_iterations>15</max_iterations>
</task>
```

---

### **Task WF-004: Add Temporal Infrastructure (Unconnected)**

```xml
<task type="auto" id="wf-004">
  <name>Add Temporal client library and documentation</name>

  <context>
    Celery Beat working. Add Temporal for comparison/future migration.
    DO NOT configure - just add library and docs.
  </context>

  <files>
    - quimbi-AI-brain/requirements.txt (update)
    - quimbi-AI-brain/docs/WORKFLOW_ORCHESTRATION_COMPARISON.md (create new)
    - quimbi-AI-brain/backend/workflows/example_temporal_workflow.py (create new - commented out)
  </files>

  <action>
    1. Add temporalio==1.7.1 to requirements.txt
    2. Create WORKFLOW_ORCHESTRATION_COMPARISON.md with:
       - Celery vs Temporal comparison table
       - When to use each
       - Migration path from Celery to Temporal
       - Code examples (side by side)
    3. Create example_temporal_workflow.py:
       - Define sample workflow (commented out)
       - Show how it would work
       - Add TODO for actual implementation
    4. Do NOT configure Temporal server connection
  </action>

  <verify>
    - [ ] temporalio in requirements.txt
    - [ ] Comparison doc exists with detailed content
    - [ ] Example workflow file exists
    - [ ] Code is commented out/not active
    - [ ] No actual Temporal connection configured
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>TEMPORAL_DOCS_READY</promise>
  </done>

  <max_iterations>15</max_iterations>
</task>
```

---

## **PHASE 5: PERFORMANCE & SCALE**

### **Task PERF-001: Create Load Testing Suite**

```xml
<task type="auto" id="perf-001">
  <name>Create Locust load testing scripts</name>

  <context>
    Need to benchmark system performance.
    Create load tests for key endpoints.
  </context>

  <files>
    - quimbi-AI-brain/tests/load/__init__.py (create new)
    - quimbi-AI-brain/tests/load/locustfile.py (create new)
    - quimbi-AI-brain/requirements-dev.txt (update)
  </files>

  <action>
    1. Add locust==2.32.4 to requirements-dev.txt
    2. Create tests/load/ package
    3. Create locustfile.py with scenarios:
       - VectorSearchUser: Tests /api/customers/{id}/similar
       - SearchUser: Tests /api/search/customers
       - ProfileUser: Tests /api/customers/{id}
       - EventPublishUser: Tests event publishing
    4. Each user class should:
       - Have realistic wait times (1-5 seconds)
       - Use random customer IDs from pool
       - Track response times
    5. Add README with usage instructions
  </action>

  <verify>
    - [ ] locust in requirements-dev.txt
    - [ ] locustfile.py created
    - [ ] At least 3 user classes defined
    - [ ] Realistic load patterns
    - [ ] Can run: locust -f tests/load/locustfile.py
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>LOAD_TESTS_READY</promise>
  </done>

  <max_iterations>20</max_iterations>
</task>
```

---

### **Task PERF-002: Run Performance Benchmarks**

```xml
<task type="auto" id="perf-002">
  <name>Execute load tests and document results</name>

  <context>
    Load tests created. Run benchmarks and document results.
  </context>

  <files>
    - quimbi-AI-brain/docs/PERFORMANCE_BENCHMARKS.md (create new)
  </files>

  <action>
    1. Run load tests for each scenario:
       - Vector search: 100 users, 5 min
       - Full-text search: 100 users, 5 min
       - Profile fetch: 100 users, 5 min
    2. Collect metrics:
       - Requests/sec (throughput)
       - Response time p50, p95, p99
       - Error rate
       - Resource usage (CPU, memory, DB connections)
    3. Create PERFORMANCE_BENCHMARKS.md with:
       - Test setup (hardware, data size)
       - Results table for each endpoint
       - Graphs/charts (if possible)
       - Bottlenecks identified
       - Optimization recommendations
    4. Run database EXPLAIN ANALYZE on key queries
    5. Document query plans in benchmark doc
  </action>

  <verify>
    - [ ] Load tests executed successfully
    - [ ] Benchmark doc created
    - [ ] Results for all scenarios documented
    - [ ] p99 latencies recorded
    - [ ] Throughput measured
    - [ ] Query plans analyzed
    - [ ] Bottlenecks identified
  </verify>

  <done>
    When all verification passes, output: <promise>BENCHMARKS_COMPLETE</promise>
  </done>

  <max_iterations>25</max_iterations>
</task>
```

---

### **Task PERF-003: Create Scaling Playbook**

```xml
<task type="auto" id="perf-003">
  <name>Document scaling strategy for 10x and 100x growth</name>

  <context>
    Current system handles 27K customers.
    Document how to scale to 270K and 2.7M.
  </context>

  <files>
    - quimbi-AI-brain/docs/SCALING_PLAYBOOK.md (create new)
  </files>

  <action>
    1. Create SCALING_PLAYBOOK.md with sections:

       CURRENT STATE (27K customers):
       - Infrastructure: Railway, PostgreSQL, pgvector, Redis
       - Performance: [metrics from benchmarks]
       - Costs: $X/month

       10x SCALE (270K customers):
       - Database: Add read replicas, optimize queries
       - Vector search: Continue with pgvector OR add Pinecone
       - Events: Continue with Redis Streams
       - Workflows: Continue with Celery Beat
       - Changes needed: [detailed list]
       - Estimated costs: $Y/month

       100x SCALE (2.7M customers):
       - Database: Sharding required, consider Citus
       - Vector search: Migrate to Pinecone
       - Events: Migrate to Kafka
       - Workflows: Consider Temporal for complex flows
       - Changes needed: [detailed list]
       - Estimated costs: $Z/month

    2. Add migration checklists for each tier
    3. Add architecture diagrams (text-based is fine)
    4. Include decision criteria (when to migrate)
  </action>

  <verify>
    - [ ] SCALING_PLAYBOOK.md created
    - [ ] Current state documented with metrics
    - [ ] 10x plan detailed with changes
    - [ ] 100x plan detailed with changes
    - [ ] Migration checklists included
    - [ ] Decision criteria clear
    - [ ] Architecture diagrams included
  </verify>

  <done>
    When all verification passes, output: <promise>SCALING_PLAYBOOK_READY</promise>
  </done>

  <max_iterations>20</max_iterations>
</task>
```

---

## **FINAL TASK: Integration Testing**

### **Task INT-001: End-to-End Integration Test**

```xml
<task type="auto" id="int-001">
  <name>Create comprehensive integration test</name>

  <context>
    All features implemented. Need end-to-end test.
  </context>

  <files>
    - quimbi-AI-brain/tests/integration/test_lightfield_features.py (create new)
  </files>

  <action>
    1. Create integration test that exercises:
       - Vector search (create customer, generate vector, find similar)
       - Full-text search (index customer, search, verify results)
       - Event streaming (publish event, verify consumption)
       - All APIs working together
    2. Test should:
       - Setup: Create test customers with behavioral data
       - Execute: Run all operations
       - Verify: Check all features work
       - Cleanup: Remove test data
    3. Add to CI/CD if applicable
  </action>

  <verify>
    - [ ] Integration test file created
    - [ ] Tests all major features
    - [ ] Setup and cleanup logic
    - [ ] Test passes successfully
    - [ ] No syntax errors
  </verify>

  <done>
    When all verification passes, output: <promise>INTEGRATION_TEST_COMPLETE</promise>
  </done>

  <max_iterations>25</max_iterations>
</task>
```

---

## 📝 **Task Execution Notes**

### **Using Tasks with Ralph Loops**

```bash
# Example: Execute Task VS-001
/ralph-loop "$(cat LIGHTFIELD_GAP_CLOSURE_TASKS.md | grep -A 30 'id=\"vs-001\"')" \
  --completion-promise "PGVECTOR_MIGRATION_READY" \
  --max-iterations 10

# After completion, verify and commit
git add .
git commit -m "vs-001: Install pgvector extension"

# Move to next task
/ralph-loop "$(cat LIGHTFIELD_GAP_CLOSURE_TASKS.md | grep -A 35 'id=\"vs-002\"')" \
  --completion-promise "VECTOR_TABLES_READY" \
  --max-iterations 15
```

### **Task Dependencies**

- VS-002 depends on VS-001 (pgvector must be installed)
- VS-003 depends on VS-002 (tables must exist)
- VS-004 depends on VS-003 (service must exist)
- VS-005 can run after VS-003 (independent of API)
- VS-006 independent (infrastructure only)

Similar patterns for other phases.

---

**Total Tasks**: 26 atomic tasks across 5 phases

**Ready to execute**: All tasks are in GSD XML format, ready for Ralph loop execution
