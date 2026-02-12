# Gorgias Customer ID Mapping Status

## Current Situation

### Problem
The 10 Gorgias tickets imported contain customer emails that **do not exist** in the Shopify/ecommerce database. This means no customer intelligence (LTV, orders, churn risk) can be loaded for these customers.

### Why This Happens
1. **Gorgias customers** = People who contacted support
2. **Shopify customers** = People who made purchases
3. **Not all support contacts are paying customers** (and vice versa)

### Imported Tickets - Email Resolution Status

| Ticket ID | Customer Email | Status | Reason |
|-----------|---------------|---------|--------|
| 250184409 | donotreply@amazon.com | ✗ No mapping | Amazon notification email |
| 250179385 | mrsjulieruch@gmail.com | ✗ No mapping | Not in Shopify data |
| 250177874 | us1-67cf1339f0@inbound.mailchimpapp.net | ✗ No mapping | Mailchimp email |
| 250174464 | None | ✗ No email | Chat customer #920809287 |
| 250173277 | no-reply@a1.rechargemail.com | ✗ No mapping | Recharge notification |
| 250173053 | notify@ringcentral.com | ✗ No mapping | RingCentral voicemail |
| 250170835 | bdomoe@att.net | ✗ No mapping | Not in Shopify data |
| 250167291 | amymseibert@gmail.com | ✗ No mapping | Not in Shopify data |
| 250163788 | notify@ringcentral.com | ✗ No mapping | RingCentral voicemail |
| 250160287 | no-reply@rechargeapps.com | ✗ No mapping | Recharge notification |

### Database Schema Analysis

**Email is NOT stored in these tables:**
- `public.combined_sales` - Only has `customer_id` (Shopify numeric ID)
- `public.fact_customer_current` - Only has `customer_id` (Shopify numeric ID)

**Email IS stored in:**
- `public.customer_alias` - Mapping table with `email` + `ecommerce_customer_id`
  - Currently only has 6 demo records with `@example.com` emails
- `platform.customer_profiles` - May have email (needs investigation)
- Original Shopify source data (if it exists in the database)

## Current Resolution Strategy

### What Works
1. `customer_alias` table lookup by email → Shopify customer ID ✓
2. Shopify customer ID → Intelligence from `fact_customer_current` ✓

### What Doesn't Work
- **Real Gorgias customer emails are not in `customer_alias` table**
- No automated way to resolve Gorgias emails to Shopify IDs yet

## Solutions

### Option 1: Manual Mapping (Current State)
- Manually add Gorgias customer emails to `customer_alias` table
- Only works for customers who have both:
  1. Contacted support (Gorgias)
  2. Made purchases (Shopify)

### Option 2: Shopify Customer Data Import
- Import full Shopify customer database including emails
- Create automated mapping: email → Shopify ID → Intelligence
- Requires access to Shopify customer export or API

### Option 3: Accept "Unknown" Customers
- Some support contacts will never have intelligence (not customers yet)
- Display gracefully: "New contact - no purchase history"
- Still allow support operations without intelligence

### Option 4: Enrich customer_alias from Shopify API
- Query Shopify API by email when Gorgias ticket arrives
- If customer exists in Shopify, add mapping to `customer_alias`
- Future tickets from that email will have intelligence

## Recommended Path Forward

1. **Immediate** (Option 3):
   - Accept that some tickets won't have customer intelligence
   - Update frontend to show "New Contact" instead of "Unknown"
   - Support operations work normally

2. **Short-term** (Option 4):
   - Add Shopify API integration to support-logic
   - When Gorgias webhook arrives, query Shopify by email
   - Auto-populate `customer_alias` table for future lookups

3. **Long-term** (Option 2):
   - Import full Shopify customer database
   - Build comprehensive email → Shopify ID mapping
   - Enables instant intelligence on first contact

## Current Codebase Status

### Files Modified
- `/quimbi-support-logic/import_gorgias_tickets.py` - ✓ Enhanced with email resolution
- `/quimbi-support-logic/app/services/customer_resolver.py` - ✓ Added `resolve_by_email()`

### What Works Now
- Import script attempts email resolution via `customer_alias`
- Falls back to Gorgias ID if no mapping found
- Gracefully handles missing intelligence

### Next Steps
1. Decide on solution approach (Option 3 vs 4 vs 2)
2. If Option 4: Add Shopify API customer lookup endpoint
3. If Option 2: Import Shopify customer data to database
4. Update frontend to handle "no intelligence" state gracefully
