# Gorgias Integration Removal from quimbi-AI-brain

**Date**: January 15, 2026
**Objective**: Move Gorgias integration from AI brain to support-logic backend
**Rationale**: Separation of concerns - AI brain should be pure ML/intelligence, not business logic

---

## Files to Remove/Modify

### 1. backend/main.py (PRIMARY)

**Section to Remove**: Lines 1923-2131

**Content**:
- `import anthropic` (line 1925)
- `_gorgias_ai_assistant` global variable
- `get_gorgias_ai_assistant()` function
- `process_gorgias_webhook_async()` function
- `@app.post("/api/gorgias/webhook")` endpoint
- `@app.post("/api/gorgias/webhook/test")` endpoint

**Also Remove from main.py**:
- Line 576: Remove `"gorgias_webhook": "/api/gorgias/webhook"` from root endpoint
- Any environment variable references to GORGIAS_* in lifespan function

### 2. backend/api/routers/webhooks.py

**Action**: DELETE FILE (already effectively empty, just comments explaining removal)

**Current Status**: File only contains comments, no actual code

### 3. scripts/sync_gorgias_tickets.py

**Action**: DELETE FILE

**Reason**: This belongs in quimbi-support-logic for syncing tickets to database

### 4. tests/integration/test_gorgias_webhooks.py

**Action**: DELETE FILE

**Reason**: Testing Gorgias webhooks should be in support-logic tests

### 5. tests/unit/test_webhook_verification.py

**Action**: DELETE FILE

**Reason**: Webhook verification testing belongs with the webhook handler

### 6. backend/integrations/ticketing/webhook_verification.py

**Action**: REVIEW then DELETE

**Content**: HMAC signature verification for Gorgias webhooks

**Decision**: This might be generic enough to keep as a utility. Review first:
- If it's generic webhook HMAC verification → Keep as utility
- If it's Gorgias-specific → Move to support-logic

### 7. backend/models/tenant.py

**Action**: KEEP (but review Gorgias-specific fields)

**Reason**: Multi-tenant models are generic. Check if any Gorgias-specific fields exist.

### 8. backend/middleware/tenant_routing.py

**Action**: KEEP

**Reason**: Generic tenant routing middleware, not Gorgias-specific

---

## Code Modifications Required

### backend/main.py

#### Remove Section 1: Import (line 1925)
```python
# DELETE THIS:
import anthropic
```

#### Remove Section 2: Gorgias Integration (lines 1923-2131)

Delete this entire block:
```python
# ==================== Gorgias Integration ====================

# ... all Gorgias code ...
```

#### Remove Section 3: Root endpoint reference (line 576)

Change:
```python
"endpoints": {
    "health": "/health",
    "mcp_tools": "/api/mcp/tools",
    "mcp_query": "/api/mcp/query",
    "gorgias_webhook": "/api/gorgias/webhook",  # DELETE THIS LINE
    "docs": "/docs"
}
```

To:
```python
"endpoints": {
    "health": "/health",
    "mcp_tools": "/api/mcp/tools",
    "mcp_query": "/api/mcp/query",
    "docs": "/docs"
}
```

---

## Environment Variables to Remove

From Railway deployment and documentation:

**Remove** (Gorgias-specific):
```bash
GORGIAS_DOMAIN=lindas
GORGIAS_USERNAME=lindas.quimbiai@proton.me
GORGIAS_API_KEY=<api_key>
GORGIAS_WEBHOOK_SECRET=<hex_string>
```

**Keep** (AI-specific):
```bash
ANTHROPIC_API_KEY=sk-ant-...  # Still needed for NL query routing
```

---

## Documentation Updates

### Files to Update:

