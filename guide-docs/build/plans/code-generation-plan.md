# Code Generation Plan - Module 1

## Steps

### Step 1: Add retry decorator and start timing
- [x] Import `retry` from tenacity at the top (already imported, verify it's there)
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator above the function body (below the existing `@traceable` line)
- [x] Add `start_time = time.time()` as the first line in the function body

### Step 2: Create Gemini client and call the API
- [x] Create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Build the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Wrap this in a try-except block to catch exceptions after retries are exhausted

### Step 3: Extract the response text
- [x] Get the text: `reply_text = getattr(response, 'text', '')` (safely handles missing text attribute)
- [x] Alternative: use `response.text if hasattr(response, 'text') else ''`

### Step 4: Extract token counts from usage_metadata
- [x] Read the usage metadata: `usage = response.usage_metadata`
- [x] Build the usage dict with the three counts:
  - `input_tokens: usage.prompt_token_count`
  - `output_tokens: usage.candidates_token_count`
  - `total_tokens: usage.total_token_count`

### Step 5: Calculate duration and return result
- [x] Calculate elapsed time: `duration = time.time() - start_time`
- [x] Return the dict with three keys: `reply`, `usage_metadata`, `duration`

### Step 6: Handle final failure after retries
- [x] In the except block (after all retries exhausted), catch `Exception as e`
- [x] Raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`
- [x] Note: The retry decorator automatically tries 3 times, so when we reach the except block, all retries have already happened

### Step 7: Verify the structure
- [x] Check that the `@traceable` decorator line is still above `@retry` and unchanged
- [x] Check that imports, MODEL_NAME, and GeminiAPIError are unchanged
- [x] Check that no API key is printed or logged

## Implementation Note

The tenacity `@retry` decorator will automatically retry the entire function body when an exception is raised. The pattern is:

```python
@traceable(...)  # given, stays as-is
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
def call_gemini(message_text: str, system_instruction: str) -> dict:
    start_time = time.time()
    
    try:
        # Steps 2-5: client creation, API call, extract text and tokens, return
    except Exception as e:
        # Step 6: raise GeminiAPIError after retries exhausted
```

The decorator handles the retry logic - we just write the function body that either succeeds or raises an exception. When an exception is raised, tenacity retries automatically with the exponential backoff we specified.
