# Vector Storage Migration Guide

## Overview

Q_1.0 uses a **pluggable vector storage architecture** that allows switching between backends without code changes. This document explains when and how to migrate from **pgvector** (current) to **Pinecone** (future).

## Current Architecture

```
VectorService (High-level API)
    ↓
get_vector_store() (Factory)
    ↓
VectorStoreInterface (Abstract base)
    ↓
├── PgVectorStore (ACTIVE - PostgreSQL + pgvector)
└── PineconeStore (INACTIVE - Stub implementation)
```

## When to Migrate to Pinecone

Consider migrating from pgvector to Pinecone when you experience:

### 1. Scale Indicators
- **Vector count exceeds 1M**: pgvector performance degrades with very large datasets
- **Query latency > 200ms**: IVFFlat index becomes slow at scale
- **Index maintenance overhead**: Frequent re-tuning of `lists` parameter needed

### 2. Infrastructure Indicators
- **Database CPU/memory pressure**: Vector operations competing with transactional workload
- **Need for dedicated scaling**: Want to scale vector storage independently from main DB
- **High availability requirements**: Need automatic failover for vector search

### 3. Feature Indicators
- **Advanced filtering**: Need metadata filtering beyond PostgreSQL capabilities
- **Multi-tenancy**: Need namespace isolation for different customer segments
- **Real-time updates**: Need sub-second vector updates with immediate search consistency

## Current Performance Baseline (pgvector)

As of 2026-01-26:
- **Dataset size**: ~90,000 customers
- **Vector dimension**: 50
- **Index type**: IVFFlat with `lists=300` (optimized for 90K)
- **Expected query time**: 20-50ms (with warm cache)
- **Backfill time**: ~90 minutes (1.5 hours) for full dataset

This performance is **excellent** for current scale. No migration needed.

## Migration Checklist

When you decide to migrate, follow these steps:

### Phase 1: Pinecone Setup (Infrastructure)

1. **Create Pinecone account**
   - Sign up at https://www.pinecone.io
   - Create project and get API key
   - Choose region (e.g., `us-east-1-aws`)

2. **Create Pinecone index**
   ```python
   from pinecone import Pinecone, ServerlessSpec

   pc = Pinecone(api_key="YOUR_API_KEY")

   pc.create_index(
       name="customer-behaviors",
       dimension=50,
       metric="cosine",
       spec=ServerlessSpec(
           cloud="aws",
           region="us-east-1"
       )
   )
   ```

3. **Set environment variables**
   ```bash
   export PINECONE_API_KEY="your-api-key"
   export PINECONE_ENVIRONMENT="us-east-1-aws"
   export PINECONE_INDEX_NAME="customer-behaviors"
   ```

### Phase 2: Implementation (Code)

4. **Implement PineconeStore methods**
   - Open [backend/services/vector_stores/pinecone_store.py](quimbi-AI-brain/backend/services/vector_stores/pinecone_store.py)
   - Uncomment the implementation code in each method
   - Remove `raise NotImplementedError` lines
   - Add proper error handling

5. **Test Pinecone implementation**
   ```bash
   # Create test script
   python3 -c "
   import asyncio
   from backend.services.vector_stores import get_vector_store
   from backend.core.database import get_db

   async def test():
       store = get_vector_store(backend='pinecone')
       # Test upsert, search, delete

   asyncio.run(test())
   "
   ```

6. **Run dual-write mode** (optional, for safety)
   - Modify VectorService to write to BOTH backends
   - Keep pgvector as read source
   - Compare results for consistency

### Phase 3: Data Migration (Backfill)

7. **Create Pinecone backfill script**
   ```bash
   # Copy and modify existing backfill script
   cp scripts/backfill_customer_vectors.py scripts/backfill_pinecone_vectors.py

   # Update to use Pinecone backend
   # Change: store = get_vector_store(backend='pinecone')
   ```

8. **Run backfill to Pinecone**
   ```bash
   python3 scripts/backfill_pinecone_vectors.py --batch-size 1000
   ```

9. **Verify data consistency**
   ```bash
   # Compare vector counts
   # Compare sample search results between backends
   ```

### Phase 4: Cutover (Switch)

10. **Enable Pinecone backend**
    ```bash
    # In production environment (.env or Railway config)
    export VECTOR_STORE_BACKEND=pinecone
    ```

11. **Monitor performance**
    - Watch query latency metrics
    - Check Pinecone dashboard for usage stats
    - Compare results with pgvector baseline

12. **Gradual rollout**
    - Start with non-critical endpoints
    - Monitor error rates
    - Roll back to pgvector if issues occur

### Phase 5: Cleanup (Post-migration)

13. **Deprecate pgvector** (after 30 days of stable Pinecone usage)
    ```sql
    -- Archive pgvector table (don't drop immediately!)
    ALTER TABLE customer_behavior_vectors RENAME TO customer_behavior_vectors_archived;

    -- Drop index to reclaim space
    DROP INDEX IF EXISTS customer_vectors_cosine_idx;
    ```

14. **Update documentation**
    - Update README with new vector backend
    - Update architecture diagrams
    - Archive this migration guide

## Rollback Plan

If Pinecone migration fails:

1. **Switch backend immediately**
   ```bash
   export VECTOR_STORE_BACKEND=pgvector
   ```

2. **Verify pgvector still has data**
   ```sql
   SELECT COUNT(*) FROM customer_behavior_vectors;
   ```

3. **Re-sync if needed**
   ```bash
   python3 scripts/backfill_customer_vectors.py --resume
   ```

## Cost Comparison

### pgvector (Current)
- **Cost**: $0 (included in PostgreSQL hosting)
- **Scaling**: Vertical (upgrade database instance)
- **Maintenance**: Manual index tuning

### Pinecone (Future)
- **Cost**: ~$70/month for 1M vectors (serverless tier)
- **Scaling**: Automatic (horizontal scaling)
- **Maintenance**: Zero (fully managed)

## Recommendation

**Stay with pgvector for now.** Migration to Pinecone should only happen when:
1. Vector count exceeds 500K, OR
2. Query latency consistently exceeds 200ms, OR
3. Vector operations impact main database performance

Current scale (90K vectors) is well within pgvector's optimal range.

## References

- pgvector documentation: https://github.com/pgvector/pgvector
- Pinecone documentation: https://docs.pinecone.io
- Vector backend interface: [backend/services/vector_stores/base.py](quimbi-AI-brain/backend/services/vector_stores/base.py)
- Pinecone stub: [backend/services/vector_stores/pinecone_store.py](quimbi-AI-brain/backend/services/vector_stores/pinecone_store.py)

---

**Last Updated**: 2026-01-26
**Status**: pgvector ACTIVE, Pinecone INACTIVE (stub only)
