# Get-Shit-Done + Ralph Wiggum: Combined Operational Framework for Claude Code

**Version**: 1.0
**Created**: January 26, 2026
**Purpose**: Hybrid framework combining GSD's context management with Ralph's iterative execution

---

## 🎯 **Core Philosophy**

**GSD Principle**: Combat context rot through fresh sub-agent contexts and atomic task execution
**Ralph Principle**: Iteration > Perfection — let Claude refine work through self-referential loops

**Combined**: Use GSD to break down work into atomic tasks with fresh contexts, then use Ralph loops to execute each task with iterative refinement until truly complete.

---

## 📋 **Framework Structure**

### **Level 1: Project Orchestration (GSD)**
Break down projects into phases, tasks, and verification criteria

### **Level 2: Task Execution (Ralph)**
Execute each atomic task with iterative self-correction loops

### **Level 3: Verification (GSD + Ralph)**
Verify work against requirements, use Ralph to fix failures automatically

---

## 🔄 **Workflow Phases**

### **Phase 0: Setup & Documentation**

Create project foundation documents that persist across all contexts:

```bash
# Create project structure
PROJECT.md          # Vision, goals, scope
REQUIREMENTS.md     # Functional & technical requirements
ROADMAP.md          # Phases, milestones, timeline
STATE.md            # Current status, what's done, what's next
TASKS.md            # Active task list in XML format
```

**Template: PROJECT.md**
```markdown
# Project: [Name]

## Vision
[What are we building and why?]

## Goals
- [ ] Goal 1
- [ ] Goal 2
- [ ] Goal 3

## Scope
**In Scope**: [What we're building]
**Out of Scope**: [What we're explicitly NOT building]

## Success Criteria
[How do we know when we're done?]

## Technical Stack
- Backend: [technologies]
- Frontend: [technologies]
- Database: [technologies]
- Infrastructure: [technologies]
```

---

### **Phase 1: Requirements Extraction**

**GSD Mode**: Spawn research agents to understand requirements

```bash
# Manual process (GSD plugin not required):
1. Ask clarifying questions to understand:
   - User stories / use cases
   - Technical constraints
   - Performance requirements
   - Integration points

2. Document in REQUIREMENTS.md with testable criteria

3. Create acceptance tests BEFORE coding
```

**Output**: Comprehensive REQUIREMENTS.md with clear success criteria

---

### **Phase 2: Task Planning**

**GSD Mode**: Break down phases into atomic tasks

**Task Structure (XML Format)**:
```xml
<task type="auto" id="task-001">
  <name>Add pgvector extension to PostgreSQL</name>

  <context>
    Customer behavioral vectors need semantic search capability.
    We're using PostgreSQL on Railway, already have 27K customers.
  </context>

  <files>
    - quimbi-AI-brain/alembic/versions/add_pgvector_extension.py
    - quimbi-AI-brain/requirements.txt
  </files>

  <action>
    1. Create Alembic migration to add pgvector extension
    2. Add pgvector to requirements.txt (psycopg2-binary already present)
    3. Create customer_behavior_vectors table with vector column
    4. Create IVFFlat index for cosine similarity search
  </action>

  <verify>
    - Migration runs successfully without errors
    - Extension query: SELECT * FROM pg_extension WHERE extname = 'vector' returns row
    - Table exists: \d customer_behavior_vectors shows vector(50) column
    - Index exists: \di shows ivfflat index on thumbprint_vector
  </verify>

  <done>
    Output: <promise>PGVECTOR_READY</promise>
  </done>

  <max_iterations>15</max_iterations>
</task>
```

**Key Task Properties**:
- **Atomic**: Completable in < 200K tokens of context
- **Verifiable**: Has clear, testable success criteria
- **Independent**: Doesn't block other tasks (when possible)
- **Reversible**: Can be rolled back via git commit

**Document in TASKS.md**

---

### **Phase 3: Task Execution (GSD + Ralph Hybrid)**

**For Each Task:**

#### **3.1 Prepare Context (GSD Approach)**
```bash
# Load only what's needed for this task:
- PROJECT.md (always)
- REQUIREMENTS.md (always)
- Specific files in <files> section
- Related test files
- Relevant documentation
```

