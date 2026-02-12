# Archetype Assignment Diagnosis

**Date**: January 15, 2026
**Status**: Root cause identified - clustering needed

---

## Problem Statement

All 94,686 customers in `fact_customer_current` have NULL archetype IDs despite:
- ✅ 101,174 archetype definitions exist in `platform.dim_archetype_l1/l2/l3`
- ✅ 94,686 customer records exist in `platform.customer_profiles`

---

## Root Cause Analysis

### Investigation Results

**1. Archetype Dimension Tables** ✅ COMPLETE
```
platform.dim_archetype_l1: 296 archetypes
platform.dim_archetype_l2: 49,266 archetypes
platform.dim_archetype_l3: 51,612 archetypes

Sample L1 archetype (arch_L1_141985):
- Population: 39.84% (37,719 members)
- Has valid dominant_segments JSON with 9 axes
```

**2. Customer Profiles Table** ⚠️ INCOMPLETE
```
platform.customer_profiles: 94,686 records

Problem: ALL customers have:
- archetype_id: "unknown"
- archetype_level: "L1"
- dominant_segments: {}  ← EMPTY JSON!
- segment_memberships: null
```

**3. Fact Customer Current** ❌ NULL
```
public.fact_customer_current: 94,686 records

Problem: ALL customers have:
- archetype_l1_id: NULL
- archetype_l2_id: NULL
- archetype_l3_id: NULL
```

---

## Root Cause

The archetype dimension tables were **migrated** from switchyard database on **January 9, 2026**.

However, **customer-to-archetype assignment** was **never executed** after migration.

**What happened:**
1. ✅ Archetypes generated (possibly from switchyard's 27K customer subset)
2. ✅ Archetypes migrated to turntable
3. ❌ Customers in turntable (94,686) were NEVER scored against these archetypes
4. ❌ `dominant_segments` in customer_profiles is empty
5. ❌ `archetype_l*_id` in fact_customer_current is NULL

---

## Why Simple UPDATE Won't Work

We tried:
```sql
UPDATE fact_customer_current
SET archetype_l1_id = cp.archetype_l1_id
FROM customer_profiles cp
WHERE fcc.customer_id = cp.customer_id
```

**Result**: UPDATE 0 rows

**Reason**: `customer_profiles.archetype_id = 'unknown'` for all customers

We cannot just copy IDs - the customers haven't been assigned yet!

---

## Solution Required

### Option 1: Re-Score All 94,686 Customers (RECOMMENDED)

**What**: Calculate behavioral features for each customer and match to existing archetypes

**How**: Use the clustering engine to:
1. Load existing archetypes from dim_archetype_l1/l2/l3
2. For each of 94,686 customers:
   - Extract behavioral features (purchase_frequency, value, etc.)
   - Calculate fuzzy membership scores for all segments
   - Find dominant segment per axis
   - Match dominant_segments to L1 archetypes
3. Update customer_profiles with dominant_segments
4. Update fact_customer_current with archetype IDs

**Script**: `scripts/complete_l1_l2_l3_generation.py`

**Time**: ~15-20 minutes for 94,686 customers

**Pros**:
- Uses existing 101,174 archetypes
- Assigns all 94,686 customers
- Populates all fields correctly

**Cons**:
- Takes 15-20 minutes
- Requires computational resources

### Option 2: Re-Run Full Clustering (ALTERNATIVE)

**What**: Regenerate archetypes from scratch using all 94,686 customers

**How**:
1. Sample 4K customers for clustering
2. Discover segments per axis
3. Generate L1/L2/L3 archetypes
4. Score all 94,686 customers against new archetypes
5. Assign archetype IDs

**Time**: ~20-30 minutes

**Pros**:
- Archetypes tailored to current 94,686 customer base
- May discover new behavioral patterns

**Cons**:
- Loses existing 101,174 archetypes (would need to backup)
- Takes longer
- May create incompatibility with existing archetype references

---

## Recommended Action

**Execute Option 1: Re-Score Customers Against Existing Archetypes**

### Step 1: Check if script supports "score-only" mode

```bash
cd /Users/scottallen/Q_1.0/quimbi-AI-brain
python scripts/complete_l1_l2_l3_generation.py --help
```

### Step 2: If no "score-only" mode, modify script

The script `complete_l1_l2_l3_generation.py` has two phases:
- Phase 1: Discover segments (4K sample clustering)
- Phase 2: Score all customers

We need to **skip Phase 1** and just run **Phase 2** using existing archetypes.

### Step 3: Run scoring

```bash
# This will load archetypes from database and score all customers
python scripts/score_all_customers_against_existing_archetypes.py
```

**Expected Result**:
- customer_profiles.dominant_segments populated
- customer_profiles.archetype_id updated
- fact_customer_current.archetype_l1_id/l2_id/l3_id populated

---

## Database State Timeline

**January 9, 2026**: Archetype migration from switchyard
- Created platform.dim_archetype_l1/l2/l3 tables
- Populated with 101,174 archetypes
- Backfilled from switchyard database

**January 14, 2026**: Database expansion
- fact_customer_current expanded from 27,415 to 94,686 rows
- customer_profiles expanded from 27,415 to 94,686 rows
- Backups created before expansion

**January 15, 2026**: Current state
- 101,174 archetypes exist
- 94,686 customers exist
- **0 customers assigned to archetypes** ← Problem!

---

## Files to Check

1. `scripts/complete_l1_l2_l3_generation.py` - Full generation script
2. `scripts/score_all_customers.py` - Customer scoring script
3. `scripts/load_archetypes_to_db.py` - Archetype loading
4. `backend/segmentation/multi_axis_clustering_engine.py` - Core clustering engine

---

## Next Steps

1. **Immediate**: Review `scripts/score_all_customers.py` to see if it can score against existing archetypes
2. **If not**: Modify `complete_l1_l2_l3_generation.py` to skip Phase 1 (clustering) and only run Phase 2 (scoring)
3. **Execute**: Run scoring for all 94,686 customers
4. **Verify**: Check that fact_customer_current archetype IDs are populated
5. **Validate**: Sample check that assignments make sense

---

**Diagnosis Complete**: January 15, 2026 13:10 PM
**Next Action**: Execute customer scoring script
