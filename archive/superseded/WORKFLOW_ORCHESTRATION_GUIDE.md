# Workflow Orchestration: Celery vs Temporal

## Current Setup: Celery (ACTIVE)

Q_1.0 uses **Celery** for background tasks and scheduled jobs.

### When to Use Celery (Current)

✅ **Perfect for:**
- Simple background tasks (send email, update vector, process event)
- Scheduled jobs (nightly maintenance, weekly reports)
- Task retries with exponential backoff
- Multiple task queues (vectors, events, notifications)
- Fire-and-forget operations

✅ **Current scale:** 90K customers, thousands of tasks/day
- Celery handles this easily
- Redis broker is sufficient
- No additional infrastructure needed

### Celery Architecture

```
FastAPI API
    ↓ (enqueue task)
Redis (message broker)
    ↓ (fetch task)
Celery Workers (1-10 workers)
    ↓ (execute)
Background Task (update vector, send email, etc.)
```

**Commands:**
```bash
# Start worker
celery -A backend.workers.celery_app worker --loglevel=info

# Start scheduler (for cron-like tasks)
celery -A backend.workers.celery_app beat --loglevel=info

# Both together (development)
celery -A backend.workers.celery_app worker --beat --loglevel=info

# Monitor
celery -A backend.workers.celery_app inspect active
celery -A backend.workers.celery_app inspect stats
```

---

## Future Option: Temporal (INACTIVE)

**Temporal** is a more advanced workflow orchestration platform for complex, long-running workflows.

### When to Migrate to Temporal

Consider Temporal when you need:

1. **Complex Multi-Step Workflows**
   - Example: Customer onboarding with 20+ steps, each with different timings
   - Example: Multi-stage ML pipeline with conditional branching
   - Celery limitation: Task chains/groups become hard to manage at scale

2. **Long-Running Workflows (Days/Weeks)**
   - Example: Trial period tracking (30-day workflow)
   - Example: Subscription renewal with multiple retry windows
   - Celery limitation: Not designed for workflows > 24 hours

3. **Workflow State Management**
   - Need to track complex state across steps
   - Need to query "what workflows are in progress?"
   - Need workflow versioning and migration
   - Celery limitation: Limited state visibility

4. **Guaranteed Completion**
   - Example: Financial transactions that MUST complete
   - Example: Data migrations that can't be half-done
   - Need durable execution with automatic retries
   - Celery limitation: Fire-and-forget model

5. **Workflow Observability**
   - Need to see workflow history and replay events
   - Need to debug "why did this workflow fail at step 7?"
   - Need workflow dashboards and monitoring
   - Celery limitation: Limited workflow visibility

### Migration Threshold

**Stay with Celery** if:
- Tasks are independent (no complex dependencies)
- Tasks complete in < 1 hour
- Retries are simple (3 attempts with backoff)
- You have < 100 different task types

**Consider Temporal** if:
- Workflows have 10+ dependent steps
- Workflows run for days/weeks
- Need complex conditional logic
- Need workflow state queries
- Need workflow versioning

**Current status:** Celery is perfect for Q_1.0 at 90K customers

---

## Temporal Migration Guide (Future)

### Phase 1: Temporal Server Setup

1. **Deploy Temporal Server**
   - Option A: Temporal Cloud (managed, recommended)
   - Option B: Self-hosted (Docker/Kubernetes)

2. **Install Temporal CLI**
   ```bash
   brew install temporal  # macOS
   ```

3. **Set environment variables**
   ```bash
   export TEMPORAL_HOST="localhost:7233"  # Or cloud endpoint
   export TEMPORAL_NAMESPACE="quimbi"
   ```

### Phase 2: Create First Workflow

