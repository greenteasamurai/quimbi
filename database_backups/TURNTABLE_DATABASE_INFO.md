# Turntable Production Database Information

**Date**: January 9, 2026
**Database**: turntable.proxy.rlwy.net:30126/railway
**Size**: 1.30 GB (1,304 MB)
**Railway Project**: authentic-comfort

---

## Connection Details

```
Host: turntable.proxy.rlwy.net
Port: 30126
Database: railway
User: postgres
Password: XzLuopeMhZwurhlOWaObisBJxiTFViCb
```

**Connection String**:
```
postgresql://postgres:XzLuopeMhZwurhlOWaObisBJxiTFViCb@turntable.proxy.rlwy.net:30126/railway
```

---

## Database Schemas

| Schema | Tables | Purpose |
|--------|--------|---------|
| **public** | 15 | Support tickets, customers, sales, facts |
| **platform** | 8 | Archetype dimensions, definitions |
| **support_app** | ? | Support application data |
| **shared** | ? | Shared resources |
| **analytics** | ? | Analytics data |
| **knowledge_base** | ? | Knowledge base content |

---

## Key Tables & Sizes

| Schema | Table | Size | Rows | Purpose |
|--------|-------|------|------|---------|
| public | combined_sales | 457 MB | 1,288,058 | E-commerce transactions |
| platform | customer_profiles | 396 MB | ? | Customer behavioral profiles |
| platform | dim_archetype_l3 | 287 MB | 51,612 | Level 3 archetypes (NEW!) |
| platform | dim_archetype_l2 | 98 MB | 49,266 | Level 2 archetypes (NEW!) |
| public | fact_customer_current | 8.2 MB | 27,415 | Customer behavioral data |
| platform | dim_archetype_l1 | 544 KB | 296 | Level 1 archetypes (NEW!) |
| public | tickets | 80 KB | 6 | Support tickets |
| public | messages | 64 KB | 11 | Ticket messages |
| public | customer_alias | 64 KB | 6 | **Support ↔ E-commerce ID mappings** |
| public | customers | 48 KB | 6 | Support customers |

**Total Archetype Definitions**: 101,174 (migrated from switchyard on 2026-01-09)

---

## Critical Data

### 1. Customer Alias Mappings (6 records)
```sql
SELECT * FROM public.customer_alias ORDER BY support_customer_id;
```

| support_customer_id | ecommerce_customer_id | email | notes |
|---------------------|----------------------|-------|-------|
| cust_3535104cbde4 | 5971333382399 | emily.chen@example.com | Real Shopify $486K LTV customer |
| cust_35cedea6d07b | 4611935305903 | john.doe@example.com | Real Shopify customer |
| cust_9167fc4632aa | 7157587181823 | mike.brown@example.com | Real Shopify customer |
| cust_9246d6ef3665 | 4612248928431 | lisa.martinez@example.com | Real Shopify customer |
| cust_a50692dfbdc2 | 4595324027055 | david.kim@example.com | Real Shopify customer |
| cust_bbec3243a4f1 | 6604426182911 | sarah.wilson@example.com | Real Shopify customer |

### 2. Support Customers (6 records)
```sql
SELECT * FROM public.customers ORDER BY lifetime_value DESC;
```

### 3. Support Tickets (6 records)
```sql
SELECT * FROM public.tickets ORDER BY created_at DESC;
```

### 4. E-commerce Data
- 94,686 unique customers in combined_sales
- 27,415 customers with behavioral intelligence in fact_customer_current
- 1,288,058 sales transactions

---

## Backup Strategy

### Railway Automatic Backups

Railway provides automatic daily backups for PostgreSQL databases. Check:
1. Go to Railway dashboard: https://railway.app
2. Navigate to "authentic-comfort" project
3. Click on turntable database service
4. Go to "Backups" tab

**Backups are retained for**:
- Free plan: 7 days
- Pro plan: 30 days
- Team plan: 90 days

### Manual Backup Options

#### Option 1: Railway Dashboard (RECOMMENDED)
1. Go to Railway dashboard
2. Navigate to database service
3. Click "Create Backup" button
4. Download backup file when ready

#### Option 2: pg_dump (Version 17 Required)
```bash
# Requires PostgreSQL 17 client
PGPASSWORD='XzLuopeMhZwurhlOWaObisBJxiTFViCb' pg_dump \
  -h turntable.proxy.rlwy.net \
  -p 30126 \
  -U postgres \
  -d railway \
  -F c \
  -f turntable_backup.dump
```

#### Option 3: Python Script
Use the backup script: `/Users/scottallen/Q_1.0/backup_turntable_python.py`

```bash
python3 /Users/scottallen/Q_1.0/backup_turntable_python.py
```

---

## Restoration Instructions

### From Railway Backup
1. Create new PostgreSQL database in Railway
2. Go to source database → Backups tab
3. Click "Restore" on desired backup
4. Select target database

### From SQL Dump
```bash
# Decompress if needed
gunzip turntable_backup.sql.gz

# Restore
PGPASSWORD='PASSWORD' psql \
  -h HOST \
  -p PORT \
  -U postgres \
  -d railway \
  < turntable_backup.sql
```

---

## Recent Migrations

### January 9, 2026: Archetype Taxonomy Migration
- **Source**: switchyard database
- **Target**: turntable database
- **What**: Migrated complete 101,174-archetype taxonomy
- **Backup**: Created in `platform_backup_20260109_082348` schema
- **Result**: Turntable now has 5.2x more archetypes (101,174 vs 19,457)

**Before**:
- dim_archetype_l1: 142
- dim_archetype_l2: 868
- dim_archetype_l3: 18,447

**After**:
- dim_archetype_l1: 296 ✅
- dim_archetype_l2: 49,266 ✅
- dim_archetype_l3: 51,612 ✅

---

## Important Notes

1. **This is the PRODUCTION database** for the Support Logic system
2. **Customer alias mappings** are critical for AI intelligence integration
3. **Archetype dimension tables** were just migrated and are now complete
4. **fact_customer_current** has archetype IDs from an older taxonomy (not migrated)
5. **AI Brain uses switchyard database**, not this one, for intelligence queries

---

## Dependencies

**Services using this database**:
- Support Logic Backend (quimbi-support-logic-staging.up.railway.app)
- Customer ID resolution service
- Support ticket management

**Does NOT use this database**:
- AI Brain Backend (uses switchyard instead)

---

## Verification Queries

### Check archetype counts
```sql
SELECT 'L1' as level, COUNT(*) FROM platform.dim_archetype_l1
UNION ALL SELECT 'L2', COUNT(*) FROM platform.dim_archetype_l2
UNION ALL SELECT 'L3', COUNT(*) FROM platform.dim_archetype_l3;
-- Should show: L1=296, L2=49,266, L3=51,612
```

### Check customer alias mappings
```sql
SELECT COUNT(*) as mapping_count FROM public.customer_alias;
-- Should show: 6
```

### Check combined_sales customers
```sql
SELECT COUNT(DISTINCT customer_id) as unique_customers FROM public.combined_sales;
-- Should show: 94,686
```

---

## Contact

For Railway database access or backup questions:
- Railway Dashboard: https://railway.app
- Project: authentic-comfort
- Database Service: turntable
