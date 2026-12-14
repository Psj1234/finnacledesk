# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Module 1:
        The architecture has 4 runtime layers: the chat page, the FastAPI server main.py, handle handler.py validation, and call_gemini gemini_client.py.
Keeping each layer separate lets the web UI and CLI share the exact same handle logic and isolates the Gemini.
Module 3a:
 The claims tool runs inside the MCP server instead of the main app so it can read the caller's ID from request metadata, keep each employee's claims private, and be tested on its own. Module 3b: handle() checks the request and runs the pre-AI guard before handing off to a simple agent loop that talks to Gemini and runs MCP tools, and I wouldn't add a heavy agent framework since a plain loop is much easier to debug and control. Module 6: The eval suite runs scenarios through handle() in replay mode using saved model recordings so CI can test the whole system without live API calls, and I wouldn't run live model calls in CI because they cost money, run slower, and aren't deterministic.
2. Module 2: I check the rule IDs quoted in the reply against the handbook passages returned by the search to make sure the answer actually comes from the real rules. The system also filters out any rule IDs that weren't in the search results, so a made-up ID like FIN-099 never shows up as a source. Automated evals aren't in this version yet, so for now it also attaches a confidence level based on how well the cited rules matched. Module 6: The eval suite runs scenarios against a temporary database and automatically checks expected decisions, cited rule IDs, hallucination rates, and data privacy, failing immediately on any wrong approval or leaked employee data.
3. Module 3a:
 The agent is not allowed to look up another employee's claims, which is enforced by giving the claims tool no input parameters at all and reading the caller's ID only from the desk's request metadata. Module 3b: The agent cannot answer requests about another employee or loop endlessly, which is enforced by refusing messages naming another staff ID before any AI call happens and capping the agent loop at four AI calls. Module 4: The AI is only allowed to read the receipt photo and cannot approve, reject, or decide a claim, which is enforced by running all policy rules, limits, and checks in python code. Module 5: The agent cannot approve or reject claims that need review, which is enforced by requiring a human manager to use an expiring HMAC-signed link using a secret key the model never sees and an first-click wins database update.
4. Module 1:
        call_gemini makes 3 attempts with backoff of (1–4 seconds), then raises GeminiAPIError. handle catches it and returns a message with an error step and no usage field.
5. Module 1:
       Only message texts are sent to Gemini in call_gemini. employee_id, name, history, and image are never sent. API keys are loaded from .env and kept out of prompts or logs.
Module 3a:
 Only the signed-in employee's own claims are sent to the model after filtering by the metadata caller ID, which is safe because no other employee's data is ever exposed and identity is never taken from the message.
6. Module 2:
The system mainly relies on ChromaDB vector similarity search to match user questions to handbook rules by meaning. It also uses a simple Python set with regex to quickly filter out any made-up rule IDs the model might mention. It also uses exponential backoff in call_gemini to retry failed API calls up to three times with a short growing wait so temporary glitches don't break the reply. Module 3b: The agent relies on a cyclic state graph with a model step, a tool step, and a conditional edge, because it lets the model decide when to call tools and when to stop while cleanly tracking conversation state and the four-call limit. Module 4: It relies on a hash set of normalized vendor-and-date pairs from earlier claims and dictionary lookups for grade limits, so duplicate checks and rule evaluations happen in a single fast lookup without scanning every past claim. Module 5: It relies on HMAC-SHA256 with constant-time signature comparison to keep approval links tamper-proof without timing leaks, and a conditional database update so only the first click can record a decision.
7. Module 1:
      each answer makes 1 AI call and call_gemini records duration and metadata (input tokens, output tokens, total tokens), which handle returns in steps and usage to display under the reply. Dollar cost is tracked in LangSmith.Module 3a: The claims tool itself uses zero AI tokens and runs in milliseconds since it just reads and filters a CSV, with only a small overhead from starting a fresh MCP session per request Module 3b:
 An answer usually takes two or three AI calls, one to decide which tool to run and another to turn the tool results into a reply, which multiplies the token cost and adds a few seconds of latency compared to a single call. Module 4: Reading a receipt photo takes one AI vision call with image tokens and a couple seconds of latency, while confirming, correcting, and deciding the claim run in plain Python with zero tokens and instant response. Module 6: The eval report totals the AI calls and tokens across all cases to estimate the run's cost and shows the median recorded latency per case, while replay mode itself runs in CI at zero live cost.
8. Module 1:
     In Module 1, the LangSmith and GeminiAPIError were given, while call_gemini, handle, main.py and other files were built, with planning notes.
Module 2:
     We added build_index.py and handbook_search.py for ChromaDB search and filtering out fake rule ids, and updated handle to pass handbook passages to the model and return confidence scores. Module 3a:
 I built the get_my_expense_claims tool inside the given MCP server to return only the authenticated employee's claims newest first, and verified it against the locked tests and checklist before tagging. Module 3b:
 Using the given handler and tool helpers, I built the pre-AI guard to block other employees' staff IDs and the LangGraph agent loop that lets the model call tools up to a four-call limit before replying. Module 4: Using the given receipt reader, confirmation flow, and decision wrapper, I built the claim-decision logic that evaluates the meal limit, deadline, and duplicate rules in plain Python. Module 5: Using the given approval pages and secret-key setup, I built the token signing, constant-time verification with expiry checks, and first-click-wins database update logic. Module 6: Using the given eval runner, replay recordings, and CI setup, I added the normal and hidden-instruction receipt eval scenarios and verified that all 14 evals and tests pass in replay mode.