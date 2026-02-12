-- Gaming Demo Data - Minimal (1 player per archetype)
-- Created: 2026-01-29
-- Purpose: Demo-only data with 8 sample players for gaming archetypes

-- ============================================================================
-- CLEANUP: Remove existing gaming demo data
-- ============================================================================

DELETE FROM platform.dim_archetype_l1 WHERE store_id IN ('assassins_creed', 'nba2k');

-- ============================================================================
-- ASSASSIN'S CREED ARCHETYPES (8 axes) - 1 player each
-- ============================================================================

-- Archetype 1: "The Completionist Explorer"
INSERT INTO platform.dim_archetype_l1 (
    archetype_id,
    store_id,
    dominant_segments,
    description,
    behavioral_traits,
    member_count,
    population_percentage,
    avg_lifetime_value,
    avg_order_frequency
) VALUES (
    'arch_ac_completionist',
    'assassins_creed',
    '{
        "play_frequency": "weekly_marathoner",
        "session_duration": "long_sessions",
        "completion_drive": "perfectionist",
        "exploration_style": "thorough_explorer",
        "combat_approach": "balanced_tactician",
        "build_experimentation": "min_maxer",
        "dlc_engagement": "day_one_buyer",
        "content_consumption": "everything_collector"
    }'::jsonb,
    'High-engagement players who seek 100% completion across all content. They explore every corner of the map, test all builds to find optimal combinations, and purchase DLC immediately for additional content.',
    ARRAY[
        'play_frequency:weekly_marathoner',
        'session_duration:long_sessions',
        'completion_drive:perfectionist',
        'exploration_style:thorough_explorer',
        'combat_approach:balanced_tactician',
        'build_experimentation:min_maxer',
        'dlc_engagement:day_one_buyer',
        'content_consumption:everything_collector'
    ],
    1,
    12.5,
    189.99,
    2.3
);

-- Archetype 2: "The Stealth Purist"
INSERT INTO platform.dim_archetype_l1 (
    archetype_id,
    store_id,
    dominant_segments,
    description,
    behavioral_traits,
    member_count,
    population_percentage,
    avg_lifetime_value,
    avg_order_frequency
) VALUES (
    'arch_ac_stealth_purist',
    'assassins_creed',
    '{
        "play_frequency": "regular_player",
        "session_duration": "medium_sessions",
        "completion_drive": "story_focused",
        "exploration_style": "minimal_explorer",
        "combat_approach": "stealth_specialist",
        "build_experimentation": "single_archetype_loyal",
        "dlc_engagement": "selective_buyer",
        "content_consumption": "main_story_prioritizer"
    }'::jsonb,
    'Dedicated players who prioritize stealth gameplay and narrative completion. They find one playstyle that works and stick with it, focusing on main story missions with selective DLC purchases.',
    ARRAY[
        'play_frequency:regular_player',
        'session_duration:medium_sessions',
        'completion_drive:story_focused',
        'exploration_style:minimal_explorer',
        'combat_approach:stealth_specialist',
        'build_experimentation:single_archetype_loyal',
        'dlc_engagement:selective_buyer',
        'content_consumption:main_story_prioritizer'
    ],
    1,
    12.5,
    89.99,
    1.4
);

-- Archetype 3: "The Casual Tourist"
INSERT INTO platform.dim_archetype_l1 (
    archetype_id,
    store_id,
    dominant_segments,
    description,
    behavioral_traits,
    member_count,
    population_percentage,
    avg_lifetime_value,
    avg_order_frequency
) VALUES (
    'arch_ac_casual_tourist',
    'assassins_creed',
    '{
        "play_frequency": "weekend_player",
        "session_duration": "short_bursts",
        "completion_drive": "low_completion",
        "exploration_style": "sightseeing_wanderer",
        "combat_approach": "combat_avoider",
        "build_experimentation": "default_user",
        "dlc_engagement": "non_purchaser",
        "content_consumption": "side_quest_enthusiast"
    }'::jsonb,
    'Casual players who enjoy exploring the game world at their own pace without pressure to complete everything. They avoid combat when possible and rarely purchase additional content.',
    ARRAY[
        'play_frequency:weekend_player',
        'session_duration:short_bursts',
        'completion_drive:low_completion',
        'exploration_style:sightseeing_wanderer',
        'combat_approach:combat_avoider',
        'build_experimentation:default_user',
        'dlc_engagement:non_purchaser',
        'content_consumption:side_quest_enthusiast'
    ],
    1,
    12.5,
    59.99,
    1.0
);

