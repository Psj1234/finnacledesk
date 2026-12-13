# Code Generation Plan: Module 3b

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` at the top of the file
- [x] Replace the `NotImplementedError` stub with the implementation:
  - Use `re.findall(r'\bE\d+\b', text, re.IGNORECASE)` to extract all staff ID patterns
  - Normalize found IDs and asker_id to uppercase with `.upper()`
  - If any found ID differs from the normalized asker_id, return the refusal dict
  - Otherwise return `None`
- [x] The refusal dict has two keys: `"title": "Access denied"` and `"reason": "You can only view your own expense claims."`

**Expected behavior:** A message mentioning E012, e012, E013 etc. is refused for any other employee; a message with no ID or only the asker's own ID returns None.

---

## Step 2: Define AgentState TypedDict in agent.py
- [x] Import `TypedDict` from `typing`
- [x] Import `types` from `google.genai`
- [x] Define `AgentState(TypedDict)` with these exact fields:
  - `conversation`: list (will hold types.Content objects)
  - `reply`: str
  - `steps`: list (will hold step dicts)
  - `ai_calls`: int
  - `tokens`: dict (will have input_tokens, output_tokens, total_tokens as ints)
  - `tool_results`: list (will hold dicts with name and data)

**Why TypedDict:** LangGraph uses it to validate state shape and provide type hints. Each node returns a dict that merges into this state.

---

## Step 3: Import LangGraph and helper functions in agent.py
- [x] Import `StateGraph, START, END` from `langgraph.graph`
- [x] Import from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Import `time` to measure tool call duration

**Note:** We already have `import model_tools` in the stub file (from the noqa comment), but we need the specific functions by name.

---

## Step 4: Implement the model_step function in agent.py
- [x] Define `async def model_step(state: AgentState) -> dict:`
- [x] Extract `conversation`, `ai_calls`, `tokens`, `steps`, `reply` from state
- [x] Call `result = await call_model(conversation, tools)` where `tools` is from the outer scope
- [x] Append `result["content"]` to conversation
- [x] Increment `ai_calls` by 1
- [x] Add result's `usage_metadata` to the cumulative `tokens` dict (input_tokens, output_tokens, total_tokens)
- [x] Append `ai_step(ai_calls, result)` to steps
- [x] If `result["text"]` is not empty, set `reply = result["text"]`
- [x] Return a dict with the updated `conversation`, `ai_calls`, `tokens`, `steps`, `reply`

**Key point:** State changes happen here, in the node. This is where we track AI calls and build the conversation history.

---

## Step 5: Implement the tool_step function in agent.py
- [x] Define `async def tool_step(state: AgentState) -> dict:`
- [x] Extract `conversation`, `steps`, `tool_results` from state
- [x] Get the tool_calls from the last message in conversation (the model's last Content)
- [x] For each tool call:
  - Record the start time with `time.time()`
  - Try to call the tool with `await call_tool(session, call.name, call.args, asker_id)` where session and asker_id come from outer scope
  - Catch any exception and store it as the result
  - Calculate duration with `time.time() - start`
  - Append `{"name": call.name, "data": result}` to tool_results
  - Append `tool_step(call.name, result, duration)` to steps
  - Collect `(call, result)` for the tool_reply
- [x] Append `tool_reply(calls_and_results)` to conversation
- [x] Return a dict with updated `conversation`, `steps`, `tool_results`

**Key point:** Tools run here, results go into two places: tool_results (for handler's citations) and conversation (for Gemini to read).

---

## Step 6: Implement routing functions in agent.py
- [x] Define `def should_continue(state: AgentState) -> str:` (after model step)
  - If `state["reply"]` is non-empty or `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
  - Else if the last message in `state["conversation"]` has tool_calls, return `"tool"`
  - Else return `END`
- [x] Define `def after_tools(state: AgentState) -> str:` (after tool step)
  - If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
  - Else return `"model"`

**Key point:** Edges only decide where to go next. No state changes here—LangGraph ignores them. The 4-call limit is checked in both routing functions to prevent loops.

---

## Step 7: Build and compile the StateGraph in agent.py
- [x] Inside `answer()`, get the tools list: `tools = await list_tools(session)`
- [x] Define the initial state dict:
  - `conversation`: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - `reply`: `""`
  - `steps`: `[]`
  - `ai_calls`: `0`
  - `tokens`: `{"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}`
  - `tool_results`: `[]`
- [x] Create the graph: `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tool", tool_step)`
- [x] Add edges:
  - `graph.add_edge(START, "model")` (start at the model)
  - `graph.add_conditional_edges("model", should_continue)` (route after model)
  - `graph.add_conditional_edges("tool", after_tools)` (route after tools)
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return the result dict with keys: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

**Key point:** The graph structure is model → (conditional) → tool → (conditional) → model → END. The conditionals enforce the 4-call limit and check for tool requests.

---

## Step 8: Handle closure variables for session and asker_id
- [x] The `model_step` and `tool_step` functions are defined inside `answer()`, so they can access `session`, `asker_id`, and `tools` from the outer scope
- [x] This avoids putting the session in state (which LangGraph would try to serialize)

**Why closures:** LangGraph serializes state between nodes. The MCP session and tools list are not serializable, so we keep them as closure variables that the step functions can access.

---

## Step 9: Verify the implementation matches the requirements
- [x] Guard: regex pattern `\bE\d+\b`, case-insensitive, returns refusal or None
- [x] Agent: StateGraph with two nodes, two conditional edges, stops at 4 calls, returns steps in order
- [x] No changes to handler.py, model_tools.py, mcp_runtime.py, or tests
- [x] Uses only the pinned langgraph 1.2.16 API

**Final check:** Read the code once more to ensure state changes are only in nodes, edges only return node names, and all requirements are met.

---

## Notes for Implementation

**Common mistakes to avoid:**
1. Don't change state in the routing functions—they only return strings
2. Don't forget to increment `ai_calls` in the model step
3. Don't skip the tool_reply message—Gemini needs it to see tool results
4. Don't put the MCP session in state—use closure variables
5. Don't forget the START edge—the graph needs an entry point

**Testing order:**
1. After steps 1-2: guard tests should pass
2. After steps 3-9: all agent tests should pass
3. Run integration tests last (through handler and /api/chat)
