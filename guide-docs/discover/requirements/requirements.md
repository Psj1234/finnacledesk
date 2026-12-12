# Requirements: Module 2 - RAG over the handbook

## Goal

Add retrieval-augmented generation (RAG) to FinnacleDesk so it answers finance questions from the company handbook instead of from Gemini's general knowledge. The finance team must be able to verify every answer, so the desk shows as sources only the rule IDs that the search actually found—never fabricated IDs like FIN-099.

## Functional Requirements

### FR1: Parse the handbook into searchable passages
**What:** Split the handbook markdown into 12 individual rule passages, each with its rule ID, title, text, and full content for embedding.

**How:** `split_into_rules()` uses the given `RULE_ID_PATTERN` regex (`### \*\*([A-Z]+-\d{3}) (.+?)\*\*`) to find each rule heading. A rule's text runs from the end of its heading to the start of the next heading (or end of document), with leading/trailing whitespace trimmed. Empty rules are included.

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` pass, confirming 12 rules with correct IDs, titles, and text boundaries.

### FR2: Find relevant passages by semantic similarity
**What:** Given a question, return the TOP_K (5) closest handbook passages, ranked by relevance, each with a similarity score from 0 to 1.

**How:** `search()` calls `embed_question()` to convert the question into a vector, queries the Chroma collection with that embedding, and calculates score = max(0, min(1, 1 - distance)) where distance is the cosine distance Chroma returns. All passages are returned regardless of score.

**Test:** `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` pass, confirming correct ordering, score calculation, and all required fields (rule_id, title, text, source, score).

### FR3: Show only verified rule IDs as sources
**What:** Extract rule IDs from Gemini's reply and return only those that the search actually found, in the order the reply first mentions them, deduplicated.

**How:** `found_rule_ids()` uses the `RULE_ID` regex pattern (`\b[A-Z]+-\d{3}\b`) to find all rule IDs in the reply, filters to keep only IDs present in the passages list, and preserves first-mention order with deduplication.

**Test:** `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` pass, confirming fabricated IDs like FIN-099 never appear in citations.

## Guardrails

### GR1: No rule text leakage between passages
**Enforcement:** `split_into_rules()` stops each rule's text at the next heading, so FIN-001's text never includes FIN-003's content.

**Test:** `test_each_rule_has_its_id_title_and_text` verifies "FIN-003" does not appear in FIN-001's text field.

### GR2: Never cite unfound rule IDs
**Enforcement:** `found_rule_ids()` filters the reply's IDs against the passages list. If the search didn't return FIN-099, that ID is never included in the citations array.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source` verifies a reply mentioning FIN-099 produces citations with only FIN-001 when only FIN-001 was found by search.

### GR3: Keep API keys out of version control
**Enforcement:** Keys stay in `.env` (already gitignored). Never read, print, or search `.env` contents.

**Test:** At Finish stage, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files. No output means no keys in code.

### GR4: Preserve given code and dependencies
**Enforcement:** Don't modify `handler.py`, `open_collection()`, `embed_question()`, the download/embedding logic in `build_index.py`, or the locked tests. Keep `chromadb==1.5.9` as pinned.

**Test:** Code review before commit. Only `split_into_rules()`, `search()`, and `found_rule_ids()` are changed from their `raise NotImplementedError` stubs.

## Success Criteria

1. `uv run pytest tests/test_module2.py` shows all tests passed (live test skipped)
2. `uv run build_index.py` ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 in its citations array
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. `uv run check.py` passes every line