#### **3.2 Execute with Ralph Loop**

```bash
/ralph-loop "
$(cat TASKS.md | grep -A 30 'task-001')

Execute this task following TDD:
1. Read current state of files
2. Implement changes per <action> section
3. Run verification from <verify> section
4. If verification fails:
   - Read error messages
   - Debug and fix
   - Re-run verification
5. Repeat until ALL verification passes
6. Create git commit with message: 'task-001: Add pgvector extension'
7. Output completion promise from <done> section

" --completion-promise "PGVECTOR_READY" --max-iterations 15
```

#### **3.3 Context Management During Execution**

**Ralph Loop Iterations**:
- Iteration 1: Read task, implement initial solution
- Iteration 2: Run verification, see failures, fix first issue
- Iteration 3: Run verification again, fix second issue
- Iteration N: All verification passes, commit, output promise

**Key**: Each iteration sees the SAME task prompt but DIFFERENT file state (because previous iterations modified files)

#### **3.4 Atomic Git Commit (GSD Approach)**
```bash
# After task completion:
git add [files from task]
git commit -m "task-001: Add pgvector extension

- Added pgvector extension via Alembic migration
- Created customer_behavior_vectors table
- Added IVFFlat index for cosine similarity
- Verified extension installation and index creation

Verified:
✓ Extension installed successfully
✓ Table schema correct
✓ Index created on thumbprint_vector
"
```

---

### **Phase 4: Verification (Combined Approach)**

**Two Levels of Verification:**

#### **4.1 Task-Level Verification (Ralph)**
Handled automatically in Ralph loop via `<verify>` section

#### **4.2 Phase-Level Verification (GSD)**
After completing all tasks in a phase:

```bash
# Manual verification checklist
1. Review all commits from this phase
2. Run test suite
3. Check against REQUIREMENTS.md
4. Update STATE.md with completed work
5. If failures found, create new tasks to fix
```

**If Phase Verification Fails:**

Use Ralph to auto-fix:
```bash
/ralph-loop "
The following tests are failing:
[paste test output]

Debug and fix until all tests pass.
Output: <promise>TESTS_PASSING</promise>
" --completion-promise "TESTS_PASSING" --max-iterations 20
```

---

## 🛡️ **Safety Mechanisms**

### **1. Always Set Max Iterations**
```bash
# ✅ GOOD
/ralph-loop "task" --max-iterations 20

# ❌ BAD (can run forever)
/ralph-loop "task"
```

### **2. Clear Escape Hatches**
Include in every task prompt:
```
If stuck after 15 iterations:
1. Document what's blocking progress
2. List what was attempted
3. Output: <promise>BLOCKED</promise> with blockers
```

### **3. Incremental Progress**
Break tasks into sub-steps:
```xml
<action>
  Step 1: Create migration file (verify it exists)
  Step 2: Add extension SQL (verify syntax)
  Step 3: Create table (verify schema)
  Step 4: Create index (verify index exists)
</action>
```

### **4. Context Hygiene**
```bash
# Before starting a large task:
- Close unrelated files
- Clear terminal output
- Start fresh chat if context > 60%
```

---

## 📊 **Task Complexity Guide**

### **Simple Tasks** (5-10 iterations expected)
- Add configuration
- Create simple CRUD endpoint
- Write basic tests
- Update documentation

**Strategy**: Single Ralph loop, straightforward verification

---

### **Medium Tasks** (10-20 iterations expected)
- Implement new service layer
- Add integration with external API
- Refactor module
- Database migration with data transform

**Strategy**: Break into 2-3 sub-tasks, Ralph loop each

---

### **Complex Tasks** (20+ iterations expected)
- Build new feature end-to-end
- Implement vector search system
- Create event streaming architecture

**Strategy**: Create separate phase with 5-10 atomic tasks

---

## 🎯 **Prompt Templates**