1. **README.md** - Remove Gorgias integration mentions
2. **docs/ARCHITECTURE.md** - Remove Gorgias from integration section
3. **docs/API_DOCUMENTATION.md** - Remove /api/gorgias/* endpoints
4. **requirements.txt** - Review if any Gorgias-specific dependencies exist

---

## Testing After Removal

### Verify These Still Work:

1. **Health Check**:
   ```bash
   curl https://quimbi-ai-brain-staging.up.railway.app/health
   ```

2. **MCP Tools**:
   ```bash
   curl -X POST https://quimbi-ai-brain-staging.up.railway.app/api/mcp/query/natural-language \
     -H "X-API-Key: $ADMIN_KEY" \
     -H "Content-Type: application/json" \
     -d '{"query": "Which customers are at high churn risk?"}'
   ```

3. **Customer Intelligence**:
   ```bash
   curl https://quimbi-ai-brain-staging.up.railway.app/api/intelligence/analyze \
     -H "X-API-Key: $ADMIN_KEY" \
     -H "Content-Type: application/json" \
     -d '{"customer_id": "5971333382399"}'
   ```

### Verify These Are REMOVED:

1. `/api/gorgias/webhook` - Should return 404
2. `/api/gorgias/webhook/test` - Should return 404

---

## Migration to quimbi-support-logic

**Note**: The Gorgias integration code should be migrated to quimbi-support-logic, NOT deleted entirely.

### Code to Migrate:

1. **GorgiasAIAssistant class** (currently in integrations/gorgias_ai_assistant.py if it exists)
   - Move to `quimbi-support-logic/backend/integrations/gorgias/`

2. **Webhook handler logic** (from main.py lines 1986-2131)
   - Move to `quimbi-support-logic/backend/api/routers/webhooks.py`

3. **Webhook verification** (backend/integrations/ticketing/webhook_verification.py)
   - Move to `quimbi-support-logic/backend/integrations/gorgias/webhook_verification.py`

4. **Gorgias ticket sync script** (scripts/sync_gorgias_tickets.py)
   - Move to `quimbi-support-logic/scripts/`

5. **Tests**
   - Move to `quimbi-support-logic/tests/integration/`

---

## Implementation Steps

### Phase 1: Prepare (Do NOT commit yet)

1. ✅ Review all files marked for deletion
2. ✅ Verify no other code depends on Gorgias functions
3. ✅ Create backup branch: `backup/pre-gorgias-removal`
4. ✅ Document all Gorgias environment variables to remove

### Phase 2: Remove Code

1. Create new branch: `feature/remove-gorgias-integration`
2. Delete files listed above
3. Remove code sections from backend/main.py
4. Update documentation
5. Remove Gorgias env vars from Railway (AFTER deployment)

### Phase 3: Test

1. Run local tests: `pytest tests/`
2. Check for import errors
3. Verify health endpoints work
4. Test MCP tools work
5. Test customer intelligence APIs work

### Phase 4: Deploy

1. Commit changes with message:
   ```
   refactor: remove Gorgias integration from AI brain

   - Move Gorgias webhook handling to support-logic backend
   - Remove /api/gorgias/* endpoints
   - Clean up Gorgias-specific code and dependencies
   - Update documentation to reflect separation of concerns

   Reason: AI brain should focus on ML/intelligence, not business
   logic integrations. Gorgias integration belongs in support-logic.
   ```

2. Push to GitHub
3. Railway auto-deploys
4. Monitor deployment logs
5. Test production endpoints

### Phase 5: Clean Up Environment Variables

After successful deployment:

1. Go to Railway dashboard
2. Navigate to quimbi-AI-brain service
3. Remove Gorgias environment variables:
   - GORGIAS_DOMAIN
   - GORGIAS_USERNAME
   - GORGIAS_API_KEY
   - GORGIAS_WEBHOOK_SECRET

4. Keep ANTHROPIC_API_KEY (still needed for NL routing)

---

## Rollback Plan

If deployment fails:

1. **Revert in Railway**:
   - Go to Deployments tab
   - Click "Redeploy" on previous working deployment

2. **Revert Git**:
   ```bash
   git revert HEAD
   git push
   ```

3. **Restore Environment Variables** (if removed)

---

## Success Criteria

✅ All tests pass
✅ Health check returns 200
✅ MCP tools work
✅ Customer intelligence APIs work
✅ /api/gorgias/* endpoints return 404
✅ No errors in Railway logs
✅ Documentation updated
✅ Environment variables cleaned up

---

## Timeline

- **Preparation**: 15 minutes
- **Code Removal**: 30 minutes
- **Testing**: 30 minutes
- **Deployment**: 15 minutes
- **Verification**: 15 minutes

**Total**: ~2 hours

---

## Notes

- The actual Gorgias integration functionality will be preserved in quimbi-support-logic
- This is a refactoring, not a feature removal
- AI brain becomes more focused on ML/intelligence
- Support-logic becomes the single source of truth for business integrations

---

**Created**: January 15, 2026
**Status**: Ready for implementation
**Risk Level**: Low (non-breaking refactor)
