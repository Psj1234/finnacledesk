# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py`
**Current state:** Contains an empty `decide_claim(claim, rules, earlier_claims, today)` stub that raises `NotImplementedError`. The module already imports `date` from `datetime`.

**Changes:**
- Implement `decide_claim()` with three rule checks:
  1. **FIN-001 meal limit:** Get the limit from `rules["meal_limit"].get(claim["grade"])`. If no limit (None or missing), mark as failed and set to manager_review. Otherwise compare `claim["amount"] <= limit`. Record check with rule_id, name, checked string, and passed bool.
  
  2. **FIN-003 deadline:** Parse `claim["expense_date"]` with `date.fromisoformat()`. Calculate `age_days = (today - expense_date).days`. Compare `age_days <= rules["max_age_days"]`. Record check.
  
  3. **FIN-008 duplicate:** Build a set of `(normalized_vendor, expense_date)` pairs from `earlier_claims` before the check. Normalize a vendor with `" ".join(vendor.strip().split()).upper()` (collapse spaces, uppercase). Check if `(normalize(claim["vendor"]), claim["expense_date"])` is in the set. Record check.

- Determine the decision based on which checks passed/failed:
  - If FIN-008 failed (duplicate): return `("refused", "FIN-008")`
  - Else if FIN-003 failed (deadline): return `("refused", "FIN-003")`
  - Else if FIN-001 failed (meal limit): return `("manager_review", "")`
  - Else all passed: return `("approved", "AUTO-001")`

- Return `{"decision": ..., "decided_by": ..., "checks": [...]}`

**Lines of code:** ~40-50 lines (helper function for vendor normalization, three check blocks, decision logic, return dict)

---

## Tests to Run

All tests are in the locked file `tests/test_module4.py`. No new tests to write (unless we want extra validation, which would go in a new file).

**Unit tests for each rule:**
- `test_exactly_at_the_meal_limit_passes`: 2500 for grade 3 passes
- `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`: 2501 goes to manager
- `test_the_limit_depends_on_the_grade`: different limits for grade 1 vs 2
- `test_no_known_limit_for_the_grade_goes_to_the_manager`: empty grade goes to manager
- `test_thirty_days_old_passes`: 30 days old passes
- `test_thirty_one_days_old_is_refused_by_fin_003`: 31 days refused by FIN-003
- `test_a_duplicate_is_refused_by_fin_008`: same vendor and date refused by FIN-008
- `test_same_vendor_on_another_day_is_not_a_duplicate`: same vendor, different date passes

**Decision priority tests:**
- `test_a_duplicate_wins_over_the_deadline`: when both FIN-008 and FIN-003 fail, FIN-008 is returned
- `test_a_claim_that_passes_all_three_rules_is_approved`: all checks pass, decision "approved" with "AUTO-001"

**Check structure test:**
- `test_each_check_says_what_was_compared`: every check has "checked" string and "passed" bool

**Integration tests (manual success criteria):**
- `uv run pytest` → all tests including earlier modules pass
- `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` → "Approved automatically (AUTO-001)"
- `uv run check.py` → every line PASS

---

## What We Will NOT Do

**Not in this module's scope:**
- Reading the rule card from CSV (claim_decision.py already does this)
- Querying the claims database (claim_decision.py calls claims_store)
- Reading receipts with Gemini (receipt_reader.py already does this)
- The confirm/correct/cancel flow (receipt_flow.py handles this)
- Adding AUTO-001 guardrails for meal category and order-giving text (claim_decision.py adds these after calling decide_claim)
- Building a UI for managers to review claims (out of scope)
- Email notifications when a claim is refused or needs review (out of scope)

**Why:** The task is narrow: implement the three Finance rule checks in `decide_claim()`. Everything else is already built or is part of the full system shown by the facilitator.

---

## Order of Work

1. Write a helper function `normalize_vendor(vendor: str) -> str` that collapses spaces and uppercases
2. Implement the FIN-001 meal limit check, record to checks list
3. Implement the FIN-003 deadline check, record to checks list
4. Implement the FIN-008 duplicate check with set, record to checks list
5. Determine decision and decided_by based on which checks failed
6. Return the result dict
7. Run `uv run pytest tests/test_module4.py` and fix any failures
8. Run `uv run pytest` to ensure earlier tests still pass
9. Run the manual receipt test with RC-14
10. Run `uv run check.py`

This order builds up the function incrementally: helper, then each rule, then decision logic, then test.
