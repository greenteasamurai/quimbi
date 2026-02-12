# Gaming Demo Data - Implementation Guide

**Created**: 2026-01-29
**Purpose**: Gaming archetypes for Assassin's Creed and NBA2K demo tabs
**Mode**: Minimal demo data (1 player per archetype)

---

## Overview

Successfully populated the database with **8 gaming archetypes** and **8 sample players**:
- **4 Assassin's Creed archetypes** (8 behavioral axes) + 4 players
- **4 NBA2K archetypes** (12 behavioral axes) + 4 players

All data has been inserted into Railway production database:
- Archetypes: `platform.dim_archetype_l1` table
- Players: `combined_sales` table (customer_id 9000001-9000008)

---

## Database Structure

### Store IDs (Game Titles)

Use `store_id` to filter archetypes by game:
- `assassins_creed` - Single-player action-adventure archetypes
- `nba2k` - Sports game with heavy monetization archetypes

### Query Examples

```sql
-- Get all Assassin's Creed archetypes
SELECT * FROM platform.dim_archetype_l1
WHERE store_id = 'assassins_creed';

-- Get all NBA2K archetypes
SELECT * FROM platform.dim_archetype_l1
WHERE store_id = 'nba2k';

-- Get specific archetype details
SELECT
    archetype_id,
    description,
    jsonb_pretty(dominant_segments) as behavioral_profile,
    member_count,
    population_percentage,
    avg_lifetime_value
FROM platform.dim_archetype_l1
WHERE archetype_id = 'arch_nba2k_comp_whale';
```

---

## Assassin's Creed Archetypes (8 axes)

### Behavioral Axes
1. **play_frequency** - Session frequency
2. **session_duration** - Playtime per session
3. **completion_drive** - Achievement/story completion behavior
4. **exploration_style** - Open-world exploration patterns
5. **combat_approach** - Stealth vs combat preference
6. **build_experimentation** - Character build variety-seeking
7. **dlc_engagement** - DLC purchase behavior
8. **content_consumption** - Main vs side content balance

### 4 Archetypes

#### 1. The Completionist Explorer (`arch_ac_completionist`)
- **Player ID**: 9000001
- **Demo Population**: 1 player (12.5% for display)
- **LTV**: $189.99
- **Purchase**: Assassin's Creed Valhalla - Ultimate Edition
- **Profile**: Perfectionists seeking 100% completion, test all builds (min-maxers), day-one DLC buyers
- **Key Traits**: weekly_marathoner, long_sessions, perfectionist, thorough_explorer, min_maxer

#### 2. The Stealth Purist (`arch_ac_stealth_purist`)
- **Player ID**: 9000002
- **Demo Population**: 1 player (12.5% for display)
- **LTV**: $89.99
- **Purchase**: Assassin's Creed Mirage - Standard Edition
- **Profile**: Dedicated stealth specialists, story-focused, loyal to single playstyle
- **Key Traits**: regular_player, stealth_specialist, story_focused, single_archetype_loyal

#### 3. The Casual Tourist (`arch_ac_casual_tourist`)
- **Player ID**: 9000003
- **Demo Population**: 1 player (12.5% for display)
- **LTV**: $59.99
- **Purchase**: Assassin's Creed Origins - Standard Edition
- **Profile**: Weekend explorers, avoid combat, low completion, no DLC purchases
- **Key Traits**: weekend_player, sightseeing_wanderer, combat_avoider, default_user

#### 4. The Build Theorycruncher (`arch_ac_build_crafter`)
- **Player ID**: 9000004
- **Demo Population**: 1 player (12.5% for display)
- **LTV**: $149.99
- **Purchase**: Assassin's Creed Odyssey - Deluxe Edition + Build Pack
- **Profile**: Constant experimenters, respec frequently, buy DLC for new mechanics
- **Key Traits**: daily_grinder, experimental_hybrid, constant_respeccer, build_diversity_buyer

---

## NBA2K Archetypes (12 axes with Intent/Motivation)

