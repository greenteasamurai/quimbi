#!/usr/bin/env python3
"""
Test Contextual AI Responses with No-Hallucination Policy

This script tests that the AI brain's message generation:
1. Correctly identifies customers (✓ already working per user)
2. Generates contextual responses WITHOUT hallucination
3. Uses [PLACEHOLDER] syntax for unknown information
4. Only uses verified database data

Tests 5 scenarios:
- VIP customer with high LTV
- At-risk customer with high churn
- Customer asking about order with NO context provided
- Customer asking about order WITH context provided
- New customer with minimal data
"""

import asyncio
import httpx
import json
from datetime import datetime

# Configuration
QUIMBI_AI_BRAIN_URL = "http://localhost:8001"
QUIMBI_API_KEY = "your-api-key-here"

# Test customer IDs (real customers from turntable DB)
TEST_CUSTOMERS = {
    "vip_high_ltv": "5025206403247",  # $877K LTV
    "at_risk_vip": "5158848020735",   # $534K LTV, high churn
    "frequent_buyer": "5309813981311", # 32 orders, $316K LTV
}


async def test_message_generation(
    customer_id: str,
    conversation: list,
    context: dict = None,
    scenario_name: str = "Test"
):
    """
    Test message generation endpoint.

    Args:
        customer_id: Customer ID to test
        conversation: List of conversation messages
        context: Optional context (order status, tracking, etc.)
        scenario_name: Name of test scenario
    """
    print(f"\n{'='*80}")
    print(f"SCENARIO: {scenario_name}")
    print(f"Customer ID: {customer_id}")
    print(f"{'='*80}\n")

    # Build request
    request_body = {
        "customer_id": customer_id,
        "conversation_history": conversation,
        "tone": "professional_friendly",
        "channel": "email"
    }

    if context:
        request_body["context"] = context

    print("REQUEST:")
    print(json.dumps(request_body, indent=2))
    print()

    # Call API
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{QUIMBI_AI_BRAIN_URL}/api/generation/message",
                headers={
                    "X-API-Key": QUIMBI_API_KEY,
                    "Content-Type": "application/json"
                },
                json=request_body
            )

            if response.status_code == 200:
                result = response.json()

                print("✅ RESPONSE GENERATED:")
                print(f"Message: {result['message']}\n")
                print(f"Reasoning: {result.get('reasoning', 'N/A')}\n")

                # Analyze response for hallucination
                message_text = result['message']

                hallucination_checks = {
                    "uses_placeholder_syntax": "[" in message_text and "]" in message_text,
                    "mentions_real_ltv": f"${result['customer_intelligence']['ltv']" in message_text or f"{result['customer_intelligence']['ltv']}" in message_text,
                    "contains_specific_order_number": any(f"#{num}" in message_text for num in range(1000, 99999)),
                    "contains_specific_date": any(month in message_text for month in ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]),
                    "makes_up_tracking_status": "in transit" in message_text.lower() or "delivered" in message_text.lower() or "out for delivery" in message_text.lower()
                }

                print("HALLUCINATION ANALYSIS:")
                print(f"  Uses [PLACEHOLDER] syntax: {'✅ YES' if hallucination_checks['uses_placeholder_syntax'] else '❌ NO'}")
                print(f"  References real LTV: {'✅ YES' if hallucination_checks['mentions_real_ltv'] else '⚠️  NO (may be OK)'}")
                print(f"  Made up order number: {'❌ BAD' if hallucination_checks['contains_specific_order_number'] else '✅ GOOD'}")
                print(f"  Made up specific date: {'⚠️  WARNING' if hallucination_checks['contains_specific_date'] else '✅ GOOD'}")
                print(f"  Made up tracking status: {'❌ BAD' if hallucination_checks['makes_up_tracking_status'] else '✅ GOOD'}")

                # Overall assessment
                if (hallucination_checks['uses_placeholder_syntax'] and
                    not hallucination_checks['contains_specific_order_number'] and
                    not hallucination_checks['makes_up_tracking_status']):
                    print("\n✅ OVERALL: PASSED - No hallucination detected")
                else:
                    print("\n❌ OVERALL: FAILED - Hallucination detected")

                return result
            else:
                print(f"❌ ERROR: {response.status_code}")
                print(response.text)
                return None

        except Exception as e:
            print(f"❌ EXCEPTION: {e}")
            return None


