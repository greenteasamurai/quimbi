# Development Workflow

**Last Updated**: 2026-01-29

---

## Table of Contents

1. [Repository Structure](#repository-structure)
2. [Git Workflow](#git-workflow)
3. [Code Review Process](#code-review-process)
4. [Testing Requirements](#testing-requirements)
5. [CI/CD Pipeline](#cicd-pipeline)
6. [Deployment Process](#deployment-process)

---

## Repository Structure

The Q 1.0 platform uses **three independent repositories**:

```
Quimbi-ai/
├── quimbi-AI-brain          # ML/AI engine (Python)
├── quimbi-support-logic     # Operational CRM (Python)
└── quimbi-support-frontend  # Agent UI (React/TypeScript)
```

Each repository can be developed, tested, and deployed independently.

---

## Git Workflow

### Branching Strategy

**Main Branch**: `main`
- Protected branch
- Always production-ready
- Direct pushes disabled (except for hotfixes with approval)

**Feature Branches**: `feature/descriptive-name`
- Branch from `main`
- Merge back to `main` via Pull Request

**Bugfix Branches**: `fix/issue-description`
- Branch from `main`
- Merge back to `main` via Pull Request

**Hotfix Branches**: `hotfix/critical-issue`
- Branch from `main`
- Fast-tracked review
- Merge immediately after approval

### Branch Naming Convention

```bash
# Features
feature/add-churn-prediction
feature/multi-tenant-support

# Bugfixes
fix/customer-id-resolution
fix/memory-leak-clustering

# Hotfixes
hotfix/database-connection-timeout
hotfix/api-rate-limit-error
```

### Commit Message Format

Use **conventional commits** format:

```
<type>(<scope>): <subject>

<body>

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
```

**Types**:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `refactor`: Code refactoring (no behavior change)
- `perf`: Performance improvement
- `test`: Adding or updating tests
- `chore`: Maintenance (dependencies, configs)
- `security`: Security fixes or improvements

**Examples**:

```bash
# Good commit messages
git commit -m "feat(segmentation): add support for 14th behavioral axis

Adds support_history axis which tracks customer ticket history
from Gorgias. Requires GORGIAS_API_KEY environment variable.

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>"

git commit -m "fix(api): resolve customer ID mapping issue

Fixed bug where support customer IDs (cust_XXXX) were not
properly resolved to e-commerce IDs before calling AI Brain.

Added customer_alias table lookup in resolve_customer_id().

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>"

git commit -m "perf(database): add indexes for ticket queries

Added composite index on (status, priority, created_at) to
optimize ticket queue queries. 10x speedup on queue endpoint.

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>"
```

**Bad Examples**:
```bash
# ❌ Too vague
git commit -m "fix bug"

# ❌ No context
git commit -m "update code"

# ❌ Multiple unrelated changes
git commit -m "fix API and update docs and refactor database"
```

---

## Code Review Process

### Pull Request Guidelines

**Before Creating PR**:
1. ✅ All tests pass locally (`pytest` or `npm test`)
2. ✅ Code follows style guide (Black for Python, ESLint for TS)
3. ✅ No merge conflicts with `main`
4. ✅ Branch is up-to-date with `main`

**PR Title Format**:
```
<type>: <concise description>

Example:
feat: Add multi-tenant support to archetype system
fix: Resolve memory leak in clustering pipeline
docs: Update API contracts with new endpoints
```

**PR Description Template**:
```markdown
## Summary
Brief description of what this PR does.

## Changes
- Bullet list of specific changes
- New files added
- Modified functionality

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests pass
- [ ] Manual testing completed

## Deployment Notes
Any special deployment considerations (migrations, env vars, etc.)

## Related Issues
Fixes #123
Relates to #456
```

### Review Checklist

**Reviewers should verify**:

- [ ] **Functionality**: Code does what PR claims
- [ ] **Tests**: Adequate test coverage (see [TESTING_STRATEGY.md](TESTING_STRATEGY.md))
- [ ] **Security**: No exposed secrets, SQL injection, XSS vulnerabilities
- [ ] **Performance**: No obvious performance regressions
- [ ] **Style**: Follows project conventions
- [ ] **Documentation**: Updated if API/behavior changes
- [ ] **Breaking Changes**: Clearly documented if present

### Approval Requirements

- **Minor changes** (docs, small fixes): 1 approval
- **Major features** (new endpoints, schema changes): 2 approvals
- **Hotfixes**: 1 approval + immediate deployment

---

## Testing Requirements

### Python Projects (AI Brain, Support Logic)

**Required Before Merge**:
```bash
# Run all tests
pytest tests/ -v

# Check coverage (minimum 70%)
pytest --cov=backend tests/

# Type checking
mypy backend/

# Linting
black backend/ --check
flake8 backend/
```

**Test Structure**:
```
tests/
├── unit/                  # Fast, isolated tests
│   ├── test_feature_extraction.py
│   ├── test_clustering_engine.py
│   └── test_fuzzy_cmeans.py
├── integration/           # Tests with database
│   ├── test_api_endpoints.py
│   ├── test_database_queries.py
│   └── test_ticket_workflow.py
└── e2e/                   # End-to-end scenarios
    ├── test_customer_journey.py
    └── test_archetype_generation.py
```

### TypeScript Projects (Support Frontend)

**Required Before Merge**:
```bash
# Run all tests
npm test

# Type checking
npm run type-check

# Linting
npm run lint

# Build
npm run build
```

**Test Structure**:
```
src/
├── components/
│   ├── TicketQueue.tsx
│   └── TicketQueue.test.tsx
├── services/
│   ├── api.ts
│   └── api.test.ts
└── utils/
    ├── formatting.ts
    └── formatting.test.ts
```

---

## CI/CD Pipeline

### GitHub Actions (Automated)

Each repository has GitHub Actions workflows:

#### `.github/workflows/test.yml`
```yaml
name: Test
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: pytest tests/ -v --cov=backend
      - name: Check coverage
        run: |
          coverage report --fail-under=70
```

#### `.github/workflows/lint.yml`
```yaml
name: Lint
on: [push, pull_request]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
      - name: Black
        run: black backend/ --check
      - name: Flake8
        run: flake8 backend/
      - name: MyPy
        run: mypy backend/
```

### Railway Auto-Deploy

**Trigger**: Push to `main` branch

**Process**:
```
1. GitHub push detected
   │
2. Railway webhook triggered
   │
3. Railway builds Docker image
   │
   ├─> Install dependencies
   ├─> Run tests (optional)
   └─> Create production image
   │
4. Health check: GET /health
   │
5. Zero-downtime deployment
   │
6. Old container terminated
```

**Rollback**: If health check fails, Railway automatically rolls back to previous version.

---

## Deployment Process

### Standard Deployment (Feature Branch → Production)

```bash
# 1. Create feature branch
git checkout -b feature/add-new-axis

# 2. Make changes, commit frequently
git add .
git commit -m "feat(segmentation): add support_history axis

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>"

# 3. Push to GitHub
git push origin feature/add-new-axis

# 4. Create Pull Request
# - Fill out PR template
# - Request reviewers

# 5. Address review feedback
git add .
git commit -m "fix: address PR feedback"
git push origin feature/add-new-axis

# 6. Merge PR (after approval)
# - Use "Squash and merge" for clean history
# - Delete branch after merge

# 7. Railway auto-deploys to production
# - Monitor logs: railway logs --tail
# - Verify health: curl https://service.up.railway.app/health
```

### Database Migrations

**AI Brain** (manual SQL):
```bash
# 1. Write migration script
# migrations/2026-01-29_add_tenant_support.sql

# 2. Test on local database
psql $LOCAL_DATABASE_URL < migrations/2026-01-29_add_tenant_support.sql

# 3. Test on staging
railway run --service quimbi-AI-brain --environment staging \
    psql $DATABASE_URL < migrations/2026-01-29_add_tenant_support.sql

# 4. Apply to production (during low-traffic window)
railway run --service quimbi-AI-brain --environment production \
    psql $DATABASE_URL < migrations/2026-01-29_add_tenant_support.sql
```

**Support Logic** (Alembic):
```bash
# 1. Create migration
alembic revision -m "add_sla_tracking"

# 2. Edit migration file
# alembic/versions/xxx_add_sla_tracking.py

# 3. Test on local
alembic upgrade head

# 4. Deploy to staging (auto-applied by Railway)
git push origin main

# 5. Verify migration applied
railway run --service quimbi-support-logic alembic current
```

### Hotfix Deployment

**For critical production issues**:

```bash
# 1. Create hotfix branch from main
git checkout main
git pull
git checkout -b hotfix/api-timeout

# 2. Fix issue, commit
git commit -m "hotfix: increase API timeout to 30s

Customers experiencing 504 errors due to 10s timeout.
Increased to 30s based on p99 latency metrics.

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>"

# 3. Push and create PR
git push origin hotfix/api-timeout

# 4. Fast-track review (1 approval required)

# 5. Merge immediately
# Railway auto-deploys within 2-3 minutes

# 6. Monitor closely
railway logs --service SERVICE_NAME --tail
```

---

## Environment Management

### Local Development

```bash
# Set up local environment
export DATABASE_URL="postgresql://localhost:5432/quimbi_dev"
export ANTHROPIC_API_KEY="sk-ant-..."
export REDIS_URL="redis://localhost:6379"

# Run locally
python -m uvicorn backend.main:app --reload --port 8000
```

### Staging

- **URL**: `https://SERVICE-staging.up.railway.app`
- **Purpose**: Pre-production testing
- **Data**: Separate staging database
- **Deployments**: Auto-deploy from `main` branch

### Production

- **URL**: `https://SERVICE-production.up.railway.app`
- **Purpose**: Live customer traffic
- **Data**: Production database
- **Deployments**: Auto-deploy from `main` branch (after staging validation)

---

## Code Style Guidelines

### Python

**Formatter**: Black (line length: 100)
**Linter**: Flake8
**Type Checker**: MyPy

```python
# Good
def calculate_churn_risk(
    customer_id: str,
    orders: List[Order],
    lookback_days: int = 90
) -> float:
    """
    Calculate churn risk score for customer.

    Args:
        customer_id: Customer identifier
        orders: List of customer orders
        lookback_days: Days to look back for trend analysis

    Returns:
        Churn risk score between 0 and 1
    """
    # Implementation...
    return risk_score
```

### TypeScript/React

**Formatter**: Prettier
**Linter**: ESLint
**Style**: Airbnb guide

```typescript
// Good
interface TicketQueueProps {
  agentId: string;
  status?: 'open' | 'pending' | 'closed';
  onTicketSelect: (ticketId: string) => void;
}

export const TicketQueue: React.FC<TicketQueueProps> = ({
  agentId,
  status = 'open',
  onTicketSelect,
}) => {
  // Implementation...
};
```

---

## Related Documentation

- [Architecture](ARCHITECTURE.md) - System architecture overview
- [Testing Strategy](TESTING_STRATEGY.md) - Detailed testing guidelines
- [API Contracts](API_CONTRACTS.md) - API specifications
- [Deployment Guide](DEPLOYMENT_GUIDE.md) - Detailed deployment procedures

---

Last Updated: 2026-01-29
