# Priority 1: Fix NULL Archetype IDs - Investigation Complete

**Date**: January 15, 2026
**Status**: ✅ Root cause identified, solution ready to execute
**Time Invested**: ~45 minutes

---

## Problem Summary

All **94,686 customers** in `fact_customer_current` have **NULL archetype IDs** despite:
- ✅ **101,174 archetype definitions** existing in `platform.dim_archetype_l1/l2/l3`
- ✅ **94,686 customer records** existing in `platform.customer_profiles`

This means the AI brain cannot return archetype-based intelligence for ANY customer.

---

## Root Cause Identified

### What We Found

**1. Archetype Dimension Tables**: ✅ COMPLETE
- 296 L1 archetypes (dominant segment per axis)
- 49,266 L2 archetypes (multi-segment profiles)
- 51,612 L3 archetypes (full fuzzy membership)
- **Total**: 101,174 archetype definitions with valid data

**2. Customer Profiles Table**: ⚠️ INCOMPLETE
```sql
SELECT customer_id, archetype_id, dominant_segments
FROM platform.customer_profiles
LIMIT 5;

Result:
customer_id     | archetype_id | dominant_segments
4595297157295   | unknown      | {}    ← EMPTY!
4595297222831   | unknown      | {}    ← EMPTY!
...
```

**3. Fact Customer Current**: ❌ ALL NULL
```sql
SELECT COUNT(*) FROM fact_customer_current WHERE archetype_l2_id IS NULL;

Result: 94,686 (100%)
```

### Why This Happened

**Timeline**:
1. **January 9, 2026**: Archetypes migrated from switchyard database
   - Copied 101,174 archetype definitions
   - Created dimension tables in platform schema

2. **January 14, 2026**: Customer data expanded
   - fact_customer_current grew from 27,415 → 94,686 rows
   - customer_profiles grew from 27,415 → 94,686 rows
   - Backups created: `fact_customer_current_backup_20260114_113056`

3. **Gap**: Customer scoring NEVER executed
   - Archetypes exist but are orphaned
   - Customers exist but not scored against archetypes
   - `dominant_segments` in customer_profiles is empty `{}`
   - Archetype IDs never assigned

**Root Cause**: After the January 14 customer expansion, nobody ran the scoring step to assign the 94,686 customers to the existing 101,174 archetypes.

---

## Why Simple UPDATE Won't Work

We attempted:
```sql
UPDATE fact_customer_current fcc
SET archetype_l1_id = cp.archetype_l1_id
FROM customer_profiles cp
WHERE fcc.customer_id = cp.customer_id;

Result: UPDATE 0
```

**Why it failed**:
- `customer_profiles.archetype_id = "unknown"` for all customers
- `customer_profiles.dominant_segments = {}` for all customers
- Nothing to copy - the data doesn't exist yet!

We cannot just copy IDs. The customers haven't been **scored** and **assigned** yet.

---

## Solution: Score All Customers Against Existing Archetypes

### Option 1: Use Existing score_all_customers.py Script ✅

**Script**: `/Users/scottallen/Q_1.0/quimbi-AI-brain/scripts/score_all_customers.py`

**What it does**:
1. Loads 94,686 customers from `combined_sales` table
2. Extracts behavioral features (purchase_frequency, value, etc.) for each customer
3. Scores each customer against discovered segments using fuzzy membership
4. Calculates dominant segment per axis
5. Matches to L1/L2/L3 archetypes
6. Saves to JSON files

**Requirements**:
- Needs `discovered_segments.json` file from previous clustering run
- Can load segments from database if file doesn't exist

**Command**:
```bash
cd /Users/scottallen/Q_1.0/quimbi-AI-brain
export DATABASE_URL="postgresql://postgres:XzLuopeMhZwurhlOWaObisBJxiTFViCb@turntable.proxy.rlwy.net:30126/railway"
python scripts/score_all_customers.py
```

**Time**: ~15-20 minutes for 94,686 customers

**Pros**:
- Uses existing 101,174 archetypes
- Efficient (only feature extraction + scoring, no clustering)
- Preserves archetype taxonomy

**Cons**:
- Requires segments file or database query
- Need to modify to load from dim_archetype tables

### Option 2: Use complete_l1_l2_l3_generation.py Script

**Script**: `/Users/scottallen/Q_1.0/quimbi-AI-brain/scripts/complete_l1_l2_l3_generation.py`

