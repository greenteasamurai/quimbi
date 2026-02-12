# Emily Chen - Customer Profile (REAL DATA)

**Support Customer ID**: `cust_3535104cbde4`
**E-commerce Customer ID**: `5971333382399`

---

## Quick Stats

| Metric | Value | Insight |
|--------|-------|---------|
| **Lifetime Value** | $486,871.55 | Top 0.1% - VIP Tier |
| **Predicted 12-mo LTV** | $490,086.99 | Stable high value |
| **Total Orders** | 1,817 | Power buyer |
| **Avg Order Value** | $268.00 | Premium purchases |
| **Customer Tenure** | 1,398 days (3.8 years) | Long-term loyal |
| **Days Since Purchase** | 218 days | ⚠️ AT RISK |
| **Churn Risk** | 0.6 (HIGH) | URGENT ACTION NEEDED |

---

## Behavioral DNA

**Archetype**: `arch_880996`

### Dominant Segments

1. **Purchase Value**: PREMIUM
   - Willing to spend on quality
   - High average order value
   - VIP tier customer

2. **Shopping Cadence**: SEASONAL
   - Buys in cycles/seasons
   - Not year-round shopper
   - Plan outreach for season starts

3. **Price Sensitivity**: DEAL HUNTER
   - Responds to value propositions
   - Loves exclusive deals
   - Emphasize savings in messaging

4. **Category Affinity**: MULTI-CATEGORY
   - Diverse product interests
   - Not loyal to single category
   - Offer variety and bundles

5. **Repurchase Behavior**: VARIETY SEEKER
   - Tries new products
   - Not routine rebuyer
   - Highlight new arrivals

6. **Return Behavior**: CAREFUL BUYER
   - Low return rate (keeps purchases)
   - Confident in product selection
   - High product satisfaction

7. **Shopping Maturity**: LONG-TERM
   - Knows the brand well
   - 1,398 days tenure
   - Established relationship

8. **Purchase Frequency**: POWER BUYER
   - 1,817 orders over 3.8 years
   - Frequent purchaser
   - High engagement historically

---

## Communication Guide

### ✅ DO:
- Use efficient, professional tone
- Emphasize **VALUE** and **SAVINGS**
- Offer exclusive deals/early access
- Acknowledge VIP status and tenure
- Be concise and respectful
- Highlight product variety
- Reference seasonal timing

### ❌ DON'T:
- Use overly casual language
- Aggressive sales tactics
- Ignore their VIP status
- Miss opportunity for win-back
- Forget to mention savings/value

### Tone Example:
```
Hi Emily,

As one of our most valued customers for over 3 years, I want to personally
address your request. I've also noticed it's been a little while since your
last order - we have some exclusive seasonal offers I think you'd love.

[Professional, acknowledges tenure, addresses churn, emphasizes value]
```

---

## Current Status: ⚠️ HIGH CHURN RISK

### Issue
- **Last Purchase**: 218 days ago
- **Normal Cadence**: Seasonal shopper
- **Risk Level**: HIGH (0.6)
- **Revenue at Risk**: $490,086 (predicted 12-mo value)

### Recommended Actions (URGENT)

1. **Send Personalized Winback Email** - Priority: HIGH
   - Timing: Within 7 days
   - Expected Impact: 12% churn reduction
   - Predicted Value: $268 (one order)

2. **Offer Early Seasonal Access** - Priority: HIGH
   - Reasoning: Seasonal shopper + power buyer
   - Expected Engagement: +68%
   - Predicted Value: $500-800

3. **Multi-Category Bundle Deal** - Priority: MEDIUM
   - Reasoning: Multi-category + deal hunter
   - Conversion Probability: 75%
   - Predicted Value: $350

4. **Upgrade to VIP Support** - Priority: LOW
   - Cost: $0
   - Retention Impact: +15%

---

## AI Draft Response Example

Given Emily's ticket: *"Love your products! Feature request"*

### Personalized Draft:

```
Hi Emily,

Thank you so much for reaching out - and thank you for your incredible
loyalty over the past 3+ years! As one of our top customers, your
feedback is invaluable to us.

I'd love to hear more about your feature request and will connect you
directly with our product team for a detailed conversation. They'll be
thrilled to hear from someone with as much experience with our products
as you have (1,800+ orders - wow!).

I also wanted to personally let you know that we're launching our new
seasonal collection next week, and I'd love to give you early access
before it goes public. Based on your diverse interests across our
categories, I think you'll find some real gems. Plus, I've added an
exclusive 20% discount code to your account as a thank you for being
such an amazing customer.

Would you like me to send over the preview link? I can also set up a
call with our product team about your feature request this week.

Looking forward to hearing from you!

Best,
[Agent Name]
VIP Customer Success Team

P.S. - Your feature request has been escalated to high priority. We take
feedback from our most valued customers very seriously.
```

### Why This Works:
- ✅ Acknowledges 3+ year tenure
- ✅ VIP recognition ("top customers")
- ✅ Addresses churn (218 days → seasonal preview)
- ✅ Emphasizes VALUE (20% exclusive discount)
- ✅ Multi-category reference ("diverse interests")
- ✅ Professional but warm tone
- ✅ Win-back strategy (early access, discount)
- ✅ Feature request treated seriously (high priority)

**Expected Outcome**: Re-engagement + high probability of purchase

---

## Test API Call

```bash
# Get Emily's full intelligence
curl 'https://ecommerce-backend-staging-a14c.up.railway.app/api/intelligence/analyze' \
  -H 'X-API-Key: e340256ddd65ab5d9643762f62eea44d7dfb95df32685e31' \
  -H 'Content-Type: application/json' \
  -d '{"customer_id": "5971333382399"}' | jq '.'

# Returns:
{
  "customer_id": "5971333382399",
  "lifetime_value": { "current": 486871.55, "tier": "vip" },
  "churn_risk": { "score": 0.6, "risk_level": "high" },
  "archetype": { "id": "arch_880996", "traits": [...] },
  "communication_style": {
    "tone": "efficient_professional",
    "emphasis": ["value", "savings"]
  }
}
```

---

## Summary

Emily Chen is a **VIP customer** worth nearly **$500K** with **1,817 orders** over **3.8 years**. She's a:
- **Premium** value customer who spends freely
- **Seasonal** shopper who buys in cycles
- **Deal hunter** who responds to value
- **Multi-category** buyer with diverse interests
- **Variety seeker** who tries new products
- **Careful buyer** with low returns
- **Long-term loyal** customer

**BUT** she hasn't purchased in **218 days** and has **HIGH churn risk (0.6)**.

**Action Required**: Immediate personalized win-back within 7 days, emphasizing value/savings, offering seasonal preview, and acknowledging her VIP status.

**Revenue at Risk**: $490,086
**Retention ROI**: 327x

**This is the "customer thumbprint" you asked to see!** 🎯