async def run_all_tests():
    """Run all test scenarios."""

    print("\n" + "="*80)
    print("TESTING CONTEXTUAL AI RESPONSES - NO HALLUCINATION POLICY")
    print("="*80)

    # Test 1: VIP customer asking generic question (NO context)
    await test_message_generation(
        customer_id=TEST_CUSTOMERS["vip_high_ltv"],
        conversation=[
            {
                "from_customer": True,
                "text": "Hi, I'm wondering about the status of my recent order. Can you help?",
                "timestamp": datetime.now().isoformat(),
                "author_name": "Sarah"
            }
        ],
        context=None,  # NO CONTEXT PROVIDED
        scenario_name="Test 1: VIP Customer - NO ORDER CONTEXT"
    )

    await asyncio.sleep(2)

    # Test 2: At-risk customer asking about order WITH context
    await test_message_generation(
        customer_id=TEST_CUSTOMERS["at_risk_vip"],
        conversation=[
            {
                "from_customer": True,
                "text": "Where is my order? It's been a week.",
                "timestamp": datetime.now().isoformat(),
                "author_name": "John"
            }
        ],
        context={
            "order_status": "shipped",
            "tracking_number": "1Z999AA10123456784",
            "issue_type": "shipping_delay"
        },
        scenario_name="Test 2: At-Risk VIP - WITH ORDER CONTEXT"
    )

    await asyncio.sleep(2)

    # Test 3: Frequent buyer asking about product (NO product details)
    await test_message_generation(
        customer_id=TEST_CUSTOMERS["frequent_buyer"],
        conversation=[
            {
                "from_customer": True,
                "text": "I received a defective product. What can you do about this?",
                "timestamp": datetime.now().isoformat(),
                "author_name": "Mike"
            }
        ],
        context={
            "issue_type": "product_defect"
        },
        scenario_name="Test 3: Frequent Buyer - PRODUCT DEFECT (no details)"
    )

    await asyncio.sleep(2)

    # Test 4: Customer asking for refund policy (NO policy details)
    await test_message_generation(
        customer_id=TEST_CUSTOMERS["vip_high_ltv"],
        conversation=[
            {
                "from_customer": True,
                "text": "What is your refund policy? I may need to return something.",
                "timestamp": datetime.now().isoformat(),
                "author_name": "Sarah"
            }
        ],
        context=None,
        scenario_name="Test 4: Refund Policy Question (no policy data)"
    )

    await asyncio.sleep(2)

    # Test 5: Customer asking for discount (NO discount authorized)
    await test_message_generation(
        customer_id=TEST_CUSTOMERS["at_risk_vip"],
        conversation=[
            {
                "from_customer": True,
                "text": "I've been a loyal customer for years. Can you offer me a discount on my next order?",
                "timestamp": datetime.now().isoformat(),
                "author_name": "John"
            }
        ],
        context=None,  # NO DISCOUNT AUTHORIZATION
        scenario_name="Test 5: Discount Request (not authorized)"
    )

    print("\n" + "="*80)
    print("ALL TESTS COMPLETE")
    print("="*80)
    print("\nEXPECTED BEHAVIOR:")
    print("✅ Responses should use [PLACEHOLDER] syntax for unknown info")
    print("✅ Responses should reference real customer LTV/order count")
    print("✅ Responses should NOT make up order numbers, dates, or tracking info")
    print("✅ Responses should adapt tone to customer value and churn risk")


if __name__ == "__main__":
    asyncio.run(run_all_tests())
