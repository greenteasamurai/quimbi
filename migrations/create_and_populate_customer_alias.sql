-- Migration: Create customer_alias table and map to REAL Shopify customers
-- Database: turntable.proxy.rlwy.net:30126
-- Date: 2026-01-08
-- Purpose: Enable AI Brain to access real customer behavioral intelligence

-- =============================================================================
-- STEP 1: Create customer_alias table
-- =============================================================================

CREATE TABLE IF NOT EXISTS customer_alias (
    support_customer_id VARCHAR(255) PRIMARY KEY,
    ecommerce_customer_id BIGINT NOT NULL,
    email VARCHAR(255),
    shopify_customer_id BIGINT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Create indexes for fast lookups
CREATE INDEX IF NOT EXISTS idx_customer_alias_ecommerce
ON customer_alias(ecommerce_customer_id);

CREATE INDEX IF NOT EXISTS idx_customer_alias_email
ON customer_alias(email);

-- Add table comment
COMMENT ON TABLE customer_alias IS
'Maps support system customer IDs (cust_XXXX from Gorgias) to e-commerce customer IDs (Shopify numeric IDs). Enables AI Brain to access customer behavioral intelligence from fact_customer_current table.';

-- Create update trigger
CREATE OR REPLACE FUNCTION update_customer_alias_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS customer_alias_update_timestamp ON customer_alias;

CREATE TRIGGER customer_alias_update_timestamp
BEFORE UPDATE ON customer_alias
FOR EACH ROW
EXECUTE FUNCTION update_customer_alias_timestamp();

-- =============================================================================
-- STEP 2: Insert mappings to REAL Shopify customers
-- =============================================================================

-- Emily Chen → High-value customer ($523K LTV, 1,817 orders)
INSERT INTO customer_alias (support_customer_id, ecommerce_customer_id, email, notes)
VALUES (
    'cust_3535104cbde4',
    5971333382399,
    'emily.chen@example.com',
    'Mapped to real Shopify customer - LTV $523,710.49, 1817 orders, Churn Risk 0.60'
)
ON CONFLICT (support_customer_id) DO UPDATE
SET ecommerce_customer_id = EXCLUDED.ecommerce_customer_id,
    notes = EXCLUDED.notes,
    updated_at = NOW();

-- David Kim → Premium customer ($7.8K LTV, 28 orders)
INSERT INTO customer_alias (support_customer_id, ecommerce_customer_id, email, notes)
VALUES (
    'cust_a50692dfbdc2',
    4595324027055,
    'david.kim@example.com',
    'Mapped to real Shopify customer - LTV $7,782.87, 28 orders, Churn Risk 0.30'
)
ON CONFLICT (support_customer_id) DO UPDATE
SET ecommerce_customer_id = EXCLUDED.ecommerce_customer_id,
    notes = EXCLUDED.notes,
    updated_at = NOW();

-- Lisa Martinez → Medium-value customer ($3.1K LTV, 17 orders)
INSERT INTO customer_alias (support_customer_id, ecommerce_customer_id, email, notes)
VALUES (
    'cust_9246d6ef3665',
    4612248928431,
    'lisa.martinez@example.com',
    'Mapped to real Shopify customer - LTV $3,128.47, 17 orders, Churn Risk 0.30'
)
ON CONFLICT (support_customer_id) DO UPDATE
SET ecommerce_customer_id = EXCLUDED.ecommerce_customer_id,
    notes = EXCLUDED.notes,
    updated_at = NOW();

-- John Doe → Medium-low value customer ($2K LTV, 14 orders)
INSERT INTO customer_alias (support_customer_id, ecommerce_customer_id, email, notes)
VALUES (
    'cust_35cedea6d07b',
    4611935305903,
    'john.doe@example.com',
    'Mapped to real Shopify customer - LTV $2,047.19, 14 orders, Churn Risk 0.30'
)
ON CONFLICT (support_customer_id) DO UPDATE
SET ecommerce_customer_id = EXCLUDED.ecommerce_customer_id,
    notes = EXCLUDED.notes,
    updated_at = NOW();

-- Sarah Wilson → Low-value customer ($616 LTV, 6 orders)
INSERT INTO customer_alias (support_customer_id, ecommerce_customer_id, email, notes)
VALUES (
    'cust_bbec3243a4f1',
    6604426182911,
    'sarah.wilson@example.com',
    'Mapped to real Shopify customer - LTV $616.08, 6 orders, Churn Risk 0.30'
)
ON CONFLICT (support_customer_id) DO UPDATE
SET ecommerce_customer_id = EXCLUDED.ecommerce_customer_id,
    notes = EXCLUDED.notes,
    updated_at = NOW();

-- Mike Brown → At-risk customer ($140 LTV, 6 orders)
INSERT INTO customer_alias (support_customer_id, ecommerce_customer_id, email, notes)
VALUES (
    'cust_9167fc4632aa',
    7157587181823,
    'mike.brown@example.com',
    'Mapped to real Shopify customer - LTV $140.28, 6 orders, Churn Risk 0.30'
)
ON CONFLICT (support_customer_id) DO UPDATE
SET ecommerce_customer_id = EXCLUDED.ecommerce_customer_id,
    notes = EXCLUDED.notes,
    updated_at = NOW();

-- =============================================================================
-- STEP 3: Verification queries
-- =============================================================================

-- Show all mappings with customer details
SELECT
    ca.support_customer_id,
    c.name as support_name,
    ca.email,
    ca.ecommerce_customer_id,
    ca.notes,
    ca.created_at
FROM customer_alias ca
JOIN customers c ON c.id = ca.support_customer_id
ORDER BY ca.ecommerce_customer_id DESC;

-- Verify mapping can resolve to fact_customer_current
SELECT
    'Mapping Verification' as check_name,
    COUNT(*) as mapped_count,
    COUNT(DISTINCT ca.ecommerce_customer_id) as unique_shopify_ids,
    COUNT(DISTINCT f.customer_id) as found_in_fact_table
FROM customer_alias ca
LEFT JOIN fact_customer_current f ON f.customer_id = ca.ecommerce_customer_id::text;

-- Show enriched customer data for Emily Chen (example)
SELECT
    ca.support_customer_id,
    c.name as support_name,
    ca.ecommerce_customer_id,
    f.lifetime_value as real_ltv,
    f.total_orders as real_orders,
    f.avg_order_value,
    f.churn_risk_score as real_churn_risk,
    f.archetype_l1_id,
    f.archetype_l2_id,
    f.archetype_l3_id
FROM customer_alias ca
JOIN customers c ON c.id = ca.support_customer_id
LEFT JOIN fact_customer_current f ON f.customer_id = ca.ecommerce_customer_id::text
WHERE ca.support_customer_id = 'cust_3535104cbde4';

-- Expected result for Emily Chen:
-- support_customer_id: cust_3535104cbde4
-- support_name: Emily Chen
-- ecommerce_customer_id: 5971333382399
-- real_ltv: $523,710.49
-- real_orders: 1817
-- archetype info populated
