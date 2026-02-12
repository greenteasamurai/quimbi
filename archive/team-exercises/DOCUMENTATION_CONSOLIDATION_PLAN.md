# Documentation Consolidation Plan
**Date:** 2026-01-29
**Status:** IN PROGRESS

## Executive Summary

Three-team analysis (Engineering, Infrastructure/Data, Data Science) revealed:
- 1,243 markdown files with significant redundancy
- **CRITICAL**: Hardcoded axis counts (9, 13, 14) in docs and production code
- Missing operational documentation (testing, monitoring, DR)
- Excellent technical depth but scattered across too many files

---

## Critical Issues Found

### 1. Hardcoded Values (HIGHEST PRIORITY)

**Problem**: Documentation and code reference static axis counts that change over time.

**Files with Hardcoding**:
- `quimbi-AI-brain/docs/ARCHETYPE_SYSTEM_TECHNICAL.md` → "9 axes"
- `quimbi-AI-brain/docs/SEGMENTATION_GUIDE.md` → "13 axes" (20+ times)
- `quimbi-AI-brain/docs/FCM_TEMPORAL_DRIFT_SYSTEM.md` → "14 axes"
- `quimbi-AI-brain/backend/segmentation/README.md` → "13 axes"
- `quimbi-AI-brain/backend/api/routers/system.py:75` → `axis_count=13` (PRODUCTION CODE)
- `quimbi-AI-brain/backend/segmentation/sampling_strategy.py:311` → `num_axes: int = 13`

**Impact**: System evolution breaks documentation; team confusion; maintenance burden.

**Fix Strategy**:
```
Replace: "13 behavioral axes"
With: "N behavioral axes (dynamically discovered from customer data)"

Replace: axis_count=13
With: axis_count=len(get_behavioral_axes_config())
```

### 2. Documentation Redundancy

**Architecture Docs**: 5+ files saying the same thing
- Main README.md
- AI-brain/docs/ARCHITECTURE.md
- AI-brain/README.md
- support-logic/ARCHITECTURE.md
- support-logic/README.md

**Database Schema**: Described in 4+ places
**API Docs**: 3+ sources of truth
**Deployment**: Scattered across multiple files

### 3. Missing Critical Documentation

**Engineering**:
- Development workflow (git branching, PR process)
- Testing strategy and coverage
- Error handling and monitoring

**Infrastructure**:
- Disaster recovery procedures
- Monitoring setup and alerts
- Infrastructure inventory

**Data Science**:
- Feature engineering guide
- Model validation playbook
- Experimentation framework

---

## Consolidated Documentation Structure

```
/Users/scottallen/Q_1.0/
│
├── README.md                          # Entry point - links to role-specific guides
│
├── FOR_ENGINEERING/
│   ├── ARCHITECTURE.md                # System architecture (consolidated)
│   ├── API_CONTRACTS.md               # All API endpoints (or OpenAPI gen)
│   ├── DEVELOPMENT_WORKFLOW.md        # Git, PRs, testing, CI/CD
│   ├── DEPLOYMENT_GUIDE.md            # Local, staging, production
│   └── TESTING_STRATEGY.md            # Unit, integration, e2e tests
│
├── FOR_INFRASTRUCTURE/
│   ├── INFRASTRUCTURE_INVENTORY.md    # All services, databases, connections
│   ├── SCALING_PLAYBOOK.md            # KEEP (already excellent)
│   ├── DATABASE_SCHEMA.md             # Consolidated schema reference
│   ├── DISASTER_RECOVERY.md           # Backup, restore, RTO/RPO
│   ├── MONITORING_SETUP.md            # Alerts, dashboards, on-call
│   └── SECURITY_COMPLIANCE.md         # PII, encryption, GDPR
│
├── FOR_DATA_SCIENCE/
│   ├── DATA_SCIENCE_GUIDE.md          # Consolidated methodology
│   ├── CLUSTERING_METHODOLOGY.md      # KEEP (behavioral clustering)
│   ├── ML_MODELS.md                   # Churn, LTV prediction
│   ├── FEATURE_ENGINEERING.md         # How to design new axes
│   └── EXPERIMENTATION_FRAMEWORK.md   # A/B testing, validation
│
├── QUICK_START.md                     # Fast onboarding (keep existing)
├── DEPLOYMENT_READY.md                # KEEP (security config)
└── archive/                           # Move 1000+ historical docs here
    ├── implementation-logs/           # GSD logs, completion reports
    ├── debugging/                     # One-off fixes, diagnostics
    ├── team-exercises/                # Planning exercises
    └── superseded/                    # Old architecture docs
```

---

## Implementation Plan

### Phase 1: Fix Critical Issues (Week 1)

**Day 1-2: Fix Hardcoded Values**
- [ ] Create `backend/config/behavioral_axes_config.py` (single source of truth)
- [ ] Update `system.py:75` to use dynamic axis count
- [ ] Update `sampling_strategy.py:311` to calculate dynamically
- [ ] Replace all "N axes" hardcodings with dynamic references

**Day 3-4: Create Role-Specific Directories**
- [ ] Create `/FOR_ENGINEERING/`, `/FOR_INFRASTRUCTURE/`, `/FOR_DATA_SCIENCE/`
- [ ] Move existing docs to appropriate directories
- [ ] Update main README.md with navigation to role-specific guides

