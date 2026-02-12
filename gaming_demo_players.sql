-- Gaming Demo Player Profiles
-- Created: 2026-01-29
-- Purpose: Create 8 fake players (1 per gaming archetype) for demo

-- ============================================================================
-- FAKE PLAYER PROFILES (using combined_sales table structure)
-- ============================================================================

-- AC Player 1: Completionist (player_id: 9000001)
INSERT INTO combined_sales (
    order_id, customer_id, order_date, created_at,
    product_name, category, quantity, line_item_sales,
    sales_channel, currency
) VALUES (
    9000001, 9000001, NOW() - INTERVAL '30 days', NOW() - INTERVAL '30 days',
    'Assassins Creed Valhalla - Ultimate Edition', 'Gaming - AC', 1, 189.99,
    'Ubisoft Store', 'USD'
);

-- AC Player 2: Stealth Purist (player_id: 9000002)
INSERT INTO combined_sales (
    order_id, customer_id, order_date, created_at,
    product_name, category, quantity, line_item_sales,
    sales_channel, currency
) VALUES (
    9000002, 9000002, NOW() - INTERVAL '45 days', NOW() - INTERVAL '45 days',
    'Assassins Creed Mirage - Standard Edition', 'Gaming - AC', 1, 89.99,
    'Ubisoft Store', 'USD'
);

-- AC Player 3: Casual Tourist (player_id: 9000003)
INSERT INTO combined_sales (
    order_id, customer_id, order_date, created_at,
    product_name, category, quantity, line_item_sales,
    sales_channel, currency
) VALUES (
    9000003, 9000003, NOW() - INTERVAL '90 days', NOW() - INTERVAL '90 days',
    'Assassins Creed Origins - Standard Edition', 'Gaming - AC', 1, 59.99,
    'Ubisoft Store', 'USD'
);

-- AC Player 4: Build Theorycruncher (player_id: 9000004)
INSERT INTO combined_sales (
    order_id, customer_id, order_date, created_at,
    product_name, category, quantity, line_item_sales,
    sales_channel, currency
) VALUES (
    9000004, 9000004, NOW() - INTERVAL '15 days', NOW() - INTERVAL '15 days',
    'Assassins Creed Odyssey - Deluxe Edition + Build Pack', 'Gaming - AC', 1, 149.99,
    'Ubisoft Store', 'USD'
);

-- NBA2K Player 1: Competitive Whale (player_id: 9000005)
INSERT INTO combined_sales (
    order_id, customer_id, order_date, created_at,
    product_name, category, quantity, line_item_sales,
    sales_channel, currency
) VALUES (
    9000005, 9000005, NOW() - INTERVAL '7 days', NOW() - INTERVAL '7 days',
    'NBA 2K25 - Legend Edition + 450,000 VC', 'Gaming - NBA2K', 1, 2847.50,
    '2K Store', 'USD'
);

-- NBA2K Player 2: Dream Team Collector (player_id: 9000006)
INSERT INTO combined_sales (
    order_id, customer_id, order_date, created_at,
    product_name, category, quantity, line_item_sales,
    sales_channel, currency
) VALUES (
    9000006, 9000006, NOW() - INTERVAL '20 days', NOW() - INTERVAL '20 days',
    'NBA 2K25 - Standard + Lakers Theme Pack', 'Gaming - NBA2K', 1, 487.25,
    '2K Store', 'USD'
);

-- NBA2K Player 3: Couch Co-op Social (player_id: 9000007)
INSERT INTO combined_sales (
    order_id, customer_id, order_date, created_at,
    product_name, category, quantity, line_item_sales,
    sales_channel, currency
) VALUES (
    9000007, 9000007, NOW() - INTERVAL '60 days', NOW() - INTERVAL '60 days',
    'NBA 2K25 - Standard Edition', 'Gaming - NBA2K', 1, 59.99,
    '2K Store', 'USD'
);

-- NBA2K Player 4: MyCareer Roleplayer (player_id: 9000008)
INSERT INTO combined_sales (
    order_id, customer_id, order_date, created_at,
    product_name, category, quantity, line_item_sales,
    sales_channel, currency
) VALUES (
    9000008, 9000008, NOW() - INTERVAL '10 days', NOW() - INTERVAL '10 days',
    'NBA 2K25 - Standard + MyPlayer Customization', 'Gaming - NBA2K', 1, 287.50,
    '2K Store', 'USD'
);

-- ============================================================================
-- CUSTOMER ARCHETYPE ASSIGNMENTS (if table exists)
-- ============================================================================

-- Assign each player to their archetype
DO $$
BEGIN
    -- Check if customer_archetypes table exists
    IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_schema = 'platform' AND table_name = 'customer_archetypes') THEN

        DELETE FROM platform.customer_archetypes WHERE customer_id IN (9000001, 9000002, 9000003, 9000004, 9000005, 9000006, 9000007, 9000008);

        INSERT INTO platform.customer_archetypes (customer_id, archetype_l1_id, store_id, assigned_at)
        VALUES
            (9000001, 'arch_ac_completionist', 'assassins_creed', NOW()),
            (9000002, 'arch_ac_stealth_purist', 'assassins_creed', NOW()),
            (9000003, 'arch_ac_casual_tourist', 'assassins_creed', NOW()),
            (9000004, 'arch_ac_build_crafter', 'assassins_creed', NOW()),
            (9000005, 'arch_nba2k_comp_whale', 'nba2k', NOW()),
            (9000006, 'arch_nba2k_collector', 'nba2k', NOW()),
            (9000007, 'arch_nba2k_couch_coop', 'nba2k', NOW()),
            (9000008, 'arch_nba2k_mycareer', 'nba2k', NOW());

        RAISE NOTICE 'Customer archetype assignments created';
    ELSE
        RAISE NOTICE 'Skipping customer_archetypes - table does not exist';
    END IF;
END $$;

-- ============================================================================
-- SUMMARY
-- ============================================================================

DO $$
BEGIN
    RAISE NOTICE 'Gaming demo players inserted successfully!';
    RAISE NOTICE '8 players created (customer_id 9000001-9000008)';
    RAISE NOTICE 'Players can be queried with: SELECT * FROM combined_sales WHERE customer_id BETWEEN 9000001 AND 9000008;';
END $$;
