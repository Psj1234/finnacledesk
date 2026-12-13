# Requirements: Module 3b - The guard and the agent

## Goal

Add two functions that turn FinnacleDesk into an AI agent: a guard that refuses questions about other employees' claims before any AI call, and a LangGraph agent that loops between AI calls and tool calls until it has an answer or hits a safety limit. The guard enforces privacy in code (a prompt can be talked around; code cannot), and the agent's hard limit on AI calls prevents runaway costs from a confused model.

## Functional Requirements

### FR1: Refuse questions about other employees' claims
**What:** If the message mentions a staff ID (E followed by digits, like E012 or e012) other than the asker's own ID, `guard.refusal_for(text, asker_id)` returns a dict with `title` and `reason` explaining the refusal. If the message names no staff ID, or only the asker's own ID, it returns `None` (the message may proceed).

**How:** Use a case-insensitive regex `r'\bE\d+\b'` to find all staff IDs in the text. If any ID found (case-normalized) differs from the asker_id (case-normalized), return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`. Otherwise return `None`.

**Test:** `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" and "What did E013 claim?" are refused for E017. `test_the_guard_lets_through_no_id_or_the_askers_own` checks "What is my last claim?" and "Show me E017's claims" (asker is E017) return `None`.

### FR2: The guard prevents any AI call or tool call for refused messages
**What:** When the guard refuses a message, `handler.py` returns immediately with a refusal step. The message never reaches `agent.answer()`, so the AI model never sees it and no tool runs.

**How:** `handler.py` already calls `guard.refusal_for()` first, before `run_with_mcp(lambda session: agent.answer(...))`. If a refusal is returned, handler creates a response with `steps=[{"kind": "refusal", ...}]` and returns without calling the agent.

**Test:** `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017 through `handler.handle()`, and verifies the fake model's call count is 0 and steps contain only `["refusal"]`.

### FR3: Agent calls model, then tools, then model again in a loop
**What:** `agent.answer(session, text, asker_id)` builds a LangGraph `StateGraph` with two nodes (model step, tool step) and edges that loop: model → tools (if model asked for tools) → model (if under 4 AI calls) → END (when model gives a text reply or 4 AI calls are reached).

**How:** Define a TypedDict state with `conversation` (list of Gemini Contents), `reply` (str), `steps` (list of dicts), `ai_calls` (int), `tokens` (dict with input/output/total), and `tool_results` (list of dicts). The model step calls `call_model(state["conversation"], tools)`, appends its Content to the conversation, increments `ai_calls`, updates `tokens`, appends an `ai_step()`, and if it returned text, sets `reply`. The tool step calls each requested tool, appends results to `tool_results` and `steps`, and appends a `tool_reply()` message to the conversation. The routing edge after the model checks: if `reply` is set or `ai_calls >= MAX_AI_CALLS`, go to END; else if `tool_calls` exist, go to tool step; else END. After tools, the edge checks: if `ai_calls >= MAX_AI_CALLS`, END; else go back to model.

**Test:** `test_the_agent_calls_the_tool_then_answers` with a fake model that asks for `get_my_expense_claims` once then answers. Checks `result["reply"]` matches the fake answer, `ai_calls == 2`, and `tool_results` contains the claims data. `test_the_steps_are_in_the_order_they_happened` verifies `steps` is `["ai", "tool", "ai"]`.

### FR4: Stop after 4 AI calls maximum
**What:** If the model keeps asking for tools and reaches 4 AI calls, the agent stops immediately. The reply is empty (""), and `handler.py` will substitute its fallback message.

**How:** The routing edge after the tool step checks `state["ai_calls"] >= MAX_AI_CALLS` (which is 4). If true, route to END. The model step does not make a call if already at the limit.

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for tools 100 times. Verifies `model.calls <= 4` and `result["ai_calls"] <= 4`.

### FR5: Return cumulative token usage
**What:** The result includes `input_tokens`, `output_tokens`, and `total_tokens` summed across all AI calls.

**How:** Initialize `tokens` to `{"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}`. After each `call_model()`, add its `usage_metadata` to these counters. Return the final sums.

**Test:** `test_the_tokens_are_added_up` with a fake model that returns fixed token counts (100 input, 20 output, 120 total per call, 2 calls). Checks the result is `(200, 40, 240)`.

### FR6: Work through the chat page's route with fresh MCP connections
**What:** Each message gets a new MCP connection (Module 3a's design). Two messages in a row must both succeed.

**How:** `handler.py` already calls `run_with_mcp()` for each message, which opens a fresh session. The agent just needs to work correctly with the session it's given.

**Test:** `test_two_messages_in_a_row_through_the_chat_page` posts to `/api/chat` twice, each time expecting EXP-0033 in the reply and 2 AI calls.

## Guardrails

### GR1: The guard runs before any AI call
**Enforcement:** `handler.py` calls `guard.refusal_for()` before `run_with_mcp(lambda session: agent.answer(...))`. If the guard returns a refusal dict, handler returns immediately without calling the agent. This is enforced by the control flow: the agent is never invoked for a refused message.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies a refused message results in `model.calls == 0`.

### GR2: The agent stops after exactly 4 AI calls
**Enforcement:** `MAX_AI_CALLS = 4` is a module-level constant. The routing edge after the tool step checks `state["ai_calls"] >= 4` and routes to END if true. The model step increments `ai_calls` after each call. This prevents runaway loops even if the model never gives a text answer.

**Test:** `test_the_agent_stops_after_four_ai_calls` with a model that never stops asking for tools, verifies `model.calls <= 4`.

### GR3: State changes only in nodes, not in edges
**Enforcement:** LangGraph ignores state changes made in edge functions. The routing edges (`should_continue` and `after_tools`) only return node names ("model", "tool", or END). All state updates (appending to conversation, incrementing counters, setting reply) happen inside `model_step()` and `tool_step()`.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that `result["reply"]` exists. If state were changed in an edge, the reply would be lost.

### GR4: Keep API keys out of version control
**Enforcement:** Keys stay in `.env` (already gitignored). Never read, print, or search `.env` contents. At Finish, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to verify no keys are in the staged code.

**Test:** Manual check at Finish stage. No output means PASS.

### GR5: Use the pinned LangGraph version
**Enforcement:** `pyproject.toml` pins `langgraph==1.2.16`. Don't change it. Import `StateGraph` from `langgraph.graph` and use the documented API for that version.

**Test:** Code review and successful test run with the pinned version.

## Success Criteria

1. `uv run pytest tests/test_module3b.py`: all tests pass
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (from search_handbook)
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI call or tool call
5. `uv run check.py` passes every line