**What it does**:
1. Phase 1: Clusters 4K sample to discover segments (can skip if archetypes exist)
2. Phase 2: Scores all 94,686 customers against segments
3. Generates L1/L2/L3 archetypes
4. Saves to JSON files

**Command**:
```bash
cd /Users/scottallen/Q_1.0/quimbi-AI-brain
export DATABASE_URL="postgresql://postgres:XzLuopeMhZwurhlOWaObisBJxiTFViCb@turntable.proxy.rlwy.net:30126/railway"
python scripts/complete_l1_l2_l3_generation.py
```

**Time**: ~20-30 minutes (includes clustering)

**Pros**:
- End-to-end solution
- Can re-cluster if needed
- Well-tested script

**Cons**:
- Re-does clustering (wastes 5-10 minutes)
- May generate different archetypes than existing ones

### Option 3: Create Custom Script to Load from Database ⭐ RECOMMENDED

Create a script that:
1. Loads archetype definitions from `platform.dim_archetype_l1/l2/l3`
2. Reconstructs segment data (cluster centers, scaler params)
3. Scores all 94,686 customers
4. Updates `customer_profiles` and `fact_customer_current`

**Advantage**: Uses existing archetypes, no file dependencies

---

## Recommended Next Steps

### Immediate Action (Choose One):

**Option A**: Run `score_all_customers.py` (if segments file exists)
```bash
cd /Users/scottallen/Q_1.0/quimbi-AI-brain
export DATABASE_URL="postgresql://postgres:XzLuopeMhZwurhlOWaObisBJxiTFViCb@turntable.proxy.rlwy.net:30126/railway"

# Check if segments file exists
ls -la /tmp/discovered_segments*.json

# If exists, run scoring
python scripts/score_all_customers.py

# Then load results to database
python scripts/load_archetypes_to_db.py <output_file>
```

**Option B**: Run complete generation (safest, takes longer)
```bash
cd /Users/scottallen/Q_1.0/quimbi-AI-brain
export DATABASE_URL="postgresql://postgres:XzLuopeMhZwurhlOWaObisBJxiTFViCb@turntable.proxy.rlwy.net:30126/railway"

python scripts/complete_l1_l2_l3_generation.py
```

**Option C**: Create database-driven scoring script (recommended for production)
- This is the cleanest approach
- Loads segments directly from `platform.dim_archetype_*` tables
- No file dependencies
- Estimated dev time: 30-45 minutes

---

## Expected Result

After running the scoring script:

**1. customer_profiles updated**:
```sql
SELECT customer_id, archetype_id, archetype_level, dominant_segments
FROM platform.customer_profiles
LIMIT 3;

customer_id     | archetype_id      | level | dominant_segments
4595297157295   | arch_L1_141985    | L1    | {"purchase_frequency": "medium_...", ...}
4595297222831   | arch_L1_058392    | L1    | {"purchase_frequency": "high_...", ...}
```

**2. fact_customer_current updated**:
```sql
SELECT customer_id, archetype_l1_id, archetype_l2_id, lifetime_value
FROM fact_customer_current
WHERE archetype_l1_id IS NOT NULL
LIMIT 3;

customer_id     | archetype_l1_id   | archetype_l2_id    | lifetime_value
5025206403247   | arch_L1_141985    | arch_L2_103768     | $877,638.00
5149952606383   | arch_L1_058392    | arch_L2_049221     | $534,527.74
```

**3. API queries work**:
```bash
curl https://quimbi-ai-brain-staging.up.railway.app/api/intelligence/analyze \
  -H "X-API-Key: $ADMIN_KEY" \
  -H "Content-Type: application/json" \
  -d '{"customer_id": "5971333382399"}'

# Returns archetype information instead of NULL
```

---

## Files Created During Investigation

1. **populate_archetype_ids.py** - Simple UPDATE attempt (didn't work)
2. **assign_archetypes_to_customers.py** - Matching attempt (revealed empty dominant_segments)
3. **ARCHETYPE_ASSIGNMENT_DIAGNOSIS.md** - Complete root cause analysis
4. **This file** - Summary and action plan

---

## Decision Point

**YOU** need to decide:

1. **Run existing scripts now** (15-30 minutes, may have file dependencies)
2. **Create clean database-driven script** (45 min dev + 15 min run = 1 hour total, better long-term)
3. **Wait** and let me create the database-driven script first (recommended)

Which approach would you like to take?

---

**Investigation Completed**: January 15, 2026 1:15 PM
**Status**: Ready to execute solution
**Blocker**: Need decision on which approach to use