### **Template 1: Implementation Task**
```bash
/ralph-loop "
TASK: Implement [feature name]

CONTEXT:
[Why we need this, what it does]

FILES TO MODIFY:
- [file 1]
- [file 2]

REQUIREMENTS:
1. [Requirement 1]
2. [Requirement 2]
3. [Requirement 3]

IMPLEMENTATION STEPS:
1. [Step 1]
2. [Step 2]
3. [Step 3]

VERIFICATION:
Run these commands and ensure they pass:
- [command 1]
- [command 2]

SUCCESS CRITERIA:
- [ ] All tests pass
- [ ] No type errors
- [ ] Code follows existing patterns

When ALL criteria met, output: <promise>COMPLETE</promise>

If stuck after 15 iterations, document blockers and output: <promise>BLOCKED</promise>
" --completion-promise "COMPLETE" --max-iterations 20
```

---

### **Template 2: Bug Fix with Ralph**
```bash
/ralph-loop "
BUG: [Description of bug]

ERROR OUTPUT:
[Paste error message or stack trace]

FILES INVOLVED:
- [file 1]
- [file 2]

DEBUG STEPS:
1. Read the error message carefully
2. Locate the failing code
3. Understand why it's failing
4. Implement fix
5. Re-run the failing operation
6. If still failing, repeat from step 2

VERIFICATION:
- [ ] Original error no longer occurs
- [ ] Related tests still pass
- [ ] No new errors introduced

When bug is fixed and verified, output: <promise>FIXED</promise>
" --completion-promise "FIXED" --max-iterations 15
```

---

### **Template 3: Refactoring Task**
```bash
/ralph-loop "
REFACTOR: [What needs refactoring]

CURRENT STATE:
[Description of current implementation]

TARGET STATE:
[Description of desired implementation]

CONSTRAINTS:
- All existing tests must still pass
- No breaking API changes
- Improve [metric: readability/performance/maintainability]

REFACTORING STEPS:
1. Run existing tests (establish baseline)
2. Make incremental changes
3. Run tests after each change
4. If tests fail, revert change and try different approach
5. Repeat until refactoring complete

VERIFICATION:
- [ ] All original tests pass
- [ ] Code is more [readable/performant/maintainable]
- [ ] No new dependencies added
- [ ] Git diff is clean (no unrelated changes)

When complete, output: <promise>REFACTORED</promise>
" --completion-promise "REFACTORED" --max-iterations 25
```

---

## 🔍 **Debugging Ralph Loops**

### **Problem: Loop Not Exiting**

**Diagnosis:**
```bash
# Check iteration count in terminal output
# Look for repeating patterns (same error every iteration)
```

**Solutions:**
1. Make completion promise more specific
2. Add intermediate checkpoints
3. Lower max-iterations to fail faster
4. Manually `/cancel-ralph` and inspect state

---

### **Problem: Task Fails Consistently**

**Diagnosis:**
- Task too complex (needs breakdown)
- Unclear verification criteria
- Missing context/files

**Solutions:**
1. Break into smaller tasks
2. Make verification more specific
3. Load additional context files
4. Add more detailed implementation steps

---

### **Problem: Quality Degrades Over Iterations**

**Diagnosis:**
- Context window filling up
- Too many failed attempts creating noise

**Solutions:**
1. Start fresh sub-agent with Task tool
2. Clean up working directory (remove debug files)
3. Simplify prompt
4. Reduce scope of task

---

## 📈 **Best Practices**

### **✅ DO:**
- Set `--max-iterations` on EVERY Ralph loop
- Write clear, testable verification criteria
- Use atomic git commits after each task
- Keep PROJECT.md and REQUIREMENTS.md up to date
- Start fresh contexts for complex tasks
- Use XML task format for clarity
- Document what worked in STATE.md

### **❌ DON'T:**
- Run Ralph loops without iteration limits
- Use vague completion promises ("when it's good")
- Mix multiple concerns in one task
- Skip verification steps to "save time"
- Let context window exceed 70%
- Forget to commit completed work
- Ignore repeated failures (sign task needs breakdown)

---

## 🚀 **Quick Start: Combined Framework in Action**

### **Example: Add Vector Search to Q_1.0**

#### **Step 1: Create Project Documents**

**PROJECT.md**:
```markdown
# Project: Add Vector Search to Q_1.0

## Vision
Enable semantic similarity search for customer behavioral patterns using pgvector

## Goals
- [ ] Install pgvector extension
- [ ] Create vector storage tables
- [ ] Build vector generation pipeline
- [ ] Add similarity search API endpoint
- [ ] Test with real customer data

## Success Criteria
Can query "find 10 customers similar to customer #12345" in < 100ms
```

