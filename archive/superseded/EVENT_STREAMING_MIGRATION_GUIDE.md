# Event Streaming Migration Guide: Redis Streams → Kafka

## Overview

Q_1.0 uses **Redis Streams** for event streaming (current implementation). This guide explains when and how to migrate to **Apache Kafka** for enterprise-scale event streaming.

## Current Architecture

```
Event Publishers (API, Workers, Sync)
    ↓
Redis Streams (customer-events, order-events, workflow-events, etc.)
    ↓
Consumer Groups (enrichment-workers, analytics-workers, monitor-workers)
    ↓
Event Consumers (Background workers)
```

## When to Migrate to Kafka

Consider migrating from Redis Streams to Kafka when you experience:

### 1. Scale Indicators
- **Event throughput > 100K events/minute**: Redis Streams performance degrades at extreme scale
- **Stream size > 10GB**: Redis Streams keep all events in memory
- **Need for longer retention**: Redis Streams not ideal for long-term event storage (weeks/months)
- **Cross-datacenter replication**: Need events replicated across regions

### 2. Infrastructure Indicators
- **Redis memory pressure**: Event streams consuming significant Redis memory
- **Need for dedicated event infrastructure**: Want to separate event streaming from caching
- **Multi-cluster architecture**: Need to stream events between different environments

### 3. Feature Indicators
- **Advanced stream processing**: Need Kafka Streams or ksqlDB for complex CEP
- **External system integration**: Many external systems already integrate with Kafka
- **Exactly-once semantics**: Need transactional guarantees beyond at-least-once
- **Event replay**: Need to replay events from arbitrary timestamps

## Current Performance Baseline (Redis Streams)

As of 2026-01-26:
- **Event streams**: 5 streams (customer, order, profile, workflow, system)
- **Event types**: 25 event types
- **Consumer groups**: ~10 consumer groups
- **Expected throughput**: 1K-10K events/minute (typical)
- **Max throughput**: ~100K events/minute (before degradation)
- **Retention**: Days (limited by Redis memory)

This performance is **excellent** for current scale. No migration needed.

## Migration Checklist

When you decide to migrate, follow these steps:

### Phase 1: Kafka Setup (Infrastructure)

1. **Deploy Kafka cluster**
   - Option A: Self-hosted (AWS MSK, Confluent Cloud)
   - Option B: Managed service (Confluent Cloud recommended)
   - Minimum 3 brokers for production
   - Configure replication factor=3, min.insync.replicas=2

2. **Create Kafka topics**
   ```bash
   # Map Redis Streams to Kafka topics
   kafka-topics --create --topic customer-events --partitions 10 --replication-factor 3
   kafka-topics --create --topic order-events --partitions 10 --replication-factor 3
   kafka-topics --create --topic profile-events --partitions 5 --replication-factor 3
   kafka-topics --create --topic workflow-events --partitions 5 --replication-factor 3
   kafka-topics --create --topic system-events --partitions 3 --replication-factor 3

   # Dead letter queue
   kafka-topics --create --topic dlq-events --partitions 5 --replication-factor 3
   ```

3. **Set environment variables**
   ```bash
   export KAFKA_BOOTSTRAP_SERVERS="kafka1:9092,kafka2:9092,kafka3:9092"
   export KAFKA_SECURITY_PROTOCOL="SASL_SSL"  # For production
   export KAFKA_SASL_USERNAME="your-username"
   export KAFKA_SASL_PASSWORD="your-password"
   export EVENT_BACKEND="kafka"  # Switch from Redis to Kafka
   ```

### Phase 2: Implementation (Code)

4. **Implement Kafka adapter** (stub already created)
   - Open [backend/services/events/kafka_adapter.py](quimbi-AI-brain/backend/services/events/kafka_adapter.py)
   - Uncomment implementation code
   - Add proper error handling and monitoring

5. **Test Kafka implementation**
   ```python
   # Test producer
   from backend.services.events import get_event_publisher, EventType, EventSource
   import asyncio

   async def test():
       publisher = get_event_publisher()
       await publisher.connect()

       await publisher.publish(
           event_type=EventType.CUSTOMER_UPDATED,
           payload={"customer_id": 12345, "changes": {"test": True}},
           source=EventSource.API
       )

   asyncio.run(test())
   ```

6. **Run dual-write mode** (optional, for safety)
   - Publish to BOTH Redis Streams AND Kafka
   - Read from Redis Streams (current)
   - Compare message delivery and ordering
   - Once validated, switch reads to Kafka

### Phase 3: Consumer Migration

7. **Update consumers to use Kafka consumer group**
   - Consumers automatically adapt based on `EVENT_BACKEND` env var
   - Kafka consumer groups work similarly to Redis Streams groups
   - Test with low-traffic consumer first

8. **Migrate consumers gradually**
   - Start with non-critical consumers (analytics)
   - Monitor lag and error rates
   - Move critical consumers last (enrichment, workflows)

