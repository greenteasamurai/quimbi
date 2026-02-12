# Testing Strategy

**Last Updated**: 2026-01-29

---

## Table of Contents

1. [Testing Philosophy](#testing-philosophy)
2. [Test Pyramid](#test-pyramid)
3. [Unit Testing](#unit-testing)
4. [Integration Testing](#integration-testing)
5. [End-to-End Testing](#end-to-end-testing)
6. [Test Coverage](#test-coverage)
7. [Performance Testing](#performance-testing)

---

## Testing Philosophy

**Key Principles**:
1. **Fast Feedback**: Unit tests run in < 5 seconds
2. **Reliability**: Tests are deterministic and don't flake
3. **Maintainability**: Tests are easy to understand and update
4. **Coverage**: Critical paths have 90%+ coverage
5. **Automation**: All tests run in CI/CD pipeline

**Testing Goals**:
- Catch bugs before production
- Enable confident refactoring
- Document expected behavior
- Prevent regressions

---

## Test Pyramid

```
        /\
       /  \  E2E Tests (5%)
      /────\  - Full user workflows
     /      \ - API → Database → Response
    /────────\
   /          \ Integration Tests (25%)
  /────────────\ - API endpoints + database
 /              \ - Service interactions
/────────────────\
       Unit Tests (70%)
    - Pure functions
    - Business logic
    - Feature extraction
```

**Distribution**:
- **70% Unit Tests**: Fast, isolated, test single functions
- **25% Integration Tests**: Test component interactions
- **5% E2E Tests**: Test complete user workflows

---

## Unit Testing

### Python (pytest)

**Location**: `tests/unit/`

**Example: Feature Extraction**

```python
# tests/unit/test_feature_extraction.py

import pytest
from backend.segmentation.ecommerce_feature_extraction import EcommerceFeatureExtractor

class TestFeatureExtraction:
    @pytest.fixture
    def extractor(self):
        return EcommerceFeatureExtractor()

    @pytest.fixture
    def sample_orders(self):
        return [
            {
                'order_id': '001',
                'order_date': '2026-01-01',
                'total_price': 100.00
            },
            {
                'order_id': '002',
                'order_date': '2026-01-15',
                'total_price': 150.00
            }
        ]

    def test_purchase_frequency_features(self, extractor, sample_orders):
        """Test purchase frequency feature extraction"""
        features = extractor.extract_purchase_frequency_features(sample_orders)

        assert 'orders_per_month' in features
        assert 'avg_days_between_orders' in features
        assert features['orders_per_month'] > 0

    def test_empty_orders_returns_empty_dict(self, extractor):
        """Test handling of empty order list"""
        features = extractor.extract_purchase_frequency_features([])

        assert features == {}

    def test_single_order_handling(self, extractor):
        """Test edge case: single order"""
        single_order = [{'order_id': '001', 'order_date': '2026-01-01', 'total_price': 100.00}]
        features = extractor.extract_purchase_frequency_features(single_order)

        # Should not error, but may return default values
        assert isinstance(features, dict)
```

**Running Unit Tests**:
```bash
# Run all unit tests
pytest tests/unit/ -v

# Run specific test file
pytest tests/unit/test_feature_extraction.py -v

# Run specific test
pytest tests/unit/test_feature_extraction.py::TestFeatureExtraction::test_purchase_frequency_features -v

# Run with coverage
pytest tests/unit/ --cov=backend/segmentation --cov-report=html
```

### TypeScript (Jest + React Testing Library)

**Location**: `src/**/*.test.tsx`

**Example: Component Testing**

```typescript
// src/components/TicketQueue.test.tsx

import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { TicketQueue } from './TicketQueue';

describe('TicketQueue', () => {
  const mockOnTicketSelect = jest.fn();

  const mockTickets = [
    {
      id: 'T-001',
      subject: 'Order question',
      status: 'open',
      priority: 'normal',
    },
    {
      id: 'T-002',
      subject: 'Shipping issue',
      status: 'open',
      priority: 'high',
    },
  ];

  it('renders ticket list', () => {
    render(
      <TicketQueue
        tickets={mockTickets}
        onTicketSelect={mockOnTicketSelect}
      />
    );

    expect(screen.getByText('Order question')).toBeInTheDocument();
    expect(screen.getByText('Shipping issue')).toBeInTheDocument();
  });

  it('calls onTicketSelect when ticket clicked', async () => {
    render(
      <TicketQueue
        tickets={mockTickets}
        onTicketSelect={mockOnTicketSelect}
      />
    );

    const firstTicket = screen.getByText('Order question');
    await userEvent.click(firstTicket);

    expect(mockOnTicketSelect).toHaveBeenCalledWith('T-001');
  });

  it('highlights high priority tickets', () => {
    render(
      <TicketQueue
        tickets={mockTickets}
        onTicketSelect={mockOnTicketSelect}
      />
    );

    const highPriorityTicket = screen.getByText('Shipping issue');
    expect(highPriorityTicket.closest('.ticket-row')).toHaveClass('priority-high');
  });
});
```

**Running Frontend Tests**:
```bash
# Run all tests
npm test

# Run in watch mode
npm test -- --watch

# Run with coverage
npm test -- --coverage
```

---

## Integration Testing

### API Endpoint Testing (Python)

**Location**: `tests/integration/`

**Example: Customer Profile API**

```python
# tests/integration/test_api_endpoints.py

import pytest
from httpx import AsyncClient
from backend.main import app

@pytest.fixture
async def client():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

@pytest.mark.asyncio
async def test_get_customer_profile(client, test_database):
    """Test GET /api/v1/customer/{id}/profile endpoint"""

    # Setup: Insert test customer in database
    customer_id = await test_database.insert_customer({
        'customer_id': 'C-TEST-001',
        'email': 'test@example.com'
    })

    # Act: Call API
    response = await client.get(f"/api/v1/customer/{customer_id}/profile")

    # Assert: Check response
    assert response.status_code == 200
    data = response.json()
    assert data['customer_id'] == customer_id
    assert 'dominant_segments' in data
    assert 'fuzzy_memberships' in data

@pytest.mark.asyncio
async def test_customer_not_found_returns_404(client):
    """Test 404 for non-existent customer"""

    response = await client.get("/api/v1/customer/NONEXISTENT/profile")

    assert response.status_code == 404
    data = response.json()
    assert data['error']['code'] == 'CUSTOMER_NOT_FOUND'
```

**Database Fixtures**:
```python
# tests/conftest.py

import pytest
import asyncpg
from typing import AsyncGenerator

@pytest.fixture
async def test_database() -> AsyncGenerator:
    """Create test database connection"""

    pool = await asyncpg.create_pool(
        dsn="postgresql://localhost:5432/quimbi_test"
    )

    # Setup: Clean database
    async with pool.acquire() as conn:
        await conn.execute("TRUNCATE TABLE customers, tickets, agents CASCADE")

    yield pool

    # Teardown: Clean up
    async with pool.acquire() as conn:
        await conn.execute("TRUNCATE TABLE customers, tickets, agents CASCADE")

    await pool.close()
```

### Service Integration Testing

**Example: Ticket Assignment Logic**

```python
# tests/integration/test_ticket_assignment.py

import pytest
from backend.services.assignment_service import AssignmentService

@pytest.mark.asyncio
async def test_auto_assign_ticket_to_available_agent(test_database):
    """Test automatic ticket assignment"""

    # Setup: Create agent and ticket
    agent_id = await test_database.create_agent({
        'email': 'agent@example.com',
        'status': 'online',
        'specializations': ['technical']
    })

    ticket_id = await test_database.create_ticket({
        'subject': 'Technical issue',
        'category': 'technical'
    })

    # Act: Auto-assign
    service = AssignmentService(test_database)
    assignment = await service.auto_assign_ticket(ticket_id)

    # Assert
    assert assignment is not None
    assert assignment['agent_id'] == agent_id
    assert assignment['reason'] == 'auto'
```

---

## End-to-End Testing

### Full Workflow Testing (Playwright)

**Location**: `tests/e2e/`

**Example: Ticket Creation Flow**

```typescript
// tests/e2e/ticket-creation.spec.ts

import { test, expect } from '@playwright/test';

test.describe('Ticket Creation Flow', () => {
  test('agent can create ticket from customer email', async ({ page }) => {
    // Login as agent
    await page.goto('http://localhost:3000/login');
    await page.fill('[name="email"]', 'agent@example.com');
    await page.fill('[name="password"]', 'password123');
    await page.click('button[type="submit"]');

    // Navigate to ticket creation
    await page.click('text=New Ticket');

    // Fill ticket form
    await page.fill('[name="customer_email"]', 'customer@example.com');
    await page.fill('[name="subject"]', 'Test ticket');
    await page.fill('[name="description"]', 'This is a test ticket');
    await page.selectOption('[name="priority"]', 'normal');

    // Submit
    await page.click('button:has-text("Create Ticket")');

    // Verify success
    await expect(page.locator('.success-message')).toBeVisible();
    await expect(page).toHaveURL(/\/tickets\/T-\d+/);
  });

  test('customer intelligence loads when viewing ticket', async ({ page }) => {
    // ... navigate to existing ticket ...

    // Wait for AI insights to load
    await expect(page.locator('[data-testid="customer-dna"]')).toBeVisible();
    await expect(page.locator('[data-testid="churn-risk"]')).toContainText('%');
  });
});
```

**Running E2E Tests**:
```bash
# Run all E2E tests
npx playwright test

# Run in headed mode (see browser)
npx playwright test --headed

# Run specific test file
npx playwright test tests/e2e/ticket-creation.spec.ts
```

---

## Test Coverage

### Coverage Targets

| Component | Target | Critical Paths |
|-----------|--------|----------------|
| Feature Extraction | 90% | 95% |
| Clustering Engine | 85% | 90% |
| API Endpoints | 80% | 95% |
| Business Logic | 85% | 90% |
| UI Components | 70% | N/A |

### Measuring Coverage (Python)

```bash
# Run tests with coverage
pytest --cov=backend --cov-report=html tests/

# View report
open htmlcov/index.html

# Check coverage threshold
pytest --cov=backend --cov-fail-under=80 tests/
```

### Measuring Coverage (TypeScript)

```bash
# Run tests with coverage
npm test -- --coverage

# View detailed report
open coverage/lcov-report/index.html
```

### Coverage Reports in CI

```yaml
# .github/workflows/test.yml

- name: Run tests with coverage
  run: pytest --cov=backend --cov-report=xml tests/

- name: Upload coverage to Codecov
  uses: codecov/codecov-action@v3
  with:
    file: ./coverage.xml
    fail_ci_if_error: true
```

---

## Performance Testing

### Load Testing (Locust)

**Location**: `tests/performance/`

**Example: API Load Test**

```python
# tests/performance/locustfile.py

from locust import HttpUser, task, between

class AIBrainUser(HttpUser):
    wait_time = between(1, 3)  # Wait 1-3s between requests

    @task(3)  # Weight: 3x more likely than other tasks
    def get_customer_profile(self):
        """Test GET /api/v1/customer/{id}/profile endpoint"""
        customer_id = f"C-{self.environment.runner.stats.num_requests % 10000}"
        self.client.get(
            f"/api/v1/customer/{customer_id}/profile",
            headers={"X-API-Key": self.api_key}
        )

    @task(1)
    def get_segments(self):
        """Test GET /api/v1/segments endpoint"""
        self.client.get("/api/v1/segments")

    def on_start(self):
        """Called when user starts"""
        self.api_key = "test_api_key"
```

**Running Load Tests**:
```bash
# Run load test
locust -f tests/performance/locustfile.py --host=https://api.example.com

# Headless mode (for CI)
locust -f tests/performance/locustfile.py \
    --host=https://api.example.com \
    --users=100 \
    --spawn-rate=10 \
    --run-time=5m \
    --headless
```

### Performance Benchmarks

**Clustering Performance**:
```python
# tests/performance/test_clustering_benchmark.py

import pytest
import time
from backend.segmentation import EcommerceClusteringEngine

def test_clustering_performance(benchmark):
    """Benchmark clustering performance"""

    engine = EcommerceClusteringEngine()
    customers = load_test_customers(n=1000)

    def run_clustering():
        return engine.cluster_customers(customers)

    result = benchmark(run_clustering)

    # Assert performance targets
    assert benchmark.stats['mean'] < 2.0  # < 2 seconds mean
    assert benchmark.stats['max'] < 5.0   # < 5 seconds max
```

**Database Query Performance**:
```python
# tests/performance/test_query_benchmark.py

@pytest.mark.asyncio
async def test_customer_lookup_performance(test_database):
    """Benchmark customer profile query"""

    customer_id = "C-TEST-001"

    start = time.time()
    for _ in range(100):
        await test_database.get_customer_profile(customer_id)
    duration = time.time() - start

    avg_time = duration / 100
    assert avg_time < 0.1  # < 100ms per query
```

---

## Test Data Management

### Fixtures and Factories

```python
# tests/factories.py

import factory
from datetime import datetime, timedelta

class CustomerFactory(factory.Factory):
    class Meta:
        model = dict

    customer_id = factory.Sequence(lambda n: f"C-TEST-{n:06d}")
    email = factory.LazyAttribute(lambda o: f"{o.customer_id}@example.com")
    name = factory.Faker('name')
    created_at = factory.LazyFunction(lambda: datetime.now() - timedelta(days=30))

class OrderFactory(factory.Factory):
    class Meta:
        model = dict

    order_id = factory.Sequence(lambda n: f"ORD-{n:06d}")
    customer_id = factory.SubFactory(CustomerFactory, customer_id=True)
    order_date = factory.Faker('date_time_this_year')
    total_price = factory.Faker('pydecimal', left_digits=3, right_digits=2, positive=True)

# Usage in tests
customer = CustomerFactory()
orders = OrderFactory.create_batch(5, customer_id=customer['customer_id'])
```

### Test Database Seeding

```python
# tests/seed.py

async def seed_test_database(db):
    """Seed database with test data"""

    # Create agents
    agents = [
        CustomerFactory(email='agent1@example.com', role='agent'),
        CustomerFactory(email='agent2@example.com', role='supervisor')
    ]
    await db.bulk_insert('agents', agents)

    # Create customers
    customers = CustomerFactory.create_batch(100)
    await db.bulk_insert('customers', customers)

    # Create tickets
    tickets = [
        TicketFactory(customer_id=customers[i % 100]['customer_id'])
        for i in range(50)
    ]
    await db.bulk_insert('tickets', tickets)
```

---

## Continuous Integration

### GitHub Actions Workflow

```yaml
# .github/workflows/test.yml

name: Tests

on: [push, pull_request]

jobs:
  unit-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run unit tests
        run: pytest tests/unit/ -v --cov=backend

  integration-tests:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
      - name: Run integration tests
        run: pytest tests/integration/ -v
        env:
          DATABASE_URL: postgresql://postgres:postgres@localhost/test

  e2e-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
      - name: Install Playwright
        run: npx playwright install --with-deps
      - name: Run E2E tests
        run: npx playwright test
```

---

## Best Practices

### Test Naming

```python
# ✅ Good: Descriptive, explains what and why
def test_customer_with_high_churn_risk_flagged_for_retention():
    pass

def test_api_returns_404_when_customer_not_found():
    pass

# ❌ Bad: Vague, doesn't explain intent
def test_customer():
    pass

def test_api():
    pass
```

### Test Isolation

```python
# ✅ Good: Each test independent
def test_create_ticket():
    ticket = create_ticket()  # Fresh data
    assert ticket.status == 'open'

def test_assign_ticket():
    ticket = create_ticket()  # Different instance
    assign_ticket(ticket.id, agent_id)
    assert ticket.assigned_to == agent_id

# ❌ Bad: Tests depend on each other
created_ticket = None

def test_create_ticket():
    global created_ticket
    created_ticket = create_ticket()

def test_assign_ticket():
    # Depends on test_create_ticket running first
    assign_ticket(created_ticket.id, agent_id)
```

### Mocking External Dependencies

```python
# ✅ Good: Mock external API calls
@pytest.mark.asyncio
@patch('backend.integrations.anthropic_client.AsyncAnthropic')
async def test_generate_ai_response(mock_anthropic):
    mock_anthropic.messages.create.return_value = {
        'content': [{'text': 'AI response'}]
    }

    response = await generate_response(customer_message)
    assert response == 'AI response'

# ❌ Bad: Makes real API calls in tests
async def test_generate_ai_response():
    # This makes real API call - slow, unreliable, costs money!
    response = await generate_response(customer_message)
```

---

## Related Documentation

- [Development Workflow](DEVELOPMENT_WORKFLOW.md) - Git workflow and deployment
- [Architecture](ARCHITECTURE.md) - System architecture
- [API Contracts](API_CONTRACTS.md) - API specifications

---

Last Updated: 2026-01-29