-- Archetype 4: "The Build Theorycruncher"
INSERT INTO platform.dim_archetype_l1 (
    archetype_id,
    store_id,
    dominant_segments,
    description,
    behavioral_traits,
    member_count,
    population_percentage,
    avg_lifetime_value,
    avg_order_frequency
) VALUES (
    'arch_ac_build_crafter',
    'assassins_creed',
    '{
        "play_frequency": "daily_grinder",
        "session_duration": "medium_sessions",
        "completion_drive": "moderate_completion",
        "exploration_style": "goal_oriented",
        "combat_approach": "experimental_hybrid",
        "build_experimentation": "constant_respeccer",
        "dlc_engagement": "build_diversity_buyer",
        "content_consumption": "combat_challenge_seeker"
    }'::jsonb,
    'Experimental players who constantly test new character builds and weapon combinations. They purchase DLC primarily for new gameplay mechanics and frequently reset skills to try new strategies.',
    ARRAY[
        'play_frequency:daily_grinder',
        'session_duration:medium_sessions',
        'completion_drive:moderate_completion',
        'exploration_style:goal_oriented',
        'combat_approach:experimental_hybrid',
        'build_experimentation:constant_respeccer',
        'dlc_engagement:build_diversity_buyer',
        'content_consumption:combat_challenge_seeker'
    ],
    1,
    12.5,
    149.99,
    2.1
);

-- ============================================================================
-- NBA2K ARCHETYPES (12 axes) - 1 player each
-- ============================================================================

-- Archetype 1: "The Competitive Whale"
INSERT INTO platform.dim_archetype_l1 (
    archetype_id,
    store_id,
    dominant_segments,
    description,
    behavioral_traits,
    member_count,
    population_percentage,
    avg_lifetime_value,
    avg_order_frequency
) VALUES (
    'arch_nba2k_comp_whale',
    'nba2k',
    '{
        "play_frequency": "daily_grinder",
        "primary_game_mode": "myteam_ranked",
        "online_vs_offline": "competitive_online_only",
        "vc_spending_level": "heavy_spender",
        "competitive_vs_casual_motivation": "win_obsessed",
        "social_play_motivation": "solo_ranked_climber",
        "collection_intent": "meta_advantage_seeker",
        "vc_spending_motivation": "competitive_edge",
        "skill_progression_priority": "advanced_practice_regiment",
        "team_building_philosophy": "meta_chaser",
        "event_engagement_driver": "fomo_driven",
        "time_investment_style": "efficient_grinder"
    }'::jsonb,
    'Elite competitive players driven by winning and ranking. They spend heavily on VC to maintain competitive advantage, only collecting meta cards that help them win. FOMO-driven event participation and solo grinding to maximize rank.',
    ARRAY[
        'play_frequency:daily_grinder',
        'primary_game_mode:myteam_ranked',
        'online_vs_offline:competitive_online_only',
        'vc_spending_level:heavy_spender',
        'competitive_vs_casual_motivation:win_obsessed',
        'social_play_motivation:solo_ranked_climber',
        'collection_intent:meta_advantage_seeker',
        'vc_spending_motivation:competitive_edge',
        'skill_progression_priority:advanced_practice_regiment',
        'team_building_philosophy:meta_chaser',
        'event_engagement_driver:fomo_driven',
        'time_investment_style:efficient_grinder'
    ],
    1,
    25.0,
    2847.50,
    18.7
);

