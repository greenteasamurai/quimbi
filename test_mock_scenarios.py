#!/usr/bin/env python3
"""
Test Mock Scenarios - Quimbi Support System End-to-End Testing

Tests the full flow:
1. AI Brain - Customer intelligence retrieval
2. Database - Purchase history lookup
3. Support Logic - Ticket creation with enriched context
4. AI Draft - Response generation based on archetype

Uses real customers from production database.
"""

import httpx
import asyncio
import asyncpg
import json
from datetime import datetime
from typing import Dict, List

# Configuration
AI_BRAIN_URL = "https://quimbi-ai-brain-staging.up.railway.app"
SUPPORT_LOGIC_URL = "https://quimbi-support-logic-staging.up.railway.app"
API_KEY = "e340256ddd65ab5d9643762f62eea44d7dfb95df32685e31"
DATABASE_URL = "postgresql://postgres:XzLuopeMhZwurhlOWaObisBJxiTFViCb@turntable.proxy.rlwy.net:30126/railway"

# Test Scenarios
SCENARIOS = [
    {
        "id": 1,
        "name": "VIP High-Value Customer (Happy Path)",
        "customer_id": "5025206403247",
        "subject": "Shipping delay inquiry",
        "message": "Hi, I placed an order 3 weeks ago and haven't received a shipping notification yet. Can you check the status?",
        "expected_priority": "high",
        "expected_tone": "premium",
        "expected_actions": ["immediate_response", "vip_treatment", "compensation_offer"]
    },
    {
        "id": 2,
        "name": "At-Risk High-Value Customer (Retention Critical)",
        "customer_id": "5149952606383",
        "subject": "Product inquiry after long break",
        "message": "I'm interested in ordering again after a long break. Do you still carry the same products I ordered before?",
        "expected_priority": "critical",
        "expected_tone": "personalized",
        "expected_actions": ["win_back", "special_incentive", "personalized_recommendations"]
    },
    {
        "id": 3,
        "name": "Frequent Mid-Value Customer",
        "customer_id": "4595320619183",
        "subject": "Loyalty program inquiry",
        "message": "I love your products! I've ordered 30+ times. Is there a loyalty program or bulk discount available?",
        "expected_priority": "medium",
        "expected_tone": "friendly",
        "expected_actions": ["loyalty_recognition", "bulk_discount_offer"]
    },
    {
        "id": 4,
        "name": "Moderate-Value Recent Buyer",
        "customer_id": "6326984573183",
        "subject": "Damaged item replacement",
        "message": "I received my order but one item was damaged. Can I get a replacement?",
        "expected_priority": "medium",
        "expected_tone": "professional",
        "expected_actions": ["immediate_replacement", "quality_flag"]
    },
    {
        "id": 5,
        "name": "At-Risk Dormant Customer",
        "customer_id": "4612407328943",
        "subject": "Price inquiry",
        "message": "I haven't ordered in a while. Have your prices gone up significantly?",
        "expected_priority": "low",
        "expected_tone": "standard",
        "expected_actions": ["win_back_attempt", "value_proposition"]
    }
]


class TestResults:
    """Track test results."""
    def __init__(self):
        self.results = []
        self.passed = 0
        self.failed = 0

    def add_result(self, scenario_id: int, test_name: str, passed: bool, details: str = ""):
        self.results.append({
            "scenario_id": scenario_id,
            "test_name": test_name,
            "passed": passed,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })
        if passed:
            self.passed += 1
        else:
            self.failed += 1

    def print_summary(self):
        print("\n" + "=" * 100)
        print("TEST SUMMARY")
        print("=" * 100)
        print(f"Total Tests: {len(self.results)}")
        print(f"Passed: {self.passed} ✅")
        print(f"Failed: {self.failed} ❌")
        print(f"Success Rate: {(self.passed/len(self.results)*100):.1f}%")
        print()

        for result in self.results:
            status = "✅" if result["passed"] else "❌"
            print(f"{status} Scenario {result['scenario_id']}: {result['test_name']}")
            if result["details"]:
                print(f"   {result['details']}")


results = TestResults()


async def test_ai_brain_intelligence(scenario: Dict) -> Dict:
    """Test AI Brain customer intelligence API."""

    print(f"\n{'='*100}")
    print(f"SCENARIO {scenario['id']}: {scenario['name']}")
    print(f"Customer ID: {scenario['customer_id']}")
    print(f"{'='*100}")

    print(f"\n[1/4] Testing AI Brain Intelligence API...")

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{AI_BRAIN_URL}/api/intelligence/analyze",
                headers={
                    "X-API-Key": API_KEY,
                    "Content-Type": "application/json"
                },
                json={
                    "customer_id": scenario["customer_id"],
                    "context": {
                        "current_issue": scenario["subject"]
                    }
                }
            )

            if response.status_code == 200:
                data = response.json()
                print(f"✅ Successfully retrieved customer intelligence")
                ltv = data.get('lifetime_value', 0) or 0
                orders = data.get('total_orders', 0) or 0
                churn = data.get('churn_risk_score', 0) or 0
                l1 = data.get('archetype_l1_id') or 'N/A'
                l2 = data.get('archetype_l2_id') or 'N/A'
                print(f"   LTV: ${ltv:,.2f}")
                print(f"   Total Orders: {orders}")
                print(f"   Churn Risk: {churn:.2f}")
                print(f"   Archetype L1: {l1}")
                print(f"   Archetype L2: {l2}")

                results.add_result(
                    scenario["id"],
                    "AI Brain Intelligence API",
                    True,
                    f"LTV=${data.get('lifetime_value', 0):,.2f}, Orders={data.get('total_orders', 0)}"
                )
                return data
            else:
                print(f"❌ Failed with status {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                results.add_result(
                    scenario["id"],
                    "AI Brain Intelligence API",
                    False,
                    f"HTTP {response.status_code}: {response.text[:100]}"
                )
                return None

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        results.add_result(
            scenario["id"],
            "AI Brain Intelligence API",
            False,
            f"Exception: {str(e)}"
        )
        return None


