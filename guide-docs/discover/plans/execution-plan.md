# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of `call_gemini(message_text, system_instruction)` function.

**What stays the same:** The imports, `MODEL_NAME` constant, `GeminiAPIError` class, and the `@traceable` decorator line above the function.

**Implementation order:**
1. Add the `@retry` decorator from tenacity above the function (below `@traceable`)
2. Record start time for duration measurement
3. Create Gemini client with API key from environment
4. Call `client.models.generate_content()` with model, contents, and config
5. Extract text from response (use empty string if missing)
6. Read token counts from `response.usage_metadata`
7. Calculate duration
8. Return dict with `reply`, `usage_metadata`, and `duration`
9. Wrap retry logic to catch final failure and raise `GeminiAPIError`

## Tests to Run

### Unit tests
Run `uv run pytest tests/test_module1.py` - all 7 tests must pass:
- `test_it_returns_the_answer` - checks the reply text is returned
- `test_it_returns_the_real_token_counts` - validates token counts match the response
- `test_it_sends_the_question_and_the_instruction` - confirms correct parameters sent to Gemini
- `test_it_reports_how_long_the_call_took` - checks duration is a positive number
- `test_a_failure_is_retried` - verifies retry happens after first failure
- `test_it_gives_up_after_three_attempts` - confirms exactly 3 attempts before giving up
- `test_live_gemini_answers` - skipped (only runs when RUN_LIVE=1 is set)

### Integration tests
1. Run `uv run ask.py "What is FinnacleDesk?" --as E012` - must print a reply with usage showing token counts > 0
2. Run `uv run check.py` - all 7 checks must pass, including the real Gemini API call

### Chat page test
Not needed for this module - the handler and server already work, they just need a working `call_gemini()` function.

## What We Will Not Do

- **Not changing any other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/` directory, and the test file are all working and locked.
- **Not adding new features:** Only filling the function body as specified. No conversation history handling (that's Module 3), no image support, no caching, no cost calculation beyond token counts.
- **Not creating extra test files:** The existing tests cover all requirements. If we discover a gap during coding, we can add a test file then.
- **Not modifying library versions:** `pyproject.toml` stays as given.
- **Not touching the LangSmith decorator:** The `@traceable` line is given and working; we just return a dict with the right structure.

## Work Estimate

This is one small unit of work: filling one function body with about 20-25 lines of code. The tenacity library handles the retry logic, so we write the core Gemini call and wrap it with error handling.
