# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()` implementation
**What:** Fill the function that splits the handbook markdown into 12 rule passages.

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from end of heading to start of next heading (or end of document)
- Return list of dicts with rule_id, title, text, and full_content fields

**Why this file:** `build_index.py` already downloads, cleans, and embeds the handbook. Only the splitting logic is missing.

### 2. `handbook_search.py` - Add `search()` implementation
**What:** Fill the function that finds the TOP_K closest passages for a question.

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query the collection with the embedding, requesting TOP_K results
- For each result, calculate score = max(0, min(1, 1 - distance))
- Build passage dicts with rule_id, title, text, source from metadata, plus score
- Return passages in best-first order

**Why this file:** `handbook_search.py` is the shared search module for both the desk and (in Module 3) the MCP server.

### 3. `handbook_search.py` - Add `found_rule_ids()` implementation
**What:** Fill the function that filters rule IDs from Gemini's reply to only those the search found.

**Changes:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Build a set of rule IDs from the passages list for fast lookup
- Iterate through found IDs in order, keeping only those in the passages set
- Deduplicate while preserving first-mention order
- Return filtered list

**Why this file:** Same module as `search()`. Both functions work together to ensure only verified IDs become citations.

## Tests to Run

### Unit tests (no key needed)
- `uv run pytest tests/test_module2.py` - All module 2 tests (live test skipped)

### Integration tests (require key and index)
- `uv run build_index.py` - Build the index, verify "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` - Verify FIN-001 citation
- `uv run ask.py "What does rule FIN-099 say?" --as E012` - Verify no FIN-099 citation

### Code quality
- `uv run check.py` - Linting and formatting checks

## What We Will Not Do

- **No changes to handler.py:** The message handling and citation filtering logic is already complete
- **No changes to given helpers:** `open_collection()` and `embed_question()` work as-is
- **No changes to download/embedding:** The handbook download and Gemini embedding calls stay unchanged
- **No changes to locked tests:** `tests/test_module2.py` is locked; extra tests go in a new file
- **No new dependencies:** All needed packages are already pinned
- **No filtering by score threshold:** All TOP_K passages go to Gemini regardless of score
- **No automatic index rebuild:** The desk warns if index is missing but doesn't auto-rebuild

## Order of Work

1. Implement `split_into_rules()` in `build_index.py`
2. Implement `search()` in `handbook_search.py`
3. Implement `found_rule_ids()` in `handbook_search.py`
4. Run all tests and verify success criteria
