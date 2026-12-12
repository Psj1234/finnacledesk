# Requirement Verification Questions: Module 2

## Questions

### Q1: Score threshold for showing passages to Gemini
When we search the handbook and find the TOP_K closest passages (5 by default), should we filter out very weak matches (for example, passages with a score below 0.3) before giving them to Gemini, or give Gemini all 5 passages regardless of their scores?

**Options:**
- A. Give Gemini all TOP_K passages, regardless of score (Recommended)
- B. Filter out passages below a threshold (e.g., 0.3) before sending to Gemini
- C. Dynamically adjust based on the best score
- D. Other (please describe)

**Recommendation:** A. Give Gemini all passages. The LLM can decide what is relevant. Filtering may remove useful context, and the threshold would be arbitrary.

[Answer]: A

---

### Q2: How to handle when Gemini cites a rule multiple times
If the reply mentions "FIN-001" three times, should `found_rule_ids()` return it once (deduplicated list) or three times (preserving count)?

**Options:**
- A. Return each rule ID only once, in order of first mention (Recommended)
- B. Return each rule ID as many times as the reply mentions it
- C. Return based on frequency (most mentioned first)
- D. Other (please describe)

**Recommendation:** A. Each ID once. Citations are sources, not counts. The desk shows each source once.

[Answer]: A

---

### Q3: Handling empty or whitespace-only text in a rule
If the handbook has a rule heading (e.g., "### **FIN-999 Reserved**") but no text before the next heading, should `split_into_rules()` include it with empty text, or skip it?

**Options:**
- A. Include the rule with empty or whitespace-only text (Recommended)
- B. Skip rules with no text
- C. Log a warning and skip
- D. Other (please describe)

**Recommendation:** A. Include it. The handbook structure determines what is indexed. If a rule exists in the document, it should exist in the index, even if empty.

[Answer]: A

---

### Q4: Case sensitivity for rule ID matching
Should `found_rule_ids()` match rule IDs in a case-insensitive way (e.g., "fin-001" matching "FIN-001"), or require exact case?

**Options:**
- A. Exact case match only: "FIN-001" matches, "fin-001" does not (Recommended)
- B. Case-insensitive: "fin-001" and "FIN-001" both match
- C. Normalize to uppercase before matching
- D. Other (please describe)

**Recommendation:** A. Exact case. The pattern is `[A-Z]+-\d{3}`, which defines uppercase. Gemini returns proper IDs, and the handbook uses uppercase consistently.

[Answer]: A

---

### Q5: What to return when search finds no passages
If the handbook index is empty or Chroma returns no results (unlikely but possible), should `search()` return an empty list or raise an error?

**Options:**
- A. Return an empty list (Recommended)
- B. Raise a specific exception
- C. Log a warning and return empty list
- D. Other (please describe)

**Recommendation:** A. Return an empty list. The handler already checks if passages is empty and handles that gracefully.

[Answer]: A

---

### Q6: Score rounding for display
The score is "1 minus cosine distance, kept between 0 and 1". Should the raw score be kept as a float, or rounded to a specific precision (e.g., 2 decimal places)?

**Options:**
- A. Keep full float precision in search results; handler rounds for display (Recommended)
- B. Round to 2 decimal places in search()
- C. Round to 3 decimal places in search()
- D. Other (please describe)

**Recommendation:** A. Keep full precision. The handler already rounds to 2 decimals when building the response. Don't lose precision early.

[Answer]: A

---

## Assumptions

1. **The handbook structure is stable**: Each rule starts with a heading that matches `RULE_ID_PATTERN` (e.g., "### **FIN-001 Meals**"). A rule's text runs from the end of its heading to the start of the next heading or end of document.

2. **Chroma returns cosine distance**: The collection was created with `metadata={"hnsw:space": "cosine"}`, so Chroma's query results include cosine distance values between 0 and 2 (where 0 means identical, 2 means opposite).

3. **The given helpers are correct**: `open_collection()`, `embed_question()`, and the embedding/storing logic in `build_index.py` work as documented and don't need changes.

4. **Rule IDs in replies follow the pattern**: When Gemini cites a rule, it uses the exact format from the handbook (e.g., "FIN-001", not "fin-001" or "FIN 001").

5. **TOP_K is sufficient**: Returning the 5 closest passages gives Gemini enough context to answer most questions without overwhelming the prompt.

6. **No multimodal content**: The handbook is text only, and questions are text only. No images or other media need handling.
