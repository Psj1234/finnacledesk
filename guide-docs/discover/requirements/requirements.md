# Requirements: Module 3a - The claims tool

## Goal

Add an MCP tool that returns an employee's own expense claims, enforcing a critical security rule: an employee must never see another employee's claims. The tool reads who is asking from the system (the request's `_meta`), never from the AI model, which only writes the tool's arguments.

This is part 3a of Module 3. Part 3b, later, will build the agent that decides when to call this tool.

## Functional Requirements

### FR1: Return only the asker's claims
**What:** The tool returns all expense claims for the employee who is asking, filtered by their employee_id, newest first (sorted by submitted_on descending).

**How:** Read the asker with `getattr(ctx.request_context.meta, "asker_id", None)`. Load all claims from `data/expense_claims.csv`, filter to only rows where employee_id matches the asker, sort by submitted_on descending (maintaining CSV order for same-date claims), and return as a list of dicts.

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033. `test_claims_come_newest_first` verifies E012 sees [EXP-0031, EXP-0027] in that order (newest first).

### FR2: Accept no inputs from the model
**What:** The tool has zero input parameters, so the AI model has no way to specify which employee's claims to retrieve.

**How:** Define an empty Pydantic input model (no fields) and annotate the tool function with no parameters except `ctx: Context`. FastMCP validates that the model sends no arguments.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` verifies the tool's inputSchema has no properties.

### FR3: Return structured claim data
**What:** Each claim is a dict with 8 fields: claim_id, employee_id, expense_date, vendor, category, amount (integer), status, decided_by (empty string if not decided), submitted_on. Dates are YYYY-MM-DD strings.

**How:** Parse the CSV, map each row to a dict with these exact field names, keeping dates as-is, amounts as integers, and empty decided_by as empty string.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` verifies all 8 fields exist and expense_date is YYYY-MM-DD format.

### FR4: Handle employees with no claims
**What:** An employee who exists but has no claims receives an empty list `[]`, not an error.

**How:** After filtering claims by employee_id, if the result is empty, return the empty list directly.

**Test:** `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` verifies E999 (unknown employee) gets `[]`.

## Guardrails

### GR1: Never allow cross-employee data access
**Enforcement:** The tool reads asker_id from `ctx.request_context.meta`, which is set by `mcp_runtime.py` (the system), never by the AI model. The model can only call the tool with no arguments, so it cannot name an employee.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies the claims list contains only the asker's employee_id. The requirement that the tool accepts no inputs prevents the model from requesting another employee's data.

### GR2: Fail explicitly when asker is missing
**Enforcement:** If `getattr(ctx.request_context.meta, "asker_id", None)` returns None, raise an error immediately with a message containing "asker".

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` verifies the tool fails with isError=True and "asker" in the error message (case-insensitive).

### GR3: Keep API keys out of version control
**Enforcement:** Keys stay in `.env` (already gitignored). Never read, print, or search `.env` contents.

**Test:** At Finish stage, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files. No output means no keys in code.

### GR4: Preserve given code and dependencies
**Enforcement:** Don't modify `mcp_runtime.py`, `handler.py`, the locked tests, or the CSV files. Keep `mcp==1.30.0` as pinned.

**Test:** Code review before commit. Only `finnacle_mcp_server/server.py` changes.

### GR5: Never break the MCP protocol
**Enforcement:** Log to stderr only (using `logger.info()` or `logger.error()`). Never use `print()`, which writes to stdout and breaks the MCP server's JSON protocol with the desk.

**Test:** `uv run tools_check.py --as E017` successfully calls the tool and receives JSON. If anything printed to stdout, the connection would fail.

## Success Criteria

1. `uv run pytest tests/test_module3a.py` shows all tests passed
2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim from other employees
3. `uv run tools_check.py --as E012` lists only E012's claims (EXP-0031, EXP-0027)
4. `uv run check.py` passes every line