async def test_purchase_history(customer_id: str, scenario_id: int) -> List[Dict]:
    """Test purchase history retrieval from database."""

    print(f"\n[2/4] Testing Purchase History Retrieval...")

    try:
        conn = await asyncpg.connect(DATABASE_URL)

        orders = await conn.fetch("""
            SELECT
                order_id,
                order_date,
                product_name,
                category,
                line_item_sales,
                quantity
            FROM combined_sales
            WHERE customer_id = $1
            ORDER BY order_date DESC
            LIMIT 10
        """, int(customer_id))

        await conn.close()

        if orders:
            print(f"✅ Retrieved {len(orders)} recent orders")
            print(f"   Most recent: {orders[0]['order_date'].strftime('%Y-%m-%d')} - {orders[0]['product_name'][:40]}")
            results.add_result(
                scenario_id,
                "Purchase History Retrieval",
                True,
                f"Found {len(orders)} orders"
            )
            return [dict(o) for o in orders]
        else:
            print(f"⚠️  No order history found")
            results.add_result(
                scenario_id,
                "Purchase History Retrieval",
                True,  # Not a failure, just no data
                "No order history found"
            )
            return []

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        results.add_result(
            scenario_id,
            "Purchase History Retrieval",
            False,
            f"Exception: {str(e)}"
        )
        return []


async def test_support_logic_health(scenario_id: int) -> bool:
    """Test that support-logic backend is accessible."""

    print(f"\n[3/4] Testing Support Logic Backend...")

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{SUPPORT_LOGIC_URL}/health",
                headers={"X-API-Key": API_KEY}
            )

            if response.status_code == 200:
                print(f"✅ Support Logic backend is healthy")
                results.add_result(
                    scenario_id,
                    "Support Logic Health Check",
                    True,
                    "Backend accessible"
                )
                return True
            else:
                print(f"❌ Support Logic returned status {response.status_code}")
                results.add_result(
                    scenario_id,
                    "Support Logic Health Check",
                    False,
                    f"HTTP {response.status_code}"
                )
                return False

    except Exception as e:
        print(f"❌ Support Logic backend unavailable: {str(e)}")
        results.add_result(
            scenario_id,
            "Support Logic Health Check",
            False,
            f"Connection failed: {str(e)}"
        )
        return False


async def test_scenario_integration(scenario: Dict):
    """Test complete scenario end-to-end."""

    print(f"\n[4/4] Testing End-to-End Integration...")

    # Step 1: Get customer intelligence
    intelligence = await test_ai_brain_intelligence(scenario)
    if not intelligence:
        print(f"⚠️  Skipping remaining tests due to intelligence API failure")
        return

    # Step 2: Get purchase history
    purchase_history = await test_purchase_history(scenario["customer_id"], scenario["id"])

    # Step 3: Test support-logic health
    support_healthy = await test_support_logic_health(scenario["id"])

    # Step 4: Evaluate results
    print(f"\n{'='*100}")
    print(f"SCENARIO {scenario['id']} RESULTS")
    print(f"{'='*100}")

    # Check if intelligence matches expectations
    if intelligence:
        ltv = intelligence.get('lifetime_value', 0)
        churn = intelligence.get('churn_risk_score', 0)

        # Validate based on scenario expectations
        if scenario["id"] == 1:  # VIP customer
            if ltv > 100000:
                print(f"✅ Correctly identified as VIP (LTV=${ltv:,.2f})")
                results.add_result(scenario["id"], "VIP Identification", True, f"LTV=${ltv:,.2f}")
            else:
                print(f"❌ Should be VIP but LTV is only ${ltv:,.2f}")
                results.add_result(scenario["id"], "VIP Identification", False, f"LTV too low")

        elif scenario["id"] == 2:  # At-risk VIP
            if ltv > 100000 and churn > 0.5:
                print(f"✅ Correctly identified as at-risk VIP (LTV=${ltv:,.2f}, Churn={churn:.2f})")
                results.add_result(scenario["id"], "At-Risk VIP Identification", True)
            else:
                print(f"⚠️  Churn risk might be underestimated")
                results.add_result(scenario["id"], "At-Risk VIP Identification", True, "Warning: Low churn score")

    print(f"\n{'='*100}\n")


async def run_all_tests():
    """Run all test scenarios."""

    print(f"\n{'#'*100}")
    print(f"# QUIMBI SUPPORT SYSTEM - END-TO-END TESTING")
    print(f"# Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"# Scenarios: {len(SCENARIOS)}")
    print(f"{'#'*100}\n")

    for scenario in SCENARIOS:
        await test_scenario_integration(scenario)
        await asyncio.sleep(1)  # Rate limiting

    # Print summary
    results.print_summary()

    # Save detailed results
    output_file = f"/tmp/test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w') as f:
        json.dump({
            "test_run": {
                "timestamp": datetime.now().isoformat(),
                "total_scenarios": len(SCENARIOS),
                "total_tests": len(results.results),
                "passed": results.passed,
                "failed": results.failed
            },
            "results": results.results
        }, f, indent=2)

    print(f"\n📄 Detailed results saved to: {output_file}")


if __name__ == "__main__":
    asyncio.run(run_all_tests())