-- Archetype 2: "The Dream Team Collector"
INSERT INTO platform.dim_archetype_l1 (
    archetype_id,
    store_id,
    dominant_segments,
    description,
    behavioral_traits,
    member_count,
    population_percentage,
    avg_lifetime_value,
    avg_order_frequency
) VALUES (
    'arch_nba2k_collector',
    'nba2k',
    '{
        "play_frequency": "daily_player",
        "primary_game_mode": "myteam_casual",
        "online_vs_offline": "mixed_play",
        "vc_spending_level": "moderate_spender",
        "competitive_vs_casual_motivation": "fun_over_wins",
        "social_play_motivation": "community_engaged",
        "collection_intent": "specific_player_fanatic",
        "vc_spending_motivation": "dream_team_fantasy",
        "skill_progression_priority": "casual_improvement",
        "team_building_philosophy": "theme_team_builder",
        "event_engagement_driver": "content_enjoyment",
        "time_investment_style": "immersive_player"
    }'::jsonb,
    'Passionate collectors building dream teams around favorite players (MJ, Kobe, LeBron). They spend moderately to collect specific cards, build theme teams (all-time Lakers, 90s Bulls), and engage with community to share collections. Fun-focused over competitive ranking.',
    ARRAY[
        'play_frequency:daily_player',
        'primary_game_mode:myteam_casual',
        'online_vs_offline:mixed_play',
        'vc_spending_level:moderate_spender',
        'competitive_vs_casual_motivation:fun_over_wins',
        'social_play_motivation:community_engaged',
        'collection_intent:specific_player_fanatic',
        'vc_spending_motivation:dream_team_fantasy',
        'skill_progression_priority:casual_improvement',
        'team_building_philosophy:theme_team_builder',
        'event_engagement_driver:content_enjoyment',
        'time_investment_style:immersive_player'
    ],
    1,
    25.0,
    487.25,
    8.3
);

-- Archetype 3: "The Couch Co-op Social"
INSERT INTO platform.dim_archetype_l1 (
    archetype_id,
    store_id,
    dominant_segments,
    description,
    behavioral_traits,
    member_count,
    population_percentage,
    avg_lifetime_value,
    avg_order_frequency
) VALUES (
    'arch_nba2k_couch_coop',
    'nba2k',
    '{
        "play_frequency": "weekend_sessions",
        "primary_game_mode": "play_now_multiplayer",
        "online_vs_offline": "local_multiplayer_only",
        "vc_spending_level": "minimal_spender",
        "competitive_vs_casual_motivation": "social_fun_seeker",
        "social_play_motivation": "couch_coop_enthusiast",
        "collection_intent": "non_collector",
        "vc_spending_motivation": "non_spender",
        "skill_progression_priority": "plateau_player",
        "team_building_philosophy": "non_participant",
        "event_engagement_driver": "event_unaware",
        "time_investment_style": "session_based"
    }'::jsonb,
    'Social players who only engage with the game during friend hangouts. They play local multiplayer couch co-op, rarely spend on VC since it provides no advantage in local play, and are generally unaware of online events or MyTeam mode.',
    ARRAY[
        'play_frequency:weekend_sessions',
        'primary_game_mode:play_now_multiplayer',
        'online_vs_offline:local_multiplayer_only',
        'vc_spending_level:minimal_spender',
        'competitive_vs_casual_motivation:social_fun_seeker',
        'social_play_motivation:couch_coop_enthusiast',
        'collection_intent:non_collector',
        'vc_spending_motivation:non_spender',
        'skill_progression_priority:plateau_player',
        'team_building_philosophy:non_participant',
        'event_engagement_driver:event_unaware',
        'time_investment_style:session_based'
    ],
    1,
    25.0,
    59.99,
    1.0
);

-- Archetype 4: "The MyCareer Roleplayer"
INSERT INTO platform.dim_archetype_l1 (
    archetype_id,
    store_id,
    dominant_segments,
    description,
    behavioral_traits,
    member_count,
    population_percentage,
    avg_lifetime_value,
    avg_order_frequency
) VALUES (
    'arch_nba2k_mycareer',
    'nba2k',
    '{
        "play_frequency": "daily_player",
        "primary_game_mode": "mycareer_story",
        "online_vs_offline": "park_casual",
        "vc_spending_level": "moderate_spender",
        "competitive_vs_casual_motivation": "narrative_immersion",
        "social_play_motivation": "friend_group_regular",
        "collection_intent": "character_identity",
        "vc_spending_motivation": "character_expression",
        "skill_progression_priority": "natural_progression",
        "team_building_philosophy": "minimal_myteam",
        "event_engagement_driver": "mycareer_events_only",
        "time_investment_style": "immersive_player"
    }'::jsonb,
    'Narrative-focused players who engage deeply with MyCareer story mode. They spend on VC for character customization (tattoos, animations, appearance) rather than competitive advantage. Run Park with friends casually and watch all cutscenes.',
    ARRAY[
        'play_frequency:daily_player',
        'primary_game_mode:mycareer_story',
        'online_vs_offline:park_casual',
        'vc_spending_level:moderate_spender',
        'competitive_vs_casual_motivation:narrative_immersion',
        'social_play_motivation:friend_group_regular',
        'collection_intent:character_identity',
        'vc_spending_motivation:character_expression',
        'skill_progression_priority:natural_progression',
        'team_building_philosophy:minimal_myteam',
        'event_engagement_driver:mycareer_events_only',
        'time_investment_style:immersive_player'
    ],
    1,
    25.0,
    287.50,
    5.2
);

