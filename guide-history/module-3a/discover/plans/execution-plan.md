# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py` - Add `get_my_expense_claims` tool
**What:** Add a new MCP tool that returns the expense claims of the employee who is asking.

**Changes:**
- Define an empty Pydantic input model `GetMyExpenseClaimsInput` (no fields)
- Create the `get_my_expense_claims` function decorated with `@mcp.tool()`
- Read asker_id from `ctx.request_context.meta` using `getattr()`
- Raise error if asker_id is None
- Load and parse `data/expense_claims.csv`
- Filter claims to only the asker's employee_id
- Sort by submitted_on descending (newest first)
- Return list of claim dicts with all 8 fields
- Write comprehensive docstring for the AI model

**Why this file:** This is the MCP server where all tools are defined. `search_handbook` already exists as the pattern to follow.

## Tests to Run

### Unit tests (no key needed)
- `uv run pytest tests/test_module3a.py` - All module 3a tests

### Integration tests (no key needed)
- `uv run tools_check.py --as E017` - Verify E017 sees only EXP-0033
- `uv run tools_check.py --as E012` - Verify E012 sees only their claims

### Code quality
- `uv run check.py` - Linting and formatting checks

## What We Will Not Do

- **No changes to mcp_runtime.py:** The connection and meta-passing logic is already complete
- **No changes to handler.py:** Part 3b will integrate this tool into the agent
- **No changes to locked tests:** `tests/test_module3a.py` is locked; extra tests go in a new file
- **No changes to CSV files:** data/expense_claims.csv and data/employees.csv are given data
- **No new dependencies:** All needed packages are already pinned
- **No CSV validation:** Assume the file exists and is valid UTF-8
- **No pagination:** Return all claims for the asker (small dataset)
- **No date parsing libraries:** Keep dates as strings in YYYY-MM-DD format from CSV
- **No manual JSON serialization:** Return Python list of dicts; FastMCP handles JSON

## Order of Work

1. Add the empty Pydantic input model
2. Implement `get_my_expense_claims` function following the `search_handbook` pattern
3. Add CSV reading and parsing logic
4. Add asker authentication and filtering logic
5. Add sorting logic (newest first)
6. Run all tests and verify success criteria
