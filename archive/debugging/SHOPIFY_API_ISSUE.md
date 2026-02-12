# Shopify API Authentication Issue

## Problem
Unable to authenticate with Shopify API to fetch customer emails. Getting 401 Unauthorized errors.

## Credentials Provided
- **API Key**: `4f7685a91bee0883ffdd91f3c6dbef05`
- **Secret**: `ca7bdc1e131d7bc3daac31115dc2ef89`
- **Store**: `lindas-electric-quilters`

## What We Tried
1. ✗ X-Shopify-Access-Token header (for Admin API access tokens)
2. ✗ Basic Auth with API key only
3. ✗ Basic Auth with API key + secret

All resulted in 401 Unauthorized.

## Likely Causes

### 1. Wrong Credential Type
The credentials you provided might be:
- Storefront API credentials (not Admin API)
- Webhook verification credentials
- App credentials (not the access token)

### 2. Missing Permissions
Even with correct credentials, the app/integration needs:
- `read_customers` scope
- Active status
- Proper installation

### 3. Wrong Store Name
The store might not be `lindas-electric-quilters`

## Alternative Solutions

### Option A: Manual CSV Export (FASTEST ✓)
1. Go to Shopify Admin → Customers
2. Click "Export" → Export all customers → CSV
3. We'll create a script to import the CSV into `customer_alias` table

**Pros**: Works immediately, no API setup needed
**Cons**: Manual step, one-time sync

### Option B: Get Correct Admin API Token
1. Shopify Admin → Apps → "Develop apps"
2. Create a new app or use existing
3. Configure "Admin API access scopes" → Enable `read_customers`
4. Install the app
5. Copy the "Admin API access token" (starts with `shpat_`)

**Pros**: Automated, repeatable
**Cons**: Requires Shopify admin access

### Option C: Use Existing Shopify Data in Database
The database already has ALL customer purchase data in `public.combined_sales`. We can:
1. Extract unique customer emails from existing sales data
2. Map them to customer IDs
3. Populate `customer_alias` table

**Pros**: No external API needed, uses existing data
**Cons**: Only includes customers who made purchases (but you said everyone has)

## RECOMMENDED: Option C + Manual Verification

Let me create a script that:
1. Extracts customer emails from `public.combined_sales`
2. Maps them to Shopify customer IDs
3. Populates `customer_alias` table
4. You verify a few examples match

This will work RIGHT NOW without any additional credentials!

## Next Steps

Which option would you like to proceed with?
- **A**: Export customers CSV from Shopify (5 minutes)
- **B**: Get proper Admin API token (10 minutes)
- **C**: Use existing sales data (works now, recommended ✓)
