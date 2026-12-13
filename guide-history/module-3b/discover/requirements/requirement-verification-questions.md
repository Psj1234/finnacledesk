# Requirement Verification Questions: Module 3b

## Question 1: Staff ID pattern matching
When the guard checks for other employees' IDs, should it match only the exact pattern `E` followed by digits (like E012, e012), or also variations like "employee 012" or "staff 012"?

**Options:**
- A) Match only E + digits (case-insensitive): E012, e012, E999
- B) Also match "employee NNN" and "staff NNN" patterns
- C) Use a strict pattern that only catches E followed by exactly 3 digits
- D) Other (please describe)

**Recommended:** A — The tests show E012 and e012 patterns only, and the task description uses that format. Matching broader patterns risks false positives.

**[Answer]:** A

---

## Question 2: What if the message contains multiple employee IDs?
If someone asks "Compare E012's claims with E017's claims" and E017 is the asker, should the guard:

**Options:**
- A) Refuse if ANY employee ID other than the asker's appears
- B) Refuse only if ALL employee IDs are different from the asker's
- C) Allow it if the asker's own ID is also mentioned
- D) Other (please describe)

**Recommended:** A — The guardrail is "a question about another employee's claims is refused", and asking about multiple employees including yourself still exposes another employee's data.

**[Answer]:** A

---

## Question 3: LangGraph state structure
What fields should the agent's state TypedDict contain?

**Options:**
- A) Only: conversation (list of Contents), reply (str), steps (list), ai_calls (int), tokens (dict), tool_results (list)
- B) Add a "tools" field to cache the tool list from list_tools()
- C) Add a "session" field to pass the MCP session through the graph
- D) Other (please describe)

**Recommended:** A with session passed separately — The state needs conversation history, the reply being built, steps for the trace, counters for AI calls and tokens, and tool results for citations. The MCP session and tools list can be closure variables accessed by the step functions, keeping state simple.

**[Answer]:** A

---

## Question 4: When the agent hits the 4-call limit
If the model hasn't given a text answer after 4 AI calls, should the agent:

**Options:**
- A) Return an empty reply ("") as the tests expect
- B) Return a fallback message like "I need more information"
- C) Return the last thing the model said, even if it was a tool call
- D) Other (please describe)

**Recommended:** A — The test `test_the_agent_stops_after_four_ai_calls` checks that `model.calls <= 4` and expects the agent to stop. The handler already has a fallback: if `result.get("reply")` is empty, it returns `FINANCE_TEAM_REPLY`.

**[Answer]:** A

---

## Question 5: Tool call error handling
If a tool call fails (raises an exception), should the agent:

**Options:**
- A) Pass the error back to the model in the tool_reply, let it see the error and respond
- B) Stop immediately and return the error as the reply
- C) Skip that tool and continue with other tool calls the model requested
- D) Other (please describe)

**Recommended:** A — The `model_tools.tool_reply()` already accepts `(tool_call, result_or_error)` tuples and formats errors for Gemini. Letting the model see the error and respond is the standard agent pattern.

**[Answer]:** A

---

## Question 6: Routing edge logic
After a tool step, should the edge always route back to the model step, or check the AI call limit first?

**Options:**
- A) Always route back to the model; let the model step check the limit and decide to end
- B) The edge checks the limit: if at 4 calls, route to END; otherwise route to model
- C) The tool step sets a flag if at limit, the edge reads that flag
- D) Other (please describe)

**Recommended:** B — Edges in LangGraph should contain routing logic. After tools run, the edge checks: if we've made 4 AI calls already, we're done (END). Otherwise, the model needs to process the tool results, so route back to the model step.

**[Answer]:** B

---

## Assumptions

1. **The guard runs synchronously:** `guard.refusal_for()` is a plain function (not async), called by `handler.handle()` before `run_with_mcp()`.

2. **The agent is async:** `agent.answer()` is `async def` because it calls async functions like `call_model()` and `call_tool()`.

3. **Staff IDs are case-insensitive:** The tests include both "E012" and "e012", so the guard should catch both.

4. **The asker's own ID in the message is allowed:** The test `test_the_guard_lets_through_no_id_or_the_askers_own` includes "Show me E017's claims" when E017 is asking, which should not be refused.

5. **LangGraph nodes must return the updated state:** Each step function receives the current state and returns a dict with the fields to update. LangGraph merges the returned dict into the state.

6. **The conversation starts with the user's text:** The agent begins with `[types.Content(role="user", parts=[types.Part(text=text)])]` as the conversation history.

7. **Tool results go in two places:** Each tool call's result goes into the `tool_results` list (for `handler.py` to extract citations) and also into the conversation as a tool_reply message (for Gemini to read).

8. **Token counting is cumulative:** Each AI call returns `usage_metadata`; the agent sums `input_tokens`, `output_tokens`, and `total_tokens` across all calls.
