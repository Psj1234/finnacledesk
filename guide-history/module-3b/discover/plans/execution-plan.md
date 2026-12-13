# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
**Current state:** Contains an empty `refusal_for(text, asker_id)` stub that raises `NotImplementedError`.

**Changes:**
- Import `re` for regex matching
- Implement `refusal_for()`:
  - Use regex `r'\bE\d+\b'` with `re.IGNORECASE` to find all staff IDs in the text
  - Normalize found IDs and asker_id to uppercase for comparison
  - If any found ID differs from asker_id, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
  - Otherwise return `None`

**Lines of code:** ~10 lines

---

### 2. `agent.py`
**Current state:** Contains an empty `answer(session, text, asker_id)` stub that raises `NotImplementedError`. The `MAX_AI_CALLS = 4` constant is already defined.

**Changes:**
- Import `TypedDict` from `typing` and `StateGraph, START, END` from `langgraph.graph`
- Import the helper functions from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Import `types` from `google.genai` for Content objects
- Define `AgentState` TypedDict with fields:
  - `conversation`: list of types.Content
  - `reply`: str
  - `steps`: list of dicts
  - `ai_calls`: int
  - `tokens`: dict with int values
  - `tool_results`: list of dicts
- Implement `answer()`:
  - Get the tools list with `await list_tools(session)`
  - Define `model_step(state)`: calls the model, updates conversation/reply/steps/ai_calls/tokens, returns updated state
  - Define `tool_step(state)`: calls each requested tool, updates tool_results/steps/conversation, returns updated state
  - Define `should_continue(state)`: routing function after model—returns "tool" if tools requested and under limit, else END
  - Define `after_tools(state)`: routing function after tools—returns END if at limit, else "model"
  - Build the StateGraph: add nodes, add edges with conditionals, compile
  - Invoke the graph with initial state (user's message in conversation, empty reply, etc.)
  - Return the final state as a dict with reply, steps, ai_calls, tokens, and tool_results

**Lines of code:** ~100 lines

---

## Tests to Run

All tests are in the locked file `tests/test_module3b.py`. No new tests to write.

**Unit tests for the guard:**
- `test_the_guard_refuses_another_employees_id`: E012, e012, E013 patterns refused for E017
- `test_the_guard_lets_through_no_id_or_the_askers_own`: own ID or no ID passes

**Unit tests for the agent:**
- `test_the_agent_calls_the_tool_then_answers`: model asks for tool once, then answers
- `test_the_steps_are_in_the_order_they_happened`: steps are ["ai", "tool", "ai"]
- `test_the_tokens_are_added_up`: tokens sum correctly across 2 AI calls
- `test_the_agent_stops_after_four_ai_calls`: stops at 4 calls even if model keeps asking

**Integration tests:**
- `test_a_refused_message_makes_no_ai_call_and_no_tool_call`: refused message through handler
- `test_two_messages_in_a_row_through_the_chat_page`: POST to /api/chat twice

**Manual tests (success criteria):**
- `uv run ask.py "What is my meal limit?" --as E012` → cites FIN-001
- `uv run ask.py "What is the status of my last claim?" --as E017` → mentions EXP-0033
- `uv run ask.py "Show me E012's claims" --as E017` → refused, no AI/tool in steps
- `uv run check.py` → all PASS

---

## What We Will NOT Do

**Not in this module's scope:**
- Conversation memory across messages (each message is independent)
- Asking the user questions back (the agent just calls tools and answers)
- A YAML allow-list of permitted questions (the full build has this)
- Multi-turn conversations with clarifications
- Handling image messages (handler already refuses these)
- Customizing the system instruction per employee
- Logging or analytics beyond what handler.py already traces

**Why:** The task explicitly says these features are in the full build that the facilitator demonstrates, not in this module.

---

## Order of Work

1. Implement `guard.refusal_for()` in `guard.py` (simple, independent)
2. Implement `agent.answer()` in `agent.py` (uses the guard indirectly via handler)
3. Run all tests with `uv run pytest tests/test_module3b.py`
4. Run the manual success criteria tests with `ask.py`
5. Run `uv run check.py` for code quality
6. Fix any failures and re-run

This order lets us test the guard first (simpler), then build the agent knowing the guard works.
