# Code Generation Plan: Module 3a

## Steps

### Step 1: Add empty Pydantic input model
- [x] Define `GetMyExpenseClaimsInput(BaseModel)` with no fields (empty class body or pass statement)
- [x] Add docstring explaining it enforces zero inputs

### Step 2: Add tool function skeleton with decorator and docstring
- [x] Define `get_my_expense_claims(ctx: Context)` with `@mcp.tool()` decorator
- [x] Write comprehensive docstring for the AI model describing:
  - What the tool returns (employee's own expense claims)
  - That it takes no input
  - Each field in the output: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees as integer), status, decided_by, submitted_on (YYYY-MM-DD)
  - That claims are newest first (by submitted_on)

### Step 3: Add asker authentication
- [x] Read asker_id using `getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Log the call with `logger.info()` including asker_id
- [x] If asker_id is None, raise ValueError with message containing "asker"

### Step 4: Load and parse CSV
- [x] Import csv module at top of file
- [x] Open `data/expense_claims.csv` with csv.DictReader
- [x] Read all rows into a list of dicts
- [x] Convert amount field to int for each row

### Step 5: Filter and sort claims
- [x] Filter claims list to only rows where `row["employee_id"] == asker_id`
- [x] Sort filtered claims by `submitted_on` descending (newest first)
- [x] Return the sorted list

### Step 6: Run unit tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all tests pass

### Step 7: Test with E017
- [x] Run `uv run tools_check.py --as E017`
- [x] Verify output shows EXP-0033 and no claims from other employees

### Step 8: Test with E012
- [x] Run `uv run tools_check.py --as E012`
- [x] Verify output shows only E012's claims (EXP-0031, EXP-0027) in that order

### Step 9: Run code quality checks
- [x] Run `uv run check.py` and verify every line passes