**TASKS.md**:
```xml
<tasks phase="vector-search-mvp">
  <task type="auto" id="vs-001">
    <name>Install pgvector extension</name>
    [... full task definition ...]
  </task>

  <task type="auto" id="vs-002">
    <name>Create vector service module</name>
    [... full task definition ...]
  </task>

  <task type="auto" id="vs-003">
    <name>Add similarity search endpoint</name>
    [... full task definition ...]
  </task>
</tasks>
```

---

#### **Step 2: Execute Tasks with Ralph**

```bash
# Task 1: Install pgvector
/ralph-loop "$(cat TASKS.md | grep -A 25 'vs-001')" \
  --completion-promise "PGVECTOR_READY" \
  --max-iterations 15

# After completion, commit:
git commit -m "vs-001: Install pgvector extension"

# Task 2: Vector service
/ralph-loop "$(cat TASKS.md | grep -A 30 'vs-002')" \
  --completion-promise "SERVICE_READY" \
  --max-iterations 20

# Commit
git commit -m "vs-002: Create vector service module"

# Task 3: API endpoint
/ralph-loop "$(cat TASKS.md | grep -A 35 'vs-003')" \
  --completion-promise "ENDPOINT_READY" \
  --max-iterations 20

# Commit
git commit -m "vs-003: Add similarity search endpoint"
```

---

#### **Step 3: Phase Verification**

```bash
# Run full test suite
pytest

# If failures, auto-fix with Ralph:
/ralph-loop "
Tests are failing:
[paste pytest output]

Fix all failing tests.
Output <promise>TESTS_PASS</promise> when all green.
" --completion-promise "TESTS_PASS" --max-iterations 25
```

---

## 🎓 **Framework Decision Tree**

```
Is this a multi-day project with >10 tasks?
├─ YES → Use full GSD + Ralph framework
│         1. Create PROJECT.md, REQUIREMENTS.md, ROADMAP.md
│         2. Break into phases and tasks (XML format)
│         3. Execute each task with Ralph loop
│         4. Verify at task and phase levels
│
└─ NO → Is this a single complex task?
    ├─ YES → Use Ralph loop with clear verification
    │         /ralph-loop "task" --max-iterations N
    │
    └─ NO → Just use standard Claude Code
              No framework needed for simple tasks
```

---

## 📚 **Resources**

**Get-Shit-Done Framework**:
- [GitHub Repository](https://github.com/glittercowboy/get-shit-done)
- [Medium Article](https://medium.com/@joe.njenga/i-tested-gsd-claude-code-meta-prompting-that-ships-faster-no-agile-bs-ca62aff18c04)

**Ralph Wiggum Method**:
- [Official Plugin Documentation](https://github.com/anthropics/claude-code/blob/main/plugins/ralph-wiggum/README.md)
- [Medium Explanation](https://medium.com/@joe.njenga/ralph-wiggum-claude-code-new-way-to-run-autonomously-for-hours-without-drama-095f47fbd467)
- [Blog Post](https://blog.devgenius.io/ralph-wiggum-explained-the-claude-code-loop-that-keeps-going-3250dcc30809)
- [Original Technique by Geoffrey Huntley](https://ghuntley.com/ralph/)

---

## 🎯 **TL;DR: When to Use What**

| Scenario | Framework | Command |
|----------|-----------|---------|
| Multi-phase project | GSD + Ralph | Create docs → XML tasks → Ralph each |
| Single complex task | Ralph only | `/ralph-loop "task" --max-iterations N` |
| Simple one-shot | Standard Claude | Just ask Claude normally |
| Bug fixing | Ralph | `/ralph-loop "fix bug X" --max-iterations 15` |
| Refactoring | Ralph | `/ralph-loop "refactor X" --max-iterations 25` |
| Tests failing | Ralph auto-fix | `/ralph-loop "fix tests" --max-iterations 20` |

---

**Philosophy**: *Ship fast by breaking work into atomic pieces (GSD), then iterate relentlessly on each piece until it's truly done (Ralph). Context rot is the enemy. Fresh contexts and persistent iteration are the solution.*
