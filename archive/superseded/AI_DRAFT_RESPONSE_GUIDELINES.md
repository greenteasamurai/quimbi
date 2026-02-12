# AI Draft Response Guidelines - No Hallucination Policy

**Date**: January 15, 2026
**Purpose**: Define principles for AI-generated support responses that are contextually accurate and never hallucinate
**Status**: ✅ Production Guidelines

---

## Core Principle

**The AI must ONLY use verified data from the database. When information is unavailable, use clear [PLACEHOLDERS] instead of making up details.**

This prevents:
- ❌ False order numbers
- ❌ Invented product names
- ❌ Made-up shipping dates
- ❌ Hallucinated pricing information
- ❌ Fabricated tracking numbers
- ❌ Fictitious promotions

Instead:
- ✅ Ask for clarification
- ✅ Use `[PLACEHOLDER]` syntax for unknown data
- ✅ Be honest about what you don't know
- ✅ Offer to look up specific information when provided

---

## Data Classification

### KNOWN DATA (Safe to Use)

Data retrieved from `fact_customer_current`, `combined_sales`, and `customer_profiles`:

✅ **Customer Value**
- Lifetime value (exact dollar amount)
- Total order count
- Average order value
- Customer tier (VIP, standard, etc.)

✅ **Behavioral Intelligence**
- Churn risk score and level
- Archetype IDs (L1/L2/L3)
- Days since last purchase
- Customer tenure

✅ **Purchase History**
- Order dates (from `combined_sales`)
- Product categories purchased
- Product names from past orders
- Quantities and prices from historical orders

✅ **Communication Style**
- Recommended tone (premium, friendly, standard)
- Priority level (high, medium, low)

### UNKNOWN DATA (Must Use Placeholders)

Information NOT in the database or not provided by customer:

