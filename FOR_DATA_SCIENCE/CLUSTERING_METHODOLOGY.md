# Multi-Axis Behavioral Clustering Methodology

**Version**: 1.0.0
**Status**: Production
**Last Updated**: 2026-01-29

---

## Table of Contents

1. [Overview](#overview)
2. [Theoretical Foundation](#theoretical-foundation)
3. [Behavioral Axes Framework](#behavioral-axes-framework)
4. [Clustering Algorithm](#clustering-algorithm)
5. [Archetype System (L1/L2/L3)](#archetype-system-l1l2l3)
6. [Production Implementation](#production-implementation)
7. [Use Cases](#use-cases)

---

## Overview

The Q 1.0 platform uses a **multi-axis behavioral clustering methodology** to segment customers along N independent behavioral dimensions. Unlike traditional RFM segmentation, this approach:

- Clusters customers **independently per axis** (no forced correlations)
- Uses **fuzzy membership** (customers belong to ALL segments with varying strengths)
- Generates **hierarchical archetypes** (L1/L2/L3) for different use cases
- **Dynamically configures axes** based on available customer data

**Key Insight**: Customers are not single-segment. A customer can be simultaneously:
- "high_frequency_loyalist" (78.6% membership)
- "occasional_buyer" (17.5% membership)
- "one_time_customer" (3.9% membership)

This fuzzy approach enables **nuanced behavioral understanding** impossible with hard segmentation.

---

## Theoretical Foundation

### Why Multi-Axis Clustering?

**Traditional Segmentation (RFM)**:
```
Customer = {Recency, Frequency, Monetary}
         → Single cluster assignment
         → Example: "Champion" or "At-Risk"
```

**Problem**: Forces all behavior into single segment, missing nuance.

**Multi-Axis Segmentation**:
```
Customer = {
  purchase_frequency: fuzzy_membership{...},
  purchase_value: fuzzy_membership{...},
  loyalty_trajectory: fuzzy_membership{...},
  ...N axes
}
```

**Advantage**: Each dimension discovered independently, preserving behavioral complexity.

### Fuzzy C-Means (FCM)

Unlike K-Means (hard clustering), Fuzzy C-Means assigns **membership scores** to ALL clusters.

**Mathematical Foundation**:

```python
# 1. Standardize customer features using population scaler
customer_scaled = (customer_vector - μ_population) / σ_population

# 2. Calculate Euclidean distance to all segment centers
distance_i = ||customer_scaled - center_i||

# 3. Convert distances to similarities (exponential decay)
similarity_i = exp(-distance_i)

# 4. Normalize similarities to sum = 1.0 (fuzzy membership)
membership_i = similarity_i / Σ(similarity_j)
```

**Result**: Each customer has membership score ∈ [0,1] for EVERY segment in EVERY axis.

**Example**:
```json
{
  "purchase_frequency": {
    "high_frequency_loyalists": 0.786,   // Strong membership
    "occasional_buyers": 0.175,          // Weak membership
    "one_time_customers": 0.039          // Very weak membership
  }
  // Sum = 1.000 ✓
}
```

###Hierarchical Refinement

Within each axis, segments can be **hierarchically subdivided** up to 3 levels deep.

**Algorithm**:
```python
def hierarchical_clustering(segment, depth=0, max_depth=3):
    if depth >= max_depth or len(segment.customers) < 100:
        return [segment]  # Leaf node

    # Calculate diversity metrics
    diversity = calculate_diversity(segment)

    if not should_subdivide(diversity):
        return [segment]  # Homogeneous enough

    # Subdivide using fuzzy c-means
    subsegments = fuzzy_cluster(segment.customers, k=2)

    # Recursively refine each subsegment
    refined = []
    for subseg in subsegments:
        refined.extend(
            hierarchical_clustering(subseg, depth+1, max_depth)
        )

    return refined
```

**Result**: Natural behavioral clusters at varying granularity (e.g., "high_frequency" → "daily_buyers" vs "weekly_shoppers").

---

## Behavioral Axes Framework

### Configuration

Axes are dynamically configured in [backend/config/behavioral_axes_config.py](../../quimbi-AI-brain/backend/config/behavioral_axes_config.py).

**Current Production Configuration** (13 axes as of 2026-01-29):

#### Marketing Axes (8)

| Axis | Purpose | Key Features |
|------|---------|--------------|
| **purchase_frequency** | How often they buy | `orders_per_month`, `avg_gap`, `consistency` |
| **purchase_value** | How much they spend | `lifetime_value`, `AOV`, `value_trend` |
| **category_exploration** | Product variety seeking | `unique_categories`, `diversity`, `exploration_breadth` |
| **price_sensitivity** | Discount dependency | `discount_rate`, `full_price_ratio` |
| **purchase_cadence** | When they buy | `weekend_ratio`, `business_hours`, `timing` |
| **customer_maturity** | Lifecycle stage | `tenure`, `maturity_score`, `acceleration` |
| **repurchase_behavior** | Loyalty patterns | `repeat_rate`, `loyalty_index` |
| **return_behavior** | Refund patterns | `refund_rate`, `items_returned_pct` |

#### Support Axes (5)

| Axis | Purpose | Key Features |
|------|---------|--------------|
| **communication_preference** | Channel/timing | `primary_channel`, `preferred_time`, `weekend_ratio` |
| **problem_complexity_profile** | Issue proneness | `refund_rate`, `product_switching`, `discount_dependency` |
| **loyalty_trajectory** | Churn risk | `frequency_trend`, `value_trend`, `churn_risk_score` |
| **product_knowledge** | Expertise level | `product_concentration`, `repeat_rate`, `mastery` |
| **value_sophistication** | Price preferences | `avg_item_price`, `discount_hunt_score`, `spend_consistency` |

**Note**: Additional axes (e.g., `support_history`) can be added when data becomes available (requires Gorgias integration).

### Feature Engineering

Each axis has a dedicated feature extraction function:

```python
# backend/segmentation/ecommerce_feature_extraction.py

class EcommerceFeatureExtractor:
    def extract_purchase_frequency_features(
        self,
        orders: pd.DataFrame
    ) -> Dict[str, float]:
        """
        Extract frequency-related features.

        Returns:
            {
                'orders_per_month': float,
                'avg_days_between_orders': float,
                'purchase_consistency': float,  # 0-1
                'trend_direction': float        # -1 to 1
            }
        """
        if orders.empty:
            return {}

        # Calculate features...
        return features
```

---

## Clustering Algorithm

### Step-by-Step Process

#### 1. Feature Extraction

```python
# For each customer, extract features across all N axes
features = {
    'purchase_frequency': {
        'orders_per_month': 2.5,
        'avg_days_between_orders': 12.3,
        'consistency': 0.75
    },
    'purchase_value': {
        'lifetime_value': 1250.00,
        'avg_order_value': 125.00,
        'value_trend': 0.15
    },
    # ...N axes
}
```

#### 2. Per-Axis Clustering

For **each axis independently**:

```python
from sklearn_extra.cluster import FuzzyKMeans

# Extract features for this axis from all customers
axis_features = [customer.features[axis_name] for customer in customers]

# Scale features using RobustScaler (handles outliers)
scaler = RobustScaler()
scaled_features = scaler.fit_transform(axis_features)

# Optimize k (number of clusters) using silhouette score
best_k = optimize_k(scaled_features, min_k=2, max_k=6)

# Cluster using Fuzzy C-Means
model = FuzzyKMeans(
    n_clusters=best_k,
    m=2.0,                  # Fuzziness parameter
    max_iter=300,
    random_state=42
)
model.fit(scaled_features)

# Extract fuzzy membership matrix (customers × segments)
fuzzy_memberships = model.predict(scaled_features)
cluster_centers = model.cluster_centers_
```

#### 3. Hierarchical Refinement

```python
# For each discovered segment, check if subdivision improves quality
for segment in discovered_segments:
    if should_subdivide(segment):
        subsegments = hierarchical_clustering(
            segment,
            depth=1,
            max_depth=3
        )
        discovered_segments.extend(subsegments)
```

#### 4. Segment Naming (AI-Powered)

```python
# Use Claude API to generate human-readable names
from anthropic import Anthropic

client = Anthropic(api_key=API_KEY)

response = client.messages.create(
    model="claude-3-5-haiku-20241022",
    max_tokens=200,
    messages=[{
        "role": "user",
        "content": f"""
        Analyze this customer segment:

        Axis: {axis_name}
        Feature statistics: {segment_stats}
        Example customers: {sample_customers}

        Generate a concise 2-3 word name and 1-sentence interpretation.
        """
    }]
)

segment_name = response.content[0].text  # e.g., "high_frequency_loyalists"
```

#### 5. Customer Profile Calculation

For **each customer**, compute fuzzy membership across all segments in all axes:

```python
customer_profile = {
    'customer_id': 'C-12345',
    'fuzzy_memberships': {
        'purchase_frequency': {
            'high_frequency_loyalists': 0.786,
            'occasional_buyers': 0.175,
            'one_time_customers': 0.039
        },
        'purchase_value': {
            'premium_spenders': 0.650,
            'medium_value': 0.280,
            'budget_conscious': 0.070
        },
        # ...N axes
    },
    'dominant_segments': {
        'purchase_frequency': 'high_frequency_loyalists',
        'purchase_value': 'premium_spenders',
        # ...N axes (argmax per axis)
    }
}
```

---

## Archetype System (L1/L2/L3)

### Three-Tier Hierarchy

The fuzzy memberships are **consolidated into three archetype tiers** for different use cases:

```
Customer Fuzzy Memberships (N axes × K segments)
    │
    ├─> L1: Dominant segment per axis (argmax)
    ├─> L2: Segments with membership ≥10% (filtered + renormalized)
    └─> L3: Complete fuzzy vector (all memberships preserved)
```

### L1 Archetypes (Broad Segmentation)

**Method**: Single highest-scoring segment per axis

**Calculation**:
```python
l1_profile = {}
for axis in fuzzy_memberships:
    l1_profile[axis] = argmax(fuzzy_memberships[axis])

# Example:
# {'purchase_frequency': 'high_frequency_loyalists',
#  'purchase_value': 'premium_spenders',
#  'loyalty_trajectory': 'stable'}
```

**Archetype ID Generation**:
```python
import hashlib
import json

profile_str = json.dumps(l1_profile, sort_keys=True)
hash_val = hashlib.md5(profile_str.encode()).hexdigest()[:6]
archetype_id = f"arch_l1_{hash_val}"
```

**Use Cases**:
- Campaign targeting ("target all premium_spenders")
- Executive dashboards ("show distribution across frequency tiers")
- Broad segmentation reports

**Production Stats**:
- ~296 unique L1 archetypes
- Avg ~320 customers per archetype
- ~10% of total customer base per top archetype

### L2 Archetypes (AI Personalization)

**Method**: All segments with membership ≥10%, renormalized to sum=1

**Calculation**:
```python
l2_profile = {}
for axis in fuzzy_memberships:
    # Filter segments with membership ≥ 0.10
    filtered = {
        seg: score
        for seg, score in fuzzy_memberships[axis].items()
        if score >= 0.10
    }

    # Renormalize to sum = 1.0
    total = sum(filtered.values())
    l2_profile[axis] = {
        seg: score / total
        for seg, score in filtered.items()
    }

# Example:
# {'purchase_frequency': {
#      'high_frequency_loyalists': 0.818,  # 0.786 / 0.961
#      'occasional_buyers': 0.182          # 0.175 / 0.961
#  }}
```

**Use Cases**:
- AI response personalization ("this customer is primarily X but also Y")
- Product recommendations (multi-segment affinity)
- Dynamic pricing (nuanced value perception)

**Production Stats**:
- ~49,266 unique L2 archetypes
- Avg ~1.9 customers per archetype
- Much higher granularity than L1

### L3 Archetypes (Complete Fingerprint)

**Method**: Preserve complete fuzzy membership vectors

**Calculation**:
```python
l3_profile = fuzzy_memberships  # No transformation

# Complete vector including weak memberships:
# {'purchase_frequency': {
#      'high_frequency_loyalists': 0.786,
#      'occasional_buyers': 0.175,
#      'one_time_customers': 0.039  # Even 3.9% preserved
#  }}
```

**Use Cases**:
- Research analytics (detailed behavior patterns)
- Lookalike modeling (find customers with similar complete profiles)
- Precision targeting (exact behavioral match)

**Production Stats**:
- ~51,612 unique L3 archetypes
- Avg ~1.8 customers per archetype
- Near-unique customer fingerprints

---

## Production Implementation

### Generation Pipeline

```bash
# Step 1: Generate archetypes from transaction data
python scripts/generate_l1_l2_l3_archetypes.py

# Output: /tmp/archetypes_l1_l2_l3_20260129_103000.json
# Duration: ~15-20 minutes for 94K customers
```

### Database Loading

```bash
# Step 2: Create dimension tables
python scripts/create_platform_dimension_tables.py \
    /tmp/archetypes_l1_l2_l3_20260129_103000.json

# Actions:
# - DROP/CREATE platform.dim_archetype_l1/l2/l3
# - INSERT archetype definitions
# Duration: ~2-3 minutes

# Step 3: Load customer assignments
python scripts/create_customer_archetype_table.py \
    /tmp/archetypes_l1_l2_l3_20260129_103000.json

# Actions:
# - DROP/CREATE platform.customer_archetypes
# - INSERT 94K+ customer assignments
# Duration: ~30 seconds
```

### Production Schedule

**Weekly Regeneration** (via GitHub Actions cron job):
```yaml
# .github/workflows/weekly_clustering.yml
schedule:
  - cron: '0 3 * * 0'  # Sunday 3 AM UTC
```

**Manual Regeneration**:
```bash
# Trigger via Railway CLI
railway run --service quimbi-AI-brain \
    python scripts/generate_l1_l2_l3_archetypes.py
```

### Performance Metrics

| Component | Duration | Memory | CPU |
|-----------|----------|--------|-----|
| Feature extraction | 2-3 min | 1 GB | 1 core |
| Clustering (per axis) | 8-10 min | 2 GB | 4 cores |
| Hierarchical refinement | 3-5 min | 1 GB | 2 cores |
| Archetype generation | 1-2 min | 500 MB | 1 core |
| **Total** | **15-20 min** | **2-4 GB** | **4 cores** |

**Note**: Clustering duration scales linearly with number of configured axes.

---

## Use Cases

### 1. Churn Prevention

**Scenario**: Identify at-risk high-value customers

```python
# Query L1 dominant segments
churn_candidates = db.execute("""
    SELECT ca.customer_id, l1.avg_lifetime_value
    FROM platform.customer_archetypes ca
    JOIN platform.dim_archetype_l1 l1
        ON ca.archetype_l1_id = l1.archetype_id
    WHERE l1.dominant_segments->>'loyalty_trajectory' = 'declining_risk'
      AND l1.avg_lifetime_value > 500
""")

# Query L2 fuzzy memberships for nuanced risk assessment
for customer in churn_candidates:
    l2_profile = get_l2_profile(customer.customer_id)
    churn_membership = l2_profile['loyalty_trajectory']['declining_risk']

    if churn_membership > 0.5:
        action = 'personal_call_with_20pct_discount'
        priority = 'HIGH'
```

### 2. Intelligent Ticket Routing

**Scenario**: Route support tickets based on customer complexity

```python
# When ticket created
customer_l1 = get_customer_l1_archetype(ticket.customer_id)

if customer_l1['problem_complexity_profile'] == 'complex_problems':
    queue = 'senior_agent_queue'
elif customer_l1['loyalty_trajectory'] == 'declining_risk':
    queue = 'retention_specialist'
else:
    queue = 'general_support'

assign_ticket(ticket.id, queue)
```

### 3. Personalized Marketing

**Scenario**: Target campaigns by behavioral segment

```python
# Create discount campaign for price-sensitive customers
campaign_targets = db.execute("""
    SELECT ca.customer_id, c.email
    FROM platform.customer_archetypes ca
    JOIN platform.dim_archetype_l1 l1
        ON ca.archetype_l1_id = l1.archetype_id
    JOIN customers c ON ca.customer_id = c.shopify_customer_id::text
    WHERE l1.dominant_segments->>'price_sensitivity' = 'deal_hunters'
      AND l1.dominant_segments->>'purchase_frequency' IN ('weekly_shopper', 'monthly_shopper')
""")

send_campaign(campaign_targets, template='flash_sale_20pct_off')
```

### 4. Proactive Support

**Scenario**: Contact declining customers before they churn

```python
# Daily job to identify declining customers
at_risk = db.execute("""
    SELECT ca.customer_id,
           l2.membership_strengths->'loyalty_trajectory'->>'declining_risk' as churn_score,
           l1.avg_lifetime_value
    FROM platform.customer_archetypes ca
    JOIN platform.dim_archetype_l2 l2 ON ca.archetype_l2_id = l2.archetype_id
    JOIN platform.dim_archetype_l1 l1 ON ca.archetype_l1_id = l1.archetype_id
    WHERE (l2.membership_strengths->'loyalty_trajectory'->>'declining_risk')::float > 0.5
      AND l1.avg_lifetime_value > 500
""")

for customer in at_risk:
    message = "We noticed you haven't ordered recently. How can we help?"
    send_proactive_outreach(customer.customer_id, message)
```

---

## Validation and Quality Assurance

### Clustering Quality Metrics

**Silhouette Score** (measures cluster cohesion):
```python
from sklearn.metrics import silhouette_score

silhouette = silhouette_score(scaled_features, cluster_labels)
# Target: > 0.3 (acceptable), > 0.5 (good), > 0.7 (excellent)
```

**Davies-Bouldin Index** (lower is better):
```python
from sklearn.metrics import davies_bouldin_score

db_index = davies_bouldin_score(scaled_features, cluster_labels)
# Target: < 1.0 (good separation)
```

### Archetype Diversity

Expected distribution:
- **L1**: ~300 archetypes, ~300 customers/archetype
- **L2**: ~50,000 archetypes, ~2 customers/archetype
- **L3**: ~50,000 archetypes, ~2 customers/archetype

If diversity is too low (e.g., <10 L1 archetypes), increase k or adjust min_silhouette threshold.

---

## Related Documentation

- [Backend Configuration](../../quimbi-AI-brain/backend/config/behavioral_axes_config.py) - Axis definitions
- [Segmentation Code](../../quimbi-AI-brain/backend/segmentation/) - Implementation
- [Technical Architecture](../FOR_ENGINEERING/ARCHITECTURE.md) - System overview
- [Database Schema](../FOR_INFRASTRUCTURE/DATABASE_SCHEMA.md) - Archetype tables

---

**Version**: 1.0.0
**Author**: Q 1.0 Data Science Team
**Review Cycle**: Quarterly
**Next Review**: April 2026
