# Code Generation Plan: Module 2

## Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule heading matches with their positions
- [x] Extract rule_id (match.group(1)) and title (match.group(2)) from each match
- [x] Calculate text boundaries: start = end of heading line, end = start of next heading or end of document
- [x] Extract and strip text for each rule
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Return list of dicts with rule_id, title, text, full_content

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question embedding vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query collection with query_embeddings=[embedding], n_results=TOP_K
- [x] Extract distances and metadatas from query results
- [x] For each result, calculate score = max(0.0, min(1.0, 1.0 - distance))
- [x] Build passage dict with rule_id, title, text, source from metadata, and calculated score
- [x] Return list of passages (already in best-first order from Chroma)

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] Build a set of passage_ids from [p["rule_id"] for p in passages] for O(1) lookup
- [x] Create empty result list and seen set for deduplication
- [x] Iterate through found IDs: if ID in passage_ids and not in seen, add to result and mark seen
- [x] Return filtered, deduplicated list preserving first-mention order

### Step 4: Run unit tests
- [x] Run `uv run pytest tests/test_module2.py` and verify all tests pass (live test skipped)

### Step 5: Build the index
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"

### Step 6: Test meal question integration
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001 in the citations array

### Step 7: Test fabricated rule rejection
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 appears (confidence level should be "unsure")

### Step 8: Run code quality checks
- [x] Run `uv run check.py` and verify every line passes