9. **Verify consumer offsets**
   ```bash
   # Check consumer group lag
   kafka-consumer-groups --describe --group enrichment-workers
   ```

### Phase 4: Cutover (Switch)

10. **Enable Kafka backend**
    ```bash
    # In production environment
    export EVENT_BACKEND=kafka
    ```

11. **Monitor Kafka metrics**
    - Producer: Send rate, error rate, latency
    - Broker: Disk usage, replication lag, partition balance
    - Consumer: Lag, throughput, error rate
    - Use Confluent Control Center or Kafka Manager for visualization

12. **Gradual rollout**
    - Enable Kafka for 10% of events
    - Monitor for 24 hours
    - Gradually increase to 100%
    - Roll back to Redis Streams if issues occur

### Phase 5: Cleanup (Post-migration)

13. **Deprecate Redis Streams** (after 30 days of stable Kafka usage)
    - Archive Redis Streams data
    - Remove Redis Stream event publishing code
    - Keep Redis for caching only

14. **Update documentation**
    - Update architecture diagrams
    - Update runbooks and playbooks
    - Archive this migration guide

## Rollback Plan

If Kafka migration fails:

1. **Switch backend immediately**
   ```bash
   export EVENT_BACKEND=redis
   ```

2. **Verify Redis Streams still operational**
   - Check consumer groups exist
   - Verify messages are publishing
   - Check consumer lag

3. **Re-sync if needed**
   - Consumers will automatically resume from last acknowledged message
   - Check pending messages for any stuck consumers

## Cost Comparison

### Redis Streams (Current)
- **Cost**: $0 (included in Redis hosting)
- **Infrastructure**: Shared with cache workload
- **Scaling**: Vertical (upgrade Redis instance)
- **Maintenance**: Low (part of existing Redis maintenance)

### Kafka (Future)
- **Cost**: ~$500-2000/month (depending on throughput and retention)
  - Confluent Cloud: ~$1/GB ingress + storage costs
  - AWS MSK: ~$0.75/broker-hour + storage costs
- **Infrastructure**: Dedicated event streaming cluster
- **Scaling**: Horizontal (add brokers and partitions)
- **Maintenance**: Medium (cluster management, monitoring, upgrades)

## Architecture Comparison

### Redis Streams (Current)
**Pros:**
- Simple setup (already using Redis)
- Low latency (sub-millisecond)
- Easy consumer groups
- Perfect for current scale

**Cons:**
- Limited retention (memory-based)
- Not ideal for cross-datacenter
- Limited ecosystem integrations
- Performance degrades at extreme scale

### Kafka (Future)
**Pros:**
- Unlimited retention (disk-based)
- Industry-standard event streaming
- Rich ecosystem (Kafka Connect, Streams, ksqlDB)
- Battle-tested at massive scale (trillions of events/day)
- Cross-datacenter replication built-in

**Cons:**
- More complex setup and operations
- Higher cost
- Higher latency than Redis (5-10ms vs sub-ms)
- Overkill for current scale

## Recommendation

**Stay with Redis Streams for now.** Migration to Kafka should only happen when:
1. Event throughput consistently exceeds 50K events/minute, OR
2. Need for event retention > 7 days, OR
3. Cross-datacenter event replication required, OR
4. Advanced stream processing (Kafka Streams, ksqlDB) needed

Current scale (1K-10K events/minute) is well within Redis Streams' optimal range.

## Event Ordering Guarantees

### Redis Streams
- **Ordering**: Per-stream ordering guaranteed
- **Partitioning**: Not supported (single-threaded per stream)
- **Consumer groups**: Multiple consumers process different messages

### Kafka
- **Ordering**: Per-partition ordering guaranteed
- **Partitioning**: Can partition by customer_id, tenant_id, etc.
- **Consumer groups**: Multiple consumers process different partitions

## Monitoring and Alerts

### Key Metrics to Track
- **Event throughput**: Events/second by stream/topic
- **Consumer lag**: How far behind consumers are
- **Error rate**: Failed event processing rate
- **Latency**: End-to-end event processing time
- **Storage**: Redis memory / Kafka disk usage

### Recommended Alerts
- Consumer lag > 10K messages
- Error rate > 1%
- Event throughput drops to 0 (outage)
- Storage > 80% capacity

## References

- Redis Streams documentation: https://redis.io/docs/data-types/streams/
- Apache Kafka documentation: https://kafka.apache.org/documentation/
- Confluent Cloud: https://www.confluent.io/confluent-cloud/
- AWS MSK: https://aws.amazon.com/msk/
- Kafka stub: [backend/services/events/kafka_adapter.py](quimbi-AI-brain/backend/services/events/kafka_adapter.py)

---

**Last Updated**: 2026-01-26
**Status**: Redis Streams ACTIVE, Kafka INACTIVE (stub only)
**Next Review**: When event throughput exceeds 50K/minute
