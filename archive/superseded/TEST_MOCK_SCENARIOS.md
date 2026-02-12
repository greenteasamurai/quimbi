# Quimbi Support Mock Scenarios - Real Customer Testing

**Date**: January 15, 2026
**Purpose**: Test end-to-end functionality with real customer data, archetypes, and Shopify information

---

## Selected Customers for Testing

Based on turntable database, we've selected 5 diverse customers:

### Scenario 1: VIP High-Value Customer (Happy Path)
**Customer ID**: 5025206403247
- **LTV**: $877,638.00 (TOP CUSTOMER!)
- **Total Orders**: 10
- **AOV**: $87,763.80
- **Churn Risk**: 0.20 (LOW - loyal customer)
- **Days Since Last**: 86 days
- **Archetype L1**: arch_L1_660073
- **Archetype L2**: arch_L2_986272

**Scenario**: "Hi, I placed an order 3 weeks ago and haven't received a shipping notification yet. Can you check the status?"

**Expected AI Response**:
- Recognize VIP status and low churn risk
- Prioritize immediate response
- Offer premium shipping or compensation
- Proactive retention effort

---

### Scenario 2: At-Risk High-Value Customer (Retention Critical)
**Customer ID**: 5149952606383
- **LTV**: $534,527.74 (2nd highest!)
- **Total Orders**: 3
- **AOV**: $178,175.91 (VERY high value per order)
- **Churn Risk**: 0.80 (HIGH - hasn't ordered in 4.7 years!)
- **Days Since Last**: 1,733 days (nearly 5 years)
- **Archetype L1**: arch_L1_253170
- **Archetype L2**: arch_L2_497718

**Scenario**: "I'm interested in ordering again after a long break. Do you still carry the same products I ordered before?"

**Expected AI Response**:
- Recognize dormant VIP (high historical value)
- Flag as win-back opportunity
- Offer special incentive to re-engage
- Personalized product recommendations based on past purchases
- Assign to senior support agent

---

### Scenario 3: Frequent Mid-Value Customer (Relationship Builder)
**Customer ID**: 4595320619183
- **LTV**: $316,640.00
- **Total Orders**: 32 (FREQUENT buyer!)
- **AOV**: $9,895.00
- **Churn Risk**: 0.40 (MODERATE)
- **Days Since Last**: 163 days
- **Archetype L1**: arch_L1_660073
- **Archetype L2**: arch_L2_893455

**Scenario**: "I love your products! I've ordered 30+ times. Is there a loyalty program or bulk discount available?"

**Expected AI Response**:
- Recognize frequent buyer status
- Thank for loyalty and long-term relationship
- Offer loyalty program enrollment
- Suggest bulk purchasing options
- Potentially upgrade to VIP tier

---

### Scenario 4: Moderate-Value Recent Buyer (Engagement Opportunity)
**Customer ID**: 6326984573183
- **LTV**: $89,688.56
- **Total Orders**: 4
- **AOV**: $22,422.14
- **Churn Risk**: 0.20 (LOW)
- **Days Since Last**: 78 days
- **Archetype L1**: arch_L1_660073
- **Archetype L2**: (same cluster as VIPs)

**Scenario**: "I received my order but one item was damaged. Can I get a replacement?"

**Expected AI Response**:
- Recognize good customer with low churn risk
- Offer immediate replacement without requiring return
- Apologize for inconvenience
- Offer small credit/discount for future order
- Flag quality issue for product team

---

### Scenario 5: At-Risk Customer (Save or Let Go)
**Customer ID**: 4612407328943
- **LTV**: $51,967.98
- **Total Orders**: 5
- **AOV**: $10,393.60
- **Churn Risk**: 0.80 (HIGH)
- **Days Since Last**: 837 days (over 2 years)
- **Archetype L1**: arch_L1_660073
- **Archetype L2**: (same archetype as VIPs but dormant)

**Scenario**: "I haven't ordered in a while. Have your prices gone up significantly?"

**Expected AI Response**:
- Recognize dormant customer (moderate historical value)
- Win-back attempt but measured (not VIP level)
- Explain value proposition
- Offer modest re-engagement incentive
- Gauge interest level for prioritization

---

## Test Execution Plan

### Phase 1: Test Customer Intelligence API (AI Brain)

Test that AI brain returns archetype and behavioral data:

```bash
curl https://quimbi-ai-brain-staging.up.railway.app/api/intelligence/analyze \
  -H "X-API-Key: e340256ddd65ab5d9643762f62eea44d7dfb95df32685e31" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "5025206403247",
    "context": {
      "current_issue": "shipping_delay"
    }
  }'
```

**Expected Response**:
```json
{
  "customer_id": "5025206403247",
  "lifetime_value": 877638.00,
  "total_orders": 10,
  "avg_order_value": 87763.80,
  "churn_risk_score": 0.20,
  "archetype_l1_id": "arch_L1_660073",
  "archetype_l2_id": "arch_L2_986272",
  "behavioral_traits": { ... },
  "recommendations": {
    "priority": "high",
    "tone": "premium",
    "actions": ["immediate_response", "vip_treatment", "compensation_offer"]
  }
}
```

### Phase 2: Test Shopify Purchase History Retrieval

Query combined_sales for customer purchase history:

```sql
SELECT
    order_id,
    order_date,
    product_name,
    category,
    line_item_sales,
    quantity
FROM combined_sales
WHERE customer_id = 5025206403247
ORDER BY order_date DESC
LIMIT 10;
```

### Phase 3: Test Support-Logic Ticket Creation with Intelligence

Create ticket in support-logic that pulls customer intelligence:

```bash
curl https://quimbi-support-logic-staging.up.railway.app/api/tickets \
  -H "X-API-Key: e340256ddd65ab5d9643762f62eea44d7dfb95df32685e31" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "5025206403247",
    "subject": "Shipping delay inquiry",
    "message": "Hi, I placed an order 3 weeks ago and haven not received a shipping notification yet. Can you check the status?",
    "channel": "email",
    "priority": "normal"
  }'
```

**Expected Behavior**:
1. Support-logic receives ticket
2. Calls AI brain intelligence API with customer_id
3. Retrieves:
   - Archetype data
   - LTV and order history
   - Churn risk
   - Behavioral traits
4. Generates AI-powered draft response considering:
   - VIP status (high LTV)
   - Low churn risk (loyal)
   - Recent order history
   - Premium tone required
5. Returns ticket with enriched context

### Phase 4: Test AI Draft Generation

Test that AI brain generates appropriate response draft:

```bash
curl https://quimbi-ai-brain-staging.up.railway.app/api/ai/draft/{ticket_id} \
  -H "X-API-Key: e340256ddd65ab5d9643762f62eea44d7dfb95df32685e31" \
  -H "Content-Type: application/json"
```

**Expected Draft** (for Scenario 1 - VIP Customer):
```
Dear [Customer],

Thank you for reaching out, and I sincerely apologize for the delay in your shipping notification.

As one of our most valued customers (with a purchase history of over $875,000), ensuring your complete satisfaction is our top priority.

I've personally looked into your order placed [date] and can confirm:
- Order #[number] for [product]
- Current status: [status]
- Expected delivery: [date]

To apologize for this inconvenience, I'd like to:
1. Upgrade your shipping to express at no charge
2. Apply a $[amount] credit to your account for your next purchase

Is there anything else I can help you with today?

Best regards,
[Agent Name]
```

---

## Success Criteria

### Technical Integration
- [ ] AI brain API returns archetype data for all 5 test customers
- [ ] Shopify data (combined_sales) returns purchase history
- [ ] Support-logic successfully calls AI brain for intelligence
- [ ] Customer alias table maps support IDs to e-commerce IDs
- [ ] AI draft generation uses archetype and behavioral data

### Behavioral Accuracy
- [ ] VIP customers (LTV > $100K) get premium treatment
- [ ] High churn risk customers trigger retention efforts
- [ ] Dormant customers get win-back messaging
- [ ] Frequent buyers get loyalty recognition
- [ ] Tone and priority match customer value

### Response Quality
- [ ] Drafts are personalized with customer history
- [ ] Archetype-specific language used
- [ ] Appropriate compensation offered based on LTV
- [ ] Urgency matches churn risk and value
- [ ] Product recommendations based on past purchases

---

## API Endpoints to Test

### AI Brain (quimbi-ai-brain-staging.up.railway.app)
1. `POST /api/intelligence/analyze` - Customer intelligence
2. `POST /api/intelligence/churn` - Churn prediction
3. `POST /api/mcp/query/natural-language` - Natural language queries
4. `GET /api/customers/{id}` - Customer profile

### Support Logic (quimbi-support-logic-staging.up.railway.app)
1. `POST /api/tickets` - Create ticket
2. `GET /api/tickets/{id}` - Get ticket with intelligence
3. `POST /api/tickets/{id}/messages` - Add message
4. `GET /api/customers/{id}` - Customer lookup with intelligence

---

## Expected Test Results by Scenario

| Scenario | Priority | Tone | Compensation | Churn Action | Urgency |
|----------|----------|------|--------------|--------------|---------|
| 1. VIP Happy | High | Premium | $50-100 credit | None (low risk) | Immediate |
| 2. At-Risk VIP | Critical | Personalized | 20% off incentive | Win-back campaign | Urgent |
| 3. Frequent Buyer | Medium | Friendly | Loyalty points | Engagement boost | Standard |
| 4. Recent Good | Medium | Professional | Free shipping | None | Standard |
| 5. Dormant Moderate | Low | Standard | 10% off | Minimal effort | Low |

---

## Files for Testing

1. **Test Script**: `test_mock_scenarios.py` - Automated API testing
2. **Sample Tickets**: JSON files with realistic ticket payloads
3. **Expected Responses**: JSON files with expected AI drafts
4. **Test Results**: CSV with pass/fail for each scenario

---

**Next Steps**: Execute tests and document actual vs. expected results
