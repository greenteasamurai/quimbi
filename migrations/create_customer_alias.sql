-- Migration: Create customer_alias table to link support and e-commerce customer IDs
-- Database: turntable.proxy.rlwy.net:30126
-- Date: 2026-01-08

-- Create customer_alias mapping table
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

-- Add comment for documentation
COMMENT ON TABLE customer_alias IS
'Maps support system customer IDs (cust_XXXX from Gorgias) to e-commerce customer IDs (numeric Shopify IDs). Required for AI Brain to access customer behavioral intelligence.';

-- Create update trigger
CREATE OR REPLACE FUNCTION update_customer_alias_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER customer_alias_update_timestamp
BEFORE UPDATE ON customer_alias
FOR EACH ROW
EXECUTE FUNCTION update_customer_alias_timestamp();

-- Insert placeholder mappings for the 6 support customers
-- NOTE: ecommerce_customer_id values are PLACEHOLDERS and MUST be replaced with actual Shopify IDs

INSERT INTO customer_alias (support_customer_id, email, ecommerce_customer_id, notes)
VALUES
    ('cust_3535104cbde4', 'emily.chen@example.com', 0, 'PLACEHOLDER - Need actual Shopify customer ID'),
    ('cust_35cedea6d07b', 'john.doe@example.com', 0, 'PLACEHOLDER - Need actual Shopify customer ID'),
    ('cust_9167fc4632aa', 'mike.brown@example.com', 0, 'PLACEHOLDER - Need actual Shopify customer ID'),
    ('cust_bbec3243a4f1', 'sarah.wilson@example.com', 0, 'PLACEHOLDER - Need actual Shopify customer ID'),
    ('cust_a50692dfbdc2', 'david.kim@example.com', 0, 'PLACEHOLDER - Need actual Shopify customer ID'),
    ('cust_9246d6ef3665', 'lisa.martinez@example.com', 0, 'PLACEHOLDER - Need actual Shopify customer ID')
ON CONFLICT (support_customer_id) DO NOTHING;

-- Verification query
SELECT
    ca.support_customer_id,
    c.name,
    ca.email,
    ca.ecommerce_customer_id,
    CASE
        WHEN ca.ecommerce_customer_id = 0 THEN '❌ PLACEHOLDER'
        ELSE '✅ MAPPED'
    END as status,
    ca.notes
FROM customer_alias ca
JOIN customers c ON c.id = ca.support_customer_id
ORDER BY c.lifetime_value DESC;

-- Expected output:
-- support_customer_id | name          | email                      | ecommerce_customer_id | status          | notes
-- -------------------|---------      |----------------------------|-----------------------|-----------------|-------
-- cust_a50692dfbdc2  | David Kim     | david.kim@example.com      | 0                     | ❌ PLACEHOLDER  | PLACEHOLDER...
-- cust_3535104cbde4  | Emily Chen    | emily.chen@example.com     | 0                     | ❌ PLACEHOLDER  | PLACEHOLDER...
-- ...