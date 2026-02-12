# Data Science Documentation

**Audience:** Data Scientists, ML Engineers, Data Analysts, Analytics Engineers

This directory contains documentation for data science methodology, machine learning models, clustering algorithms, and analytics.

---

## Quick Navigation

### Methodology
- **Available Now:** [/quimbi-AI-brain/docs/BEHAVIORAL_CLUSTERING_METHODOLOGY.md](/Users/scottallen/Q_1.0/quimbi-AI-brain/docs/BEHAVIORAL_CLUSTERING_METHODOLOGY.md) - Core clustering methodology
- **Available Now:** [/quimbi-AI-brain/docs/SEGMENTATION_GUIDE.md](/Users/scottallen/Q_1.0/quimbi-AI-brain/docs/SEGMENTATION_GUIDE.md) - Segmentation implementation
- **Available Now:** [/quimbi-AI-brain/docs/FCM_TEMPORAL_DRIFT_SYSTEM.md](/Users/scottallen/Q_1.0/quimbi-AI-brain/docs/FCM_TEMPORAL_DRIFT_SYSTEM.md) - Temporal drift detection

### ML Models
- **Available Now:** [/quimbi-AI-brain/backend/ml/README.md](/Users/scottallen/Q_1.0/quimbi-AI-brain/backend/ml/README.md) - Churn and LTV models

### Configuration
- **Available Now:** [/quimbi-AI-brain/backend/config/behavioral_axes_config.py](/Users/scottallen/Q_1.0/quimbi-AI-brain/backend/config/behavioral_axes_config.py) - Behavioral axes configuration (single source of truth)

### Feature Engineering
- Coming Soon: `FEATURE_ENGINEERING.md` - How to design new axes
- Current: See clustering methodology docs

### Experimentation
- Coming Soon: `EXPERIMENTATION_FRAMEWORK.md` - A/B testing, validation
- Coming Soon: `MODEL_VALIDATION.md` - Silhouette thresholds, retraining

---

## What Belongs Here?

**✅ Data Science Documentation:**
- Clustering methodology (Fuzzy C-Means, hierarchical)
- ML models (churn, LTV prediction)
- Feature engineering (behavioral axes design)
- Model validation and experimentation
- Analytics and metrics
- Data quality monitoring
- Behavioral segmentation

**❌ Not Data Science Focus:**
- Infrastructure and databases → `/FOR_INFRASTRUCTURE/`
- API contracts and deployment → `/FOR_ENGINEERING/`
- Operational procedures → `/FOR_INFRASTRUCTURE/`

---

## Current Status

**Phase:** Documentation consolidation in progress (as of 2026-01-29)

**Completed:**
- ✅ Created role-based directory structure
- ✅ Fixed hardcoded axis references (was 9, 13, and 14 - now dynamic)
- ✅ Created behavioral_axes_config.py (single source of truth)
- ✅ Excellent methodology documentation (BEHAVIORAL_CLUSTERING_METHODOLOGY.md)

**In Progress:**
- ⏳ Consolidating segmentation documentation
- ⏳ Removing remaining hardcoded axis references

**Next:**
- Consolidate SEGMENTATION_GUIDE.md + backend/segmentation/README.md
- Create FEATURE_ENGINEERING.md (how to add new axes)
- Create MODEL_VALIDATION.md (thresholds, retraining criteria)
- Create EXPERIMENTATION_FRAMEWORK.md (A/B testing)

---

## Key Concepts

### Behavioral Axes System
The system uses **N behavioral axes dynamically discovered** from customer purchase and support data.

**Current Production Configuration:** 13 axes (as of 2026-01-29)
- 8 marketing/e-commerce axes
- 5 support/service axes

**Configuration:** `backend/config/behavioral_axes_config.py` (single source of truth)

**Important:** Never hardcode axis counts. Always use:
```python
from backend.config import get_axis_count
num_axes = get_axis_count()  # Dynamic
```

### Clustering Methodology
- **Algorithm:** Fuzzy C-Means (FCM) with hierarchical refinement
- **Performance:** 93,564 customers clustered in ~17 minutes (12-14x faster than full-population)
- **Quality:** Average silhouette score of 0.820 (excellent)
- **Strategy:** Two-stage (sample-based discovery + population assignment)

### ML Models
- **Churn Prediction:** Predicts customer churn risk
- **LTV Prediction:** Estimates customer lifetime value
- **Feature Engineering:** Derived from behavioral axes

---

## Performance Metrics

**Clustering:**
- Runtime: 16.7 minutes for 93K customers
- Memory: Chunked streaming (10x reduction)
- Sample size: 5.3% (5K from 93K)
- Accuracy: ~96% (acceptable trade-off)

**Real-Time Assignment:**
- API latency: <100ms for customer profile lookup
- New customer assignment: Instant (no re-clustering needed)

See [SEGMENTATION_GUIDE.md](/Users/scottallen/Q_1.0/quimbi-AI-brain/docs/SEGMENTATION_GUIDE.md) for detailed benchmarks.

---

## Contributing

When adding data science documentation:
1. **Methodology first**: Document the "why" before the "how"
2. **No hardcoding**: Use dynamic configuration for axes and parameters
3. **Metrics matter**: Include performance benchmarks and baselines
4. **Reproducibility**: Document random seeds, hyperparameters
5. **Trade-offs**: Explain accuracy vs. speed vs. cost trade-offs

---

## Related Documentation

- [For Engineering](/Users/scottallen/Q_1.0/FOR_ENGINEERING/) - Architecture, APIs, development
- [For Infrastructure](/Users/scottallen/Q_1.0/FOR_INFRASTRUCTURE/) - Scaling, databases, monitoring
- [Main README](/Users/scottallen/Q_1.0/README.md) - Workspace overview

---

**Last Updated:** 2026-01-29
**Status:** Structure created, content migration in progress