4. **Create workflow definition**
   ```python
   # backend/workflows/customer_onboarding.py
   from temporalio import workflow
   from datetime import timedelta

   @workflow.defn
   class CustomerOnboardingWorkflow:
       @workflow.run
       async def run(self, customer_id: int):
           # Step 1: Send welcome email
           await workflow.execute_activity(
               send_welcome_email,
               customer_id,
               start_to_close_timeout=timedelta(minutes=5)
           )

           # Step 2: Wait 24 hours
           await asyncio.sleep(timedelta(hours=24))

           # Step 3: Send follow-up
           await workflow.execute_activity(
               send_followup_email,
               customer_id,
               start_to_close_timeout=timedelta(minutes=5)
           )

           # Step 4: Check engagement
           engaged = await workflow.execute_activity(
               check_engagement,
               customer_id,
               start_to_close_timeout=timedelta(minutes=1)
           )

           if not engaged:
               # Wait another 3 days
               await asyncio.sleep(timedelta(days=3))
               # Re-engagement campaign
               await workflow.execute_activity(
                   send_reengagement,
                   customer_id,
                   start_to_close_timeout=timedelta(minutes=5)
               )

           return {"customer_id": customer_id, "onboarded": True}
   ```

5. **Create worker**
   ```python
   # backend/workflows/worker.py
   from temporalio.client import Client
   from temporalio.worker import Worker

   async def main():
       client = await Client.connect("localhost:7233")

       worker = Worker(
           client,
           task_queue="customer-workflows",
           workflows=[CustomerOnboardingWorkflow],
           activities=[send_welcome_email, send_followup_email, check_engagement, send_reengagement]
       )

       await worker.run()
   ```

6. **Start workflow from API**
   ```python
   # In FastAPI endpoint
   from temporalio.client import Client

   @router.post("/customer/{customer_id}/onboard")
   async def start_onboarding(customer_id: int):
       client = await Client.connect("localhost:7233")

       handle = await client.start_workflow(
           CustomerOnboardingWorkflow.run,
           customer_id,
           id=f"onboarding-{customer_id}",
           task_queue="customer-workflows"
       )

       return {"workflow_id": handle.id}
   ```

### Phase 3: Dual-Run Mode

7. **Run Celery and Temporal side-by-side**
   - Keep Celery for simple tasks
   - Use Temporal for complex workflows only
   - Monitor both systems

8. **Gradual migration**
   - Start with 1-2 workflows in Temporal
   - Keep Celery for everything else
   - Migrate complex workflows over time

### Phase 4: Cutover (Optional)

9. **Full Temporal adoption** (only if needed)
   - Move all workflows to Temporal
   - Keep Celery for simple one-off tasks
   - Or fully deprecate Celery

---

## Cost Comparison

### Celery (Current)
- **Cost:** $0 (uses existing Redis)
- **Infrastructure:** Redis broker + worker processes
- **Maintenance:** Low (simple monitoring)
- **Best for:** Simple tasks, fire-and-forget

### Temporal (Future)
- **Cost:** $200-500/month (Temporal Cloud) or self-hosted infrastructure
- **Infrastructure:** Temporal server + worker processes
- **Maintenance:** Medium (workflow monitoring, versioning)
- **Best for:** Complex workflows, durable execution

---

## Recommendation

**Use Celery.** It's perfect for:
- Background vector updates
- Scheduled maintenance (nightly, weekly)
- Event processing
- Email notifications
- Simple task chains

Only consider Temporal if you need:
- Multi-day customer journeys
- Complex conditional workflows
- Workflow state queries
- 10+ step workflows with error handling

**Current assessment:** Celery is sufficient for 90K customers and foreseeable future.

---

## References

- Celery documentation: https://docs.celeryq.dev/
- Temporal documentation: https://docs.temporal.io/
- Temporal Python SDK: https://github.com/temporalio/sdk-python
- Temporal Cloud: https://temporal.io/cloud

---

**Last Updated:** 2026-01-26
**Status:** Celery ACTIVE, Temporal INACTIVE (stub only)
**Next Review:** When workflows exceed 10 steps or 24 hours
