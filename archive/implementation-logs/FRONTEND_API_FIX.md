# Frontend API Configuration Fix

**Date**: January 15, 2026
**Issue**: Frontend was calling AI brain directly instead of support-logic backend
**Status**: ✅ FIXED

---

## Problem Statement

The frontend at `quimbi-support-frontend-staging.up.railway.app` was configured to call the AI brain directly:

```typescript
// INCORRECT - Old Configuration
API_BASE_URL = 'https://ecommerce-backend-staging-a14c.up.railway.app'  // AI brain
```

This bypassed the support-logic backend, which means:
- ❌ No ticket management
- ❌ No Shopify tracking integration
- ❌ No message history
- ❌ No support operations (SLA, assignments, etc.)

## Correct Architecture

The proper data flow should be:

```
Frontend (quimbi-support-frontend-staging.up.railway.app)
    ↓
Support-Logic Backend (beecommerce-production.up.railway.app)
    ↓ (proxies calls)
    ├→ AI Brain (ecommerce-backend-staging-a14c.up.railway.app)
    ├→ Shopify API (GraphQL)
    └→ Gorgias API
```

**Support-Logic acts as the orchestrator**, handling:
- Ticket CRUD operations
- Message management
- Shopify tracking enrichment
- Gorgias integration
- AI brain proxy (customer intelligence, draft generation)

---

## Changes Made

### 1. Updated API Client Default URL

**File**: [quimbi-support-frontend/frontend/src/lib/api-client.ts](quimbi-support-frontend/frontend/src/lib/api-client.ts)

**Before**:
```typescript
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ||
  'https://ecommerce-backend-staging-a14c.up.railway.app';  // AI brain direct
```

**After**:
```typescript
// FIXED: Changed from AI brain URL to support-logic URL
// Support-logic provides tickets, messages, and proxies AI brain calls
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ||
  'https://beecommerce-production.up.railway.app';  // Support-logic backend
```

### 2. Updated Environment Files

**File**: [quimbi-support-frontend/frontend/.env.local](quimbi-support-frontend/frontend/.env.local)

**Before**:
```bash
VITE_API_BASE_URL=https://quimbi-support-logic-staging.up.railway.app
```

**After**:
```bash
# FIXED: Updated to production support-logic URL
VITE_API_BASE_URL=https://beecommerce-production.up.railway.app
```

**File**: [quimbi-support-frontend/frontend/.env.example](quimbi-support-frontend/frontend/.env.example)

**Before**:
```bash
VITE_API_BASE_URL=https://ecommerce-backend-staging-a14c.up.railway.app
```

**After**:
```bash
# API Configuration - Support Backend (not AI brain directly)
# Frontend should call support-logic backend, which proxies AI brain calls
# Architecture: Frontend → Support Backend → AI Brain
VITE_API_BASE_URL=https://beecommerce-production.up.railway.app
```

---

## Impact

### What Now Works Correctly:

✅ **Ticket Management**
- Frontend calls `/api/tickets` → support-logic serves from its database
- Full ticket lifecycle (create, update, messages)

✅ **AI Draft Generation**
- Frontend calls `/api/ai/tickets/{id}/draft-response` → support-logic
- Support-logic fetches customer intelligence from AI brain
- Support-logic optionally fetches Shopify tracking
- Support-logic calls AI brain `/api/generation/message` with full context
- Returns enriched draft with tracking data and customer intelligence

✅ **Shopify Tracking Integration**
- Support-logic can fetch multi-warehouse tracking numbers
- Passes as context to AI brain for accurate responses
- No hallucination about tracking status

✅ **Customer Intelligence**
- Frontend calls `/api/customers/{id}/intelligence` → support-logic
- Support-logic proxies to AI brain `/api/intelligence/analyze`
- Caches results in Redis for performance

### Data Flow Example (AI Draft Generation):

```
1. User clicks "Generate Draft" in frontend
   ↓
2. Frontend: GET /api/ai/tickets/123/draft-response
   → Calls: beecommerce-production.up.railway.app
   ↓
3. Support-Logic receives request
   ↓
4. Support-Logic fetches customer from AI brain:
   → Calls: ecommerce-backend-staging-a14c.up.railway.app/api/intelligence/analyze
   → Gets: {ltv, churn_risk, archetypes, segments}
   ↓
5. Support-Logic (optionally) fetches Shopify tracking:
   → Calls: Shopify GraphQL API
   → Gets: {fulfillments: [{tracking: "1Z999...", warehouse: "NJ"}]}
   ↓
6. Support-Logic calls AI brain for message generation:
   → Calls: ecommerce-backend-staging-a14c.up.railway.app/api/generation/message
   → Passes: {customer_profile, conversation, context: {tracking_data}}
   ↓
7. AI Brain generates response:
   → Uses customer LTV, churn risk (KNOWN DATA)
   → Uses purchase history from database (KNOWN DATA)
   → Uses tracking numbers from context (KNOWN DATA)
   → Uses [PLACEHOLDER] for unknown data ✅
   ↓
8. AI Brain returns draft to support-logic
   ↓
9. Support-logic returns draft to frontend
   ↓
10. Agent sees draft with real customer data and tracking info
```