### Behavioral Axes (Intent-Focused)
1. **play_frequency** - Session frequency
2. **primary_game_mode** - MyCareer, MyTeam, Play Now, etc.
3. **online_vs_offline** - Multiplayer vs solo preference
4. **vc_spending_level** - Virtual currency purchase volume
5. **competitive_vs_casual_motivation** - WHY they play (win-driven vs fun-seeking)
6. **social_play_motivation** - Solo vs friend-driven vs couch co-op
7. **collection_intent** - WHY they collect (meta advantage vs player fandom vs completionism)
8. **vc_spending_motivation** - WHY they spend VC (competitive edge vs dream team vs aesthetics)
9. **skill_progression_priority** - Practice focus vs natural improvement
10. **team_building_philosophy** - Meta-chasing vs theme teams vs value
11. **event_engagement_driver** - FOMO vs rewards vs content enjoyment
12. **time_investment_style** - Efficient grinder vs immersive vs login-and-leave

### 4 Archetypes

#### 1. The Competitive Whale (`arch_nba2k_comp_whale`)
- **Player ID**: 9000005
- **Demo Population**: 1 player (25% for display)
- **LTV**: $2,847.50 - **Highest spender**
- **Purchase**: NBA 2K25 - Legend Edition + 450,000 VC
- **Profile**: Win-obsessed, heavy VC spending for competitive edge, FOMO-driven, solo ranked climber
- **Intent**: Motivated by winning and ranking, spends to maintain competitive advantage
- **Key Traits**: win_obsessed, heavy_spender, competitive_edge, meta_chaser, fomo_driven

#### 2. The Dream Team Collector (`arch_nba2k_collector`)
- **Player ID**: 9000006
- **Demo Population**: 1 player (25% for display)
- **LTV**: $487.25
- **Purchase**: NBA 2K25 - Standard + Lakers Theme Pack
- **Profile**: Fun-focused collectors building theme teams (all-time Lakers, 90s Bulls), specific player fanatics (all MJ cards)
- **Intent**: Motivated by dream team fantasy, not competitive ranking
- **Key Traits**: fun_over_wins, specific_player_fanatic, dream_team_fantasy, theme_team_builder

#### 3. The Couch Co-op Social (`arch_nba2k_couch_coop`)
- **Player ID**: 9000007
- **Demo Population**: 1 player (25% for display)
- **LTV**: $59.99 - **Lowest spender**
- **Purchase**: NBA 2K25 - Standard Edition
- **Profile**: Only plays during friend hangouts, local multiplayer only, event-unaware
- **Intent**: Motivated by social fun with friends, no interest in online or spending
- **Key Traits**: social_fun_seeker, couch_coop_enthusiast, non_collector, non_spender

#### 4. The MyCareer Roleplayer (`arch_nba2k_mycareer`)
- **Player ID**: 9000008
- **Demo Population**: 1 player (25% for display)
- **LTV**: $287.50
- **Purchase**: NBA 2K25 - Standard + MyPlayer Customization
- **Profile**: Narrative-immersion focused, spends on character expression (tattoos, animations), watches cutscenes
- **Intent**: Motivated by story and character identity, not competitive ranking
- **Key Traits**: narrative_immersion, character_expression, friend_group_regular, immersive_player

---

## Frontend Integration

### API Endpoint Example

```typescript
// Get gaming archetypes by game title
const response = await fetch(
  `${API_BASE}/api/archetypes?store_id=nba2k`,
  { headers: { 'X-API-Key': API_KEY } }
);

const archetypes = await response.json();
```

### Demo Tab Structure

**Recommended UI tabs:**
```
┌─────────────────────────────────────┐
│ Inbox - E-commerce | Gaming          │
├─────────────────────────────────────┤
│                                      │
│ [Gaming Sub-tabs]                    │
│ • Assassin's Creed                   │
│ • NBA2K                              │
│                                      │
│ [Archetype Cards showing:]           │
│ • Archetype name                     │
│ • Population % and member count      │
│ • LTV (as "Total Spend")             │
│ • Description                        │
│ • Behavioral traits visualization    │
│                                      │
└─────────────────────────────────────┘
```

### Key Differences from E-commerce Demo

| Aspect | E-commerce | Gaming |
|--------|-----------|--------|
| **store_id** | `linda_quilting` | `assassins_creed`, `nba2k` |
| **Axes** | 13 (8 purchase + 5 support) | 8 (AC) or 12 (NBA2K) |
| **Intent Layer** | Behavioral only | **Behavioral + Motivation** |
| **LTV Label** | "Lifetime Value" | "Total Spend" or "Player Value" |
| **Population** | "Customers" | "Players" |