-- ============================================================================
-- FAKE PLAYER PROFILES (1 per archetype)
-- ============================================================================

-- Note: Using combined_sales table for demo player data
-- In production, these would be in a customers table

-- AC Player 1: Completionist
INSERT INTO combined_sales (order_id, customer_id, order_date, total_price, product_category, store_id)
VALUES ('ac_demo_001', 'player_ac_completionist', NOW() - INTERVAL '30 days', 189.99, 'Ultimate Edition + Season Pass', 'assassins_creed');

-- AC Player 2: Stealth Purist
INSERT INTO combined_sales (order_id, customer_id, order_date, total_price, product_category, store_id)
VALUES ('ac_demo_002', 'player_ac_stealth', NOW() - INTERVAL '45 days', 89.99, 'Standard Edition + Story DLC', 'assassins_creed');

-- AC Player 3: Casual Tourist
INSERT INTO combined_sales (order_id, customer_id, order_date, total_price, product_category, store_id)
VALUES ('ac_demo_003', 'player_ac_casual', NOW() - INTERVAL '90 days', 59.99, 'Standard Edition', 'assassins_creed');

-- AC Player 4: Build Theorycruncher
INSERT INTO combined_sales (order_id, customer_id, order_date, total_price, product_category, store_id)
VALUES ('ac_demo_004', 'player_ac_builder', NOW() - INTERVAL '15 days', 149.99, 'Deluxe Edition + Build Packs', 'assassins_creed');

-- NBA2K Player 1: Competitive Whale
INSERT INTO combined_sales (order_id, customer_id, order_date, total_price, product_category, store_id)
VALUES ('nba2k_demo_001', 'player_nba2k_whale', NOW() - INTERVAL '7 days', 2847.50, 'Legend Edition + VC Bundles', 'nba2k');

-- NBA2K Player 2: Dream Team Collector
INSERT INTO combined_sales (order_id, customer_id, order_date, total_price, product_category, store_id)
VALUES ('nba2k_demo_002', 'player_nba2k_collector', NOW() - INTERVAL '20 days', 487.25, 'Standard Edition + Card Packs', 'nba2k');

-- NBA2K Player 3: Couch Co-op Social
INSERT INTO combined_sales (order_id, customer_id, order_date, total_price, product_category, store_id)
VALUES ('nba2k_demo_003', 'player_nba2k_coop', NOW() - INTERVAL '60 days', 59.99, 'Standard Edition', 'nba2k');

-- NBA2K Player 4: MyCareer Roleplayer
INSERT INTO combined_sales (order_id, customer_id, order_date, total_price, product_category, store_id)
VALUES ('nba2k_demo_004', 'player_nba2k_career', NOW() - INTERVAL '10 days', 287.50, 'Standard Edition + Customization Bundle', 'nba2k');

-- ============================================================================
-- CUSTOMER ARCHETYPE ASSIGNMENTS
-- ============================================================================

-- Note: This table may or may not exist. If it doesn't, skip this section.
-- INSERT INTO platform.customer_archetypes ...

-- ============================================================================
-- SUMMARY
-- ============================================================================

DO $$
BEGIN
    RAISE NOTICE 'Gaming demo data (minimal) inserted successfully!';
    RAISE NOTICE 'Archetypes: 8 total (4 AC + 4 NBA2K)';
    RAISE NOTICE 'Players: 8 total (1 per archetype)';
    RAISE NOTICE 'Each archetype has member_count = 1 for demo purposes';
END $$;
