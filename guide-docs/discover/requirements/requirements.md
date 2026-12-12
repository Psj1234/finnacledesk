# Requirements - Module 1: The Gemini Call

## Goal

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can reliably ask Gemini questions and accurately track the cost of each answer.

## Functional Requirements

### FR1: Call Gemini with the question and instruction
Create a Gemini client with the API key from the environment variable `GEMINI_API_KEY`, and call `client.models.generate_content()` passing:
- `model=MODEL_NAME` (the constant already defined)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (tells Gemini how to behave)

**Test:** The test `test_it_sends_the_question_and_the_instruction` checks that the fake client receives the model name, the question text, and the system instruction in the config.

### FR2: Return the answer text with real token counts
Extract the answer from the response's `text` attribute (use an empty string if `text` is missing). Read the token counts from `response.usage_metadata`: `prompt_token_count` becomes `input_tokens`, `candidates_token_count` becomes `output_tokens`, and `total_token_count` becomes `total_tokens`. Return a dict with `reply`, `usage_metadata`, and `duration`.

**Test:** The test `test_it_returns_the_real_token_counts` checks that the returned dict has `usage_metadata` with `input_tokens: 12`, `output_tokens: 5`, `total_tokens: 17` (the values the fake client provides). The test `test_it_returns_the_answer` checks the `reply` key contains the response text.

### FR3: Retry on failure, up to 3 attempts
If the Gemini call raises any exception (network error, timeout, overload), wait and try again. Use exponential backoff: wait 1 second before the second attempt, 2 seconds before the third. Stop after 3 attempts total. Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** The test `test_a_failure_is_retried` gives the fake client a plan of one failure then success, and checks that it was called twice. The test `test_it_gives_up_after_three_attempts` gives five failures and checks that the function stops after exactly 3 calls.

### FR4: Raise GeminiAPIError after all retries fail
If all 3 attempts raise exceptions, catch the final exception and raise `GeminiAPIError` with a short message like "Gemini API unavailable after 3 attempts". The handler in `handler.py` will turn this into a friendly reply for the employee.

**Test:** The test `test_it_gives_up_after_three_attempts` expects a `GeminiAPIError` to be raised when all attempts fail.

### FR5: Measure and return total duration
Record the time when the function starts, and again when it finishes (whether success or failure). Return the difference in seconds as the `duration` field. This includes all retry attempts and waits, giving an accurate picture of how long the employee waited.

**Test:** The test `test_it_reports_how_long_the_call_took` checks that `duration` is a number >= 0.

## Guardrails

### GR1: The API key never leaves the environment
The key is read from `os.getenv("GEMINI_API_KEY")` and passed directly to `genai.Client()`. It must never be printed to the console, written to a log file, or included in any file in the repository.

**How code enforces it:** The function reads the key once from the environment and uses it immediately in the client constructor. No `print()` or `logger.info()` statements log the key. At the Finish stage, we run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files to confirm no key pattern appears.

### GR2: Token counts are always real, never estimated
The returned `usage_metadata` dict contains only the counts read from `response.usage_metadata`. The function never calculates, estimates, or invents token counts.

**How code enforces it:** The code reads `prompt_token_count`, `candidates_token_count`, and `total_token_count` directly from the response object and returns them in the dict. No calculations or fallback values are used.

### GR3: The given structure stays unchanged
The imports, `MODEL_NAME`, `GeminiAPIError`, and the `@traceable` decorator above `call_gemini()` remain exactly as given. The locked test file `tests/test_module1.py` is not modified. Only the body of `call_gemini()` changes.

**How code enforces it:** We write code only inside the function body, leaving everything else untouched. The checklist at Code and test run confirms the given files are unchanged.

## Testing Summary

- **Unit tests:** `uv run pytest tests/test_module1.py` passes all 7 tests (the live test is skipped by default)
- **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with real token counts > 0 in the usage section
- **Full validation:** `uv run check.py` passes all checks, including calling the real Gemini API
- **Key safety:** The staged file check finds no API key patterns in any committed code