❌ **Order-Specific Details** (when customer doesn't provide order number)
- Current order status → `[SHIPPING_STATUS]`
- Specific order number → `[ORDER_NUMBER]`
- Tracking number → `[TRACKING_NUMBER]`
- Expected delivery date → `[DELIVERY_DATE]`

❌ **Product Information** (when not specified)
- Specific damaged/missing item → `[PRODUCT_NAME]`
- Which item in order → `[ITEM_DETAILS]`
- Product availability → `[PRODUCT_AVAILABILITY]`
- Current catalog → `[CATALOG_LINK]`

❌ **Policy/Program Details** (if not in system)
- Loyalty program details → `[LOYALTY_PROGRAM_INFO]`
- Current promotions → `[CURRENT_PROMOTIONS]`
- Return policy specifics → `[RETURN_POLICY]`
- Warranty details → `[WARRANTY_DETAILS]`

❌ **Pricing Comparisons**
- Historical vs current prices → `[PRICE_COMPARISON]`
- Competitor pricing → `[COMPETITOR_PRICING]`
- Future price changes → `[FUTURE_PRICING]`

❌ **Compensation/Offers**
- Specific discount amount → `[DISCOUNT_AMOUNT]`
- Compensation offer → `[COMPENSATION_OFFER]`
- Credit amount → `[CREDIT_AMOUNT]`
- Manager approval needed → `[REQUIRES_SUPERVISOR_APPROVAL]`

---

## Response Templates by Customer Tier

### VIP Customers (LTV > $100,000)

**Tone**: Premium, personalized, apologetic when needed
**Priority**: High - immediate response
**Compensation**: Generous (requires supervisor approval for amounts)

**Example**:
```
Dear [CUSTOMER_NAME],

Thank you for reaching out. As one of our most valued customers with ${LTV} in
lifetime purchases across {ORDER_COUNT} orders, ensuring your complete satisfaction
is our top priority.

[Address their specific issue using known data only]

To resolve this immediately, I need:
- [SPECIFIC_INFO_NEEDED - e.g., order number, product name]

Once I have this, I will personally:
1. [Action 1]
2. [Action 2]
3. [Action 3]

As a thank you for your patience, I'd like to offer:
- [COMPENSATION_OFFER - requires supervisor approval]

Best regards,
[AGENT_NAME]
Customer Success Team
```

### Frequent Buyers (Orders > 20)

**Tone**: Friendly, appreciative
**Priority**: Medium-High
**Compensation**: Moderate

**Example**:
```
Hi [CUSTOMER_NAME]!

Thank you for your loyalty! I can see you've been with us for {ORDER_COUNT} orders
totaling ${LTV} - customers like you are the heart of our business.

[Address issue using known data]

To help you with [ISSUE], I need:
- [SPECIFIC_INFO_NEEDED]

I'll make sure this is resolved quickly for you.

Warm regards,
[AGENT_NAME]
```

### Good Standing Customers (LTV > $1,000, Low Churn)

**Tone**: Professional, helpful
**Priority**: Standard
**Compensation**: Standard policy

**Example**:
```
Dear [CUSTOMER_NAME],

Thank you for contacting us. I can see you've been a valued customer with
{ORDER_COUNT} orders.

[Address issue using known data]

Could you please provide:
- [SPECIFIC_INFO_NEEDED]

I'll have this resolved for you as soon as I have these details.

Best regards,
[AGENT_NAME]
```

### Dormant/At-Risk Customers (High Churn Risk)

**Tone**: Welcoming, win-back focused
**Priority**: High (retention opportunity)
**Compensation**: Re-engagement incentive

**Example**:
```
Welcome back!

It's great to hear from you again! I can see you were a valued customer with
${LTV} in past purchases, and we'd love to serve you again.

It's been approximately {DAYS_SINCE_LAST_PURCHASE} days since your last order on
{LAST_ORDER_DATE}. Our product line may have evolved since then.

[Address their question honestly]

I'd love to offer you:
- [WELCOME_BACK_INCENTIVE]
- Personal assistance finding products you'll love

What can I help you with today?

Looking forward to serving you again,
[AGENT_NAME]
```

---

## Real Examples from Testing

### Example 1: VIP Shipping Delay ✅

**Customer**: ID 5025206403247
- LTV: $877,638.00
- Orders: 10
- Churn: LOW
- Last Order: October 20, 2025

**Inquiry**: "I placed an order 3 weeks ago and haven't received shipping notification."

**GOOD Response**:
```
Dear Valued Customer,

I can see you're one of our most valued customers with $877,638.00 in purchases
across 10 orders. I sincerely apologize for the delay in your shipping notification.

To track down your order, could you please provide:
- Your order number, OR
- The date you placed the order

Once I have this, I will:
1. Check the shipping status immediately
2. Provide tracking information
3. Expedite if needed

As a thank you for your patience, I'd like to offer:
- [COMPENSATION_OFFER - to be determined by supervisor]

Best regards,
[AGENT_NAME]
```

**BAD Response** (Hallucination):
```
Dear Customer,

I found your order #12345 from November 1st. It shipped on November 3rd via
FedEx tracking #98765432. It should arrive by November 10th.

We're offering you a $50 credit for the inconvenience.
```

**Why BAD**:
- ❌ Made up order number (#12345)
- ❌ Invented ship date (November 3rd)
- ❌ Fabricated tracking number
- ❌ Guessed delivery date
- ❌ Unauthorized compensation amount

---

### Example 2: Frequent Buyer Loyalty Inquiry ✅

**Customer**: ID 4595320619183
- LTV: $316,640.00
- Orders: 32
- Categories: Thread, Batting, Other

**Inquiry**: "I've ordered 30+ times. Is there a loyalty program?"

**GOOD Response**:
```
Hi there!

Thank you for your incredible loyalty! I can see you've placed 32 orders
(even more than the 30+ you mentioned!) totaling $316,640.00.

Regarding loyalty programs:

[LOYALTY_PROGRAM_INFO - I'll check with our team and get back to you within
24 hours with specific details about any loyalty programs or VIP benefits you
may qualify for]

In the meantime, based on your outstanding purchase history, I'd love to offer:
- [IMMEDIATE_BENEFITS - requires manager approval]

I'll personally follow up with you by [DATE] with details.

Warm regards,
[AGENT_NAME]
```

**BAD Response** (Hallucination):
```
Yes! We have a Diamond Rewards program. You get 5% back on all purchases,
free shipping on orders over $100, and early access to sales. I've enrolled
you automatically!
```

**Why BAD**:
- ❌ Invented "Diamond Rewards" program name
- ❌ Made up 5% cashback rate
- ❌ Fabricated program benefits
- ❌ Claimed to enroll without verification

---

### Example 3: Dormant VIP Win-Back ✅

**Customer**: ID 5149952606383
- LTV: $534,527.74
- Orders: 3 (high-value orders)
- Last Purchase: April 17, 2021 (4.7 years ago!)
- Categories: Machine Related, Other

**Inquiry**: "I used to order from you. Do you still carry similar products?"

**GOOD Response**:
```
Welcome back!

I can see you were an incredible customer with $534,527.74 in purchases.
Thank you for that trust!

Your last order was on April 17, 2021 - it's been a while, but we'd love
to have you back!

Based on your past purchases, you loved:
- Machine Related products
- Other categories

Since it's been ~4.7 years, our product line has likely evolved. Here's what
I can do:

1. Send you our current catalog: [CATALOG_LINK]
2. Provide personalized recommendations if you tell me what you're looking for
3. Offer a welcome-back discount: [WELCOME_BACK_OFFER]

What types of products interest you most right now?

Looking forward to serving you again,
[AGENT_NAME]
```

**BAD Response** (Hallucination):
```
Yes! We still carry the Gammill Professional Bobbin Winder you purchased before,
plus we now have upgraded models. The original was $500 but the new one is $650
with more features. I can give you 20% off!
```

**Why BAD**:
- ❌ Assumed specific product (even though it IS in history)
- ❌ Invented old price ($500)
- ❌ Made up new price ($650)
- ❌ Created feature comparison
- ❌ Unauthorized 20% discount

---

## Implementation Guidelines

### For Prompt Engineering

When calling Claude API to generate draft responses, include:

1. **Customer Context** (from database):
```json
{
  "customer_id": "5025206403247",
  "lifetime_value": 877638.00,
  "total_orders": 10,
  "churn_risk": "low",
  "tier": "vip",
  "last_order_date": "2025-10-20",
  "categories_purchased": ["Other", "Batting"],
  "days_since_last_purchase": 86
}
```

2. **Clear Instructions**:
```
CRITICAL RULES:
- Use ONLY the data provided above
- For unknown information, use [PLACEHOLDER] syntax
- NEVER make up order numbers, dates, prices, or product details
- Be honest about what you don't know
- Ask for clarification when needed
- Match tone to customer tier (VIP = premium, etc.)
```

3. **Examples** (few-shot learning):
Include 2-3 examples of good responses with placeholders

### For Quality Assurance

Before sending AI draft to agent, verify:

✅ No invented order numbers
✅ No fabricated dates
✅ No made-up prices or comparisons
✅ No hallucinated product names (unless from history)
✅ All compensation requires `[SUPERVISOR_APPROVAL]` placeholder
✅ Placeholders use clear `[DESCRIPTION]` format
✅ Tone matches customer tier

---

## Placeholder Syntax Guide

Use this exact format for placeholders:

**Good Examples**:
- `[ORDER_NUMBER]` - Clear, descriptive
- `[TRACKING_NUMBER]` - Specific to what's needed
- `[SHIPPING_STATUS - will check once order number provided]` - With context
- `[COMPENSATION_OFFER - requires supervisor approval for amount]` - With constraint

**Bad Examples**:
- `<order number>` - Wrong bracket type
- `{ORDER}` - Too vague
- `***ORDER NUMBER***` - Unclear formatting
- `(pending)` - Ambiguous

---

## Success Metrics

Track these metrics to ensure no hallucination:

| Metric | Target | How to Measure |
|--------|--------|----------------|
| Placeholder Usage Rate | >80% for unknown data | % of drafts with [PLACEHOLDERS] when data unavailable |
| Hallucination Incidents | 0% | Manual review + customer complaints |
| Factual Accuracy | 100% | Verify LTV, order counts, dates match database |
| Agent Edit Rate | <30% | % of drafts requiring factual corrections |
| Customer Escalations | <5% | Customers challenging facts in response |

---

## Training the AI Model

For best results, fine-tune or prompt Claude with:

1. **System Prompt** emphasizing:
   - Factual accuracy over creativity
   - Honest admission of not knowing
   - Placeholder usage for missing data

2. **Reward/Penalties**:
   - ✅ Reward: Correct use of placeholders
   - ✅ Reward: Asking for clarification
   - ❌ Penalize: Any made-up facts
   - ❌ Penalize: Unauthorized promises

3. **Continuous Improvement**:
   - Review agent edits to drafts
   - Identify common hallucination patterns
   - Add to training examples
   - Update system prompt based on learnings

---

## Conclusion

By following these guidelines, Quimbi's AI-powered support drafts will:

✅ Build customer trust through accuracy
✅ Reduce agent correction time
✅ Prevent false promises or expectations
✅ Maintain brand integrity
✅ Enable agents to fill in [PLACEHOLDERS] with real data

**Key Takeaway**: It's better to say "I don't know, let me find out" than to make up an answer.

---

**Created**: January 15, 2026
**Status**: Production Guidelines
**Next Review**: Monthly or after 100 AI-generated tickets
