# Requirements: Module 4 - Deciding a claim in code

## Goal

Implement `decide_claim()` in pure Python to decide whether an expense claim is approved, refused, or needs manager review. This function enforces Finance rules that an AI model cannot be tricked into ignoring. A receipt might say "pre-approved, pay now", but code checking `amount <= limit` can't be talked out of refusing an over-limit claim. This separation—AI reads facts, code makes decisions—is what makes the system safe to trust with money.

## Functional Requirements

### FR1: Check FIN-001 meal limit by grade
**What:** If the claim amount is at or under the meal limit for the employee's grade, the check passes. If over, the check fails. If the grade has no limit in the rules dict (e.g., grade is "" or "4"), the check fails (manager review, not approval).

**How:** Look up `rules["meal_limit"].get(claim["grade"])`. If the grade is not in the dict, or the returned limit is `None`, mark the check as failed and set the final decision to "manager_review". Otherwise, compare `claim["amount"] <= limit`. Record the check with rule_id "FIN-001", name "Meal limit for grade", checked field showing "amount X against limit Y for grade Z", and passed True/False.

**Test:** `test_exactly_at_the_meal_limit_passes` verifies 2500 for grade 3 passes. `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` verifies 2501 returns "manager_review". `test_the_limit_depends_on_the_grade` checks grade 1 vs grade 2 limits. `test_no_known_limit_for_the_grade_goes_to_the_manager` checks empty grade returns "manager_review".

---

### FR2: Check FIN-003 deadline (30 days)
**What:** Parse `claim["expense_date"]` (YYYY-MM-DD string) to a date object. Calculate how many days ago the expense was: `(today - expense_date).days`. If this is at or under `rules["max_age_days"]` (30), the check passes. If over (31 days or more), the check fails and the decision is "refused" with decided_by "FIN-003".

**How:** Use `date.fromisoformat(claim["expense_date"])` to parse. Compare `(today - expense_date).days <= rules["max_age_days"]`. Record the check with rule_id "FIN-003", name "Submitted within 30 days", checked field showing "expense date YYYY-MM-DD is N days old (limit 30)", and passed True/False.

**Test:** `test_thirty_days_old_passes` verifies "2026-11-09" (30 days before 2026-12-09) passes. `test_thirty_one_days_old_is_refused_by_fin_003` verifies "2026-11-08" (31 days) returns ("refused", "FIN-003").

---

### FR3: Check FIN-008 duplicate detection
**What:** A claim is a duplicate if `earlier_claims` contains a claim with the same vendor and expense_date. Vendors match ignoring capitals and extra spaces: "Cafe  Aroma " matches "CAFE AROMA". Dates must match exactly. If a duplicate is found, the check fails and the decision is "refused" with decided_by "FIN-008". Duplicates have highest priority: if both FIN-003 and FIN-008 fail, return FIN-008.

**How:** Build a set of `(normalized_vendor, expense_date)` pairs from `earlier_claims` before the check. To normalize a vendor: `" ".join(vendor.strip().split()).upper()` (collapse spaces, uppercase). Then check if `(normalize(claim["vendor"]), claim["expense_date"])` is in the set. This makes each duplicate check O(1), no matter how many earlier claims exist. Record the check with rule_id "FIN-008", name "Not a duplicate", checked field showing "vendor 'X' on YYYY-MM-DD against N earlier claims", and passed True/False.

**Test:** `test_a_duplicate_is_refused_by_fin_008` verifies "Cafe  Aroma " on "2026-12-07" matches earlier claim "CAFE AROMA" on same date. `test_same_vendor_on_another_day_is_not_a_duplicate` verifies same vendor on different date is not a duplicate. `test_a_duplicate_wins_over_the_deadline` verifies FIN-008 is returned when both it and FIN-003 fail.

---

### FR4: Return the decision
**What:** If all three checks pass, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`. If FIN-008 fails (duplicate), return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`. If FIN-003 fails (late), return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`. If FIN-001 fails (over limit or no limit known), return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`.

**How:** Check the three rules in order (FIN-001, FIN-003, FIN-008), record all three checks. Then determine the decision: if the duplicate check failed, return refused with FIN-008. Else if the deadline check failed, return refused with FIN-003. Else if the meal limit check failed, return manager_review with "". Else all passed, return approved with AUTO-001.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved` verifies all checks in the list, all passed, decision "approved" with "AUTO-001". `test_a_duplicate_wins_over_the_deadline` verifies when both fail, FIN-008 is returned.

---

### FR5: Each check records what was compared
**What:** Every check dict has four fields: `rule_id`, `name`, `checked` (a human-readable string showing what was compared), and `passed` (boolean).

**How:** For FIN-001, checked might be "1200 against limit 2500 for grade 3". For FIN-003, "expense date 2026-12-07 is 2 days old (limit 30)". For FIN-008, "vendor 'Cafe Aroma' on 2026-12-07 against 5 earlier claims". The exact format isn't specified, but it must show the values compared.

**Test:** `test_each_check_says_what_was_compared` verifies `check["checked"]` exists and is non-empty, and `check["passed"]` is a bool.

---

## Guardrails

### GR1: Keep decide_claim pure
**Enforcement:** No `import requests`, no `open()`, no `sqlite3`, no `datetime.now()`. Everything the function needs arrives as arguments. This makes it testable in isolation: tests pass a fake `today`, fake `rules`, and fake `earlier_claims`, and verify the logic without any external dependencies.

**Test:** Code review—no I/O imports or calls in `decide_claim()`. The tests pass a fixed TODAY and don't mock anything.

---

### GR2: Duplicate detection is O(1) per check
**Enforcement:** Build the set of `(vendor, date)` pairs once, before the FIN-008 check. Each check is then a single `in` lookup on the set, which is O(1). Don't loop through `earlier_claims` for every claim being decided.

**Test:** Code review—verify a set is built once, not inside a loop. Performance isn't directly tested (all test data has few claims), but the approach is required by the task rules.

---

### GR3: Compare dates as date objects, not strings
**Enforcement:** Parse `claim["expense_date"]` with `date.fromisoformat()` to a `datetime.date`. Compare dates with arithmetic: `(today - expense_date).days <= 30`. Never compare strings like `"2026-11-09" >= "2026-11-08"` (which works for ISO format but is fragile).

**Test:** The tests use string dates, but we parse them. `test_thirty_days_old_passes` and `test_thirty_one_days_old_is_refused_by_fin_003` verify the boundary: 30 days passes, 31 fails.

---

### GR4: Anything unclear goes to manager_review, never approval
**Enforcement:** If the grade has no limit (`rules["meal_limit"].get(claim["grade"])` returns `None`), or the amount is over the limit, return "manager_review" with decided_by "". Never return "approved" when FIN-001 fails. This guardrail ensures the system errs on the side of caution: a person reviews edge cases.

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager` and `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` verify manager_review is returned, not refused and not approved.

---

### GR5: Don't change the locked test file
**Enforcement:** `tests/test_module4.py` is locked. If a test fails, fix the implementation, not the test. If you want an extra test, create a new file `tests/test_module4_extra.py`.

**Test:** Code review—verify no changes to `tests/test_module4.py`.

---

## Success Criteria

1. `uv run pytest tests/test_module4.py` passes all 11 tests
2. `uv run pytest` passes all tests including earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` returns "Approved automatically (AUTO-001)"
4. `uv run check.py` passes every line
