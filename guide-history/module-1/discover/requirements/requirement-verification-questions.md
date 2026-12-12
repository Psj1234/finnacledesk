# Requirements Verification Questions - Module 1

Please answer each question by writing your choice (A, B, C, D, or Other) on the `[Answer]:` line.

---

## Question 1: Retry behavior on transient errors

When Gemini returns a temporary error like "503 The model is overloaded", how should the retry behave?

A. Retry immediately up to 3 times with no delay  
B. Retry with an exponential backoff: wait 1 second, then 2 seconds, then 4 seconds (3 attempts total)  
C. Retry once after 5 seconds, then give up  
D. Never retry, raise GeminiAPIError immediately  
Other (please describe):

**Recommended: B** - Exponential backoff is the standard pattern for handling overload errors, giving the service time to recover without hammering it.

[Answer]: B

---

## Question 2: What counts as a "failed attempt"?

Which errors should trigger a retry?

A. Only HTTP 503 errors  
B. Any exception raised by the Gemini client (network errors, timeouts, rate limits, etc.)  
C. Only errors with "overload" in the message  
D. HTTP 429, 500, 502, 503, 504 only  
Other (please describe):

**Recommended: B** - The tests use a generic RuntimeError, and real network calls can fail in many ways (timeouts, DNS issues, temporary API problems). Retrying any exception is the most reliable approach.

[Answer]: B

---

## Question 3: Empty response handling

If Gemini returns a response object but the `text` attribute is empty or missing, what should `call_gemini()` return?

A. Return `{"reply": ""}` with the token counts  
B. Raise GeminiAPIError("Empty response from Gemini")  
C. Return `{"reply": "No answer available"}` with the token counts  
D. Retry the call, treating it as a failure  
Other (please describe):

**Recommended: A** - An empty response isn't necessarily an error (the model might legitimately have nothing to say). The tests expect `reply` to be an empty string when there's no text, and the handler can decide how to present it.

[Answer]: A

---

## Question 4: Duration measurement

The function must return how long the call took. What should this measure?

A. Only the time for the successful Gemini API call  
B. The total time including all retry attempts and waits  
C. Only the network time, excluding Python processing  
D. The time from function entry to function exit  
Other (please describe):

**Recommended: B** - The duration should reflect the total time the caller waited, including retries. This gives an honest picture of the user experience and helps with performance monitoring.

[Answer]: B

---

## Question 5: Token count source

Where should the token counts come from?

A. Calculate them by counting words or characters in the message and reply  
B. Use a tokenizer library to estimate them  
C. Read them directly from the response's `usage_metadata` fields  
D. Use a fixed estimate (e.g., 10 tokens per message)  
Other (please describe):

**Recommended: C** - The task explicitly requires reading the real counts from `usage_metadata`. Estimating or calculating token counts would give inaccurate cost data, which defeats the purpose of tracking usage.

[Answer]: C

---

## Question 6: Error message on final failure

After 3 failed attempts, what message should the GeminiAPIError contain?

A. The full traceback and exception details from the last attempt  
B. A short message like "Gemini API unavailable after 3 attempts"  
C. The original exception message from the first failure  
D. A generic message: "AI service error"  
Other (please describe):

**Recommended: B** - A short, clear message is enough. The handler turns it into a user-friendly reply, and detailed exception info would clutter logs without helping the employee.

[Answer]: B

---

## Assumptions

Based on the task description and existing code, I'm assuming:

1. The tenacity library's decorators will handle the retry logic (applying `@retry` with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`).

2. The `@traceable` decorator from LangSmith will read the `usage_metadata` key from the returned dict automatically.

3. The function should not log the API key or the full request/response content, only high-level events like "Calling Gemini" or "Retry attempt".

4. If the response has multiple candidates, we'll use the first candidate's text (this is Gemini's standard behavior).

5. The environment variable `GEMINI_API_KEY` is guaranteed to exist in `.env` when the function runs (the setup check validates this).

Please confirm these assumptions are correct, or let me know if any need adjustment.