**Day 5: Critical Missing Docs**
- [ ] Create DEVELOPMENT_WORKFLOW.md (git, PRs, testing)
- [ ] Create MONITORING_SETUP.md (alerts, dashboards)
- [ ] Create INFRASTRUCTURE_INVENTORY.md (databases, connections)

### Phase 2: Consolidate Redundancy (Week 2)

**Architecture Consolidation**
- [ ] Create single `/FOR_ENGINEERING/ARCHITECTURE.md`
- [ ] Extract content from 5+ architecture docs
- [ ] Add cross-references in repo READMEs
- [ ] Archive old architecture docs

**Database Documentation**
- [ ] Create single `/FOR_INFRASTRUCTURE/DATABASE_SCHEMA.md`
- [ ] Consolidate schema descriptions from 4+ sources
- [ ] Include: star schema, tables, indexes, migrations

**Segmentation Docs**
- [ ] Merge SEGMENTATION_GUIDE.md + backend/segmentation/README.md
- [ ] Create authoritative `/FOR_DATA_SCIENCE/CLUSTERING_METHODOLOGY.md`
- [ ] Remove hardcoded axis references during merge

### Phase 3: Archive Historical Docs (Week 3)

**Move to `/archive/`**
- [ ] GSD implementation logs (10+ files)
- [ ] Priority completion reports
- [ ] Team analysis exercises (TEAM_A, TEAM_B)
- [ ] One-off debugging docs
- [ ] Superseded architecture docs
- [ ] Old test results

**Add Deprecation Notices**
- [ ] Update archived docs with "ARCHIVED" prefix
- [ ] Add README in archive explaining structure
- [ ] Create `/archive/INDEX.md` for searchability

### Phase 4: Create Missing Documentation (Week 4)

**Engineering**
- [ ] TESTING_STRATEGY.md (unit, integration, e2e, coverage)
- [ ] API_CONTRACTS.md (or generate from OpenAPI)

**Infrastructure**
- [ ] DISASTER_RECOVERY.md (backup, restore, RTO/RPO)
- [ ] SECURITY_COMPLIANCE.md (PII, encryption, GDPR)

**Data Science**
- [ ] FEATURE_ENGINEERING.md (designing new axes)
- [ ] EXPERIMENTATION_FRAMEWORK.md (A/B testing, validation)

---

## Hardcoding Fix Reference

### Pattern to Find
```bash
# Search for hardcoded axis references
grep -r "13 axes" quimbi-AI-brain/docs/
grep -r "14 axes" quimbi-AI-brain/docs/
grep -r "axis_count=13" quimbi-AI-brain/backend/
```

### Replacement Patterns

**In Documentation**:
```markdown
# BEFORE (❌ Hardcoded)
The system analyzes customer behavior across 13 behavioral axes.

# AFTER (✅ Dynamic)
The system analyzes customer behavior across N behavioral axes,
dynamically discovered from customer purchase and support data.
(Current configuration: 13 axes in production as of 2026-01-29)
```

**In Code**:
```python
# BEFORE (❌ Hardcoded)
axis_count=13

# AFTER (✅ Dynamic)
from backend.config.behavioral_axes import get_axis_count
axis_count=get_axis_count()
```

### New Config File Structure
```python
# backend/config/behavioral_axes_config.py
"""
Single source of truth for behavioral axes configuration.
"""
from typing import List, Dict

BEHAVIORAL_AXES: List[Dict] = [
    {'name': 'purchase_frequency', 'type': 'numeric'},
    {'name': 'purchase_value', 'type': 'numeric'},
    # ... dynamically configured list
]

def get_axis_count() -> int:
    """Get current number of behavioral axes."""
    return len(BEHAVIORAL_AXES)

def get_axis_names() -> List[str]:
    """Get list of axis names."""
    return [axis['name'] for axis in BEHAVIORAL_AXES]
```

---

## Validation Criteria

**Phase 1 Complete When**:
- [ ] No hardcoded "N axes" found in grep search
- [ ] Production code uses dynamic axis count
- [ ] All three role directories created
- [ ] Main README updated with navigation

**Phase 2 Complete When**:
- [ ] Single source of truth for architecture
- [ ] Single source of truth for database schema
- [ ] Segmentation docs consolidated
- [ ] All duplicates archived

**Phase 3 Complete When**:
- [ ] 1000+ files moved to /archive/
- [ ] Archive INDEX.md created
- [ ] Deprecation notices added

**Phase 4 Complete When**:
- [ ] All "Missing Documentation" items created
- [ ] Cross-references added between docs
- [ ] New engineer onboarding tested

---

## Success Metrics

**Before**: 1,243 markdown files, unclear documentation structure
**After**: <50 active documentation files, clear role-based navigation

**Before**: Hardcoded values in docs and code
**After**: Dynamic references with single source of truth

**Before**: Missing operational docs
**After**: Complete coverage (dev workflow, monitoring, DR)

**Before**: New engineer onboarding confusion
**After**: Clear path: README → Role Guide → Deep Dive

---

## Next Steps

1. **Immediate**: Review this plan with stakeholders
2. **Day 1**: Begin Phase 1 (hardcoding fixes)
3. **Weekly**: Progress check on each phase
4. **Month 1**: Complete all phases

**Questions?** Contact: scott@quimbi.com