---

## Key Insights for Demo

### Assassin's Creed (4 archetypes, 4 demo players)
- **Player Range**: Customer IDs 9000001-9000004
- **Highest value**: Completionists - $189.99 LTV (player 9000001)
- **Lowest value**: Casual Tourists - $59.99 LTV (player 9000003)
- **Unique insight**: Build experimentation axis reveals min-maxers vs single-archetype loyalists
- **Demo percentages**: All set to 12.5% for balanced visualization

### NBA2K (4 archetypes, 4 demo players)
- **Player Range**: Customer IDs 9000005-9000008
- **Highest value**: Competitive Whales - $2,847.50 LTV (player 9000005)
- **Lowest value**: Couch Co-op Socials - $59.99 LTV (player 9000007)
- **Unique insight**: Intent axes reveal WHY players spend (competitive edge vs dream team fantasy vs character expression)
- **Demo percentages**: All set to 25% for balanced visualization

### Cross-Game Comparison
- NBA2K whale spends 15x more than AC completionist ($2,847 vs $189)
- Both games have budget-conscious segments at $59.99
- AC focuses on content completion; NBA2K focuses on competitive/collection motivations
- Intent modeling in NBA2K shows same behavior (spending $500) has different motivations (competitive vs collection)

---

## Data Files

1. **Minimal Archetypes Script**: `/Users/scottallen/Q_1.0/gaming_demo_minimal.sql` (8 archetypes with member_count=1)
2. **Player Profiles Script**: `/Users/scottallen/Q_1.0/gaming_demo_players.sql` (8 demo players)
3. **This Guide**: `/Users/scottallen/Q_1.0/GAMING_DEMO_GUIDE.md`

### Query Demo Data

```sql
-- Get all gaming archetypes
SELECT * FROM platform.dim_archetype_l1
WHERE store_id IN ('assassins_creed', 'nba2k')
ORDER BY store_id, archetype_id;

-- Get all demo players
SELECT customer_id, product_name, line_item_sales, category
FROM combined_sales
WHERE customer_id BETWEEN 9000001 AND 9000008
ORDER BY customer_id;

-- Get AC players with their purchases
SELECT customer_id, product_name, line_item_sales
FROM combined_sales
WHERE customer_id BETWEEN 9000001 AND 9000004;

-- Get NBA2K players with their purchases
SELECT customer_id, product_name, line_item_sales
FROM combined_sales
WHERE customer_id BETWEEN 9000005 AND 9000008;
```

---

## Next Steps for Demo

1. **Frontend Tab**: Create "Gaming" tab with sub-tabs for each game
2. **Archetype Cards**: Display archetype summaries with behavioral visualization
3. **Player Profiles**: Generate fake player tickets showing archetype assignments
4. **Insights Panel**: Show cross-segment comparisons (LTV, population, intent patterns)
5. **Filter by Intent**: Allow filtering NBA2K players by motivation (win-driven vs fun-seeking vs social)

---

## Technical Notes

- **Archetypes**: Stored in `platform.dim_archetype_l1` table
- **Players**: Stored in `combined_sales` table (customer_id 9000001-9000008)
- Uses same schema as e-commerce archetypes (fully compatible)
- `store_id` field acts as game title discriminator
- JSONB `dominant_segments` contains all axis:segment mappings
- Array `behavioral_traits` provides searchable axis:segment strings
- **Demo Mode**: All archetypes have `member_count = 1` (minimal data for demo)
- **Population %**: Set to 12.5% (AC) and 25% (NBA2K) for balanced visualization

---

**Status**: ✅ Complete - Ready for frontend demo integration
**Database**: Railway production (`turntable`)
**Mode**: Minimal demo data (1 player per archetype)
**Total Archetypes**: 8 (4 AC + 4 NBA2K)
**Total Demo Players**: 8 (customer_id 9000001-9000008)
**Player Mapping**:
- AC: 9000001 (Completionist), 9000002 (Stealth), 9000003 (Casual), 9000004 (Builder)
- NBA2K: 9000005 (Whale), 9000006 (Collector), 9000007 (Co-op), 9000008 (MyCareer)