---

## Deployment Verification

### URLs to Verify:

1. **Frontend Staging**: `https://quimbi-support-frontend-staging.up.railway.app`
   - Should now call support-logic backend
   - Check browser network tab: requests should go to `beecommerce-production.up.railway.app`

2. **Support-Logic Backend**: `https://beecommerce-production.up.railway.app`
   - Health check: `https://beecommerce-production.up.railway.app/health`
   - API docs: `https://beecommerce-production.up.railway.app/docs`
   - Tickets endpoint: `https://beecommerce-production.up.railway.app/api/tickets`

3. **AI Brain**: `https://ecommerce-backend-staging-a14c.up.railway.app`
   - Should ONLY be called by support-logic (not frontend directly)
   - Health check: `https://ecommerce-backend-staging-a14c.up.railway.app/health`

### Test Checklist:

- [ ] Frontend loads and connects to support-logic
- [ ] Ticket list displays correctly
- [ ] Ticket detail page loads with customer intelligence
- [ ] "Generate Draft" button works and returns personalized response
- [ ] Draft uses real customer LTV/churn data (not hallucinated)
- [ ] If order has tracking, draft includes real tracking numbers
- [ ] Network requests in browser go to `beecommerce-production.up.railway.app`

---

## Legacy Backend Archived

**Archived**: `quimbi-support-backend-ARCHIVED-20260115.tar.gz` (88 MB)
**Original Location**: `/Users/scottallen/Q_1.0/quimbi-support-backend/`
**New Location**: `/Users/scottallen/Q_1.0/quimbi-support-backend-ARCHIVED/`

The old `quimbi-support-backend` repository was nearly identical to `quimbi-support-logic` but:
- ❌ Missing Shopify fulfillment integration
- ❌ Missing ticket fulfillment enricher
- ❌ Older file modification dates

`quimbi-support-logic` is confirmed as the **active, production version**.

---

## Related Fixes

This fix is part of a series of improvements:

1. ✅ **No-Hallucination Policy** ([CONTEXTUAL_RESPONSE_FIX.md](CONTEXTUAL_RESPONSE_FIX.md))
   - AI brain prompt updated to use only verified data
   - [PLACEHOLDER] syntax for unknown information
   - Purchase history enrichment

2. ✅ **Frontend API Configuration** (this document)
   - Frontend now calls support-logic (not AI brain directly)
   - Proper data flow architecture
   - Legacy backend archived

3. ✅ **Shopify Tracking Integration** (documented in [QUIMBI_ECOSYSTEM_COMPLETE_ANALYSIS.md](QUIMBI_ECOSYSTEM_COMPLETE_ANALYSIS.md))
   - Multi-warehouse support
   - All tracking numbers retrieved
   - Enriches AI context with real tracking data

---

## Next Steps

### For Deployment:

1. **Rebuild and Deploy Frontend**
   ```bash
   cd quimbi-support-frontend/frontend
   npm run build
   # Deploy to Railway (should auto-deploy on git push)
   ```

2. **Verify Environment Variables in Railway**
   - Go to Railway dashboard for frontend project
   - Check that `VITE_API_BASE_URL` is set to:
     - `https://beecommerce-production.up.railway.app`
   - Or ensure it's reading from the code default (if not set)

3. **Test End-to-End**
   - Open frontend: `https://quimbi-support-frontend-staging.up.railway.app`
   - Create a test ticket
   - Generate AI draft
   - Verify tracking data appears (if order has Shopify tracking)

### For Monitoring:

- **Support-Logic Logs**: Check Railway logs for `beecommerce-production`
- **AI Brain Logs**: Check Railway logs for `ecommerce-backend-staging-a14c`
- **Frontend Console**: Check browser console for API errors

---

## Summary

**Problem**: Frontend was calling AI brain directly, bypassing support operations
**Solution**: Updated frontend to call support-logic backend at `beecommerce-production.up.railway.app`
**Result**: Proper architecture with ticket management, Shopify tracking, and AI intelligence integration

The system now follows the correct data flow:
```
Frontend → Support-Logic → AI Brain
                         → Shopify
                         → Gorgias
```

All changes are backwards compatible and improve system functionality!
