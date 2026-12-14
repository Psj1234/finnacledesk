# Code Generation Plan: Module 4

## Step 1: Write vendor normalization helper function
- [x] Define `def _normalize_vendor(vendor: str) -> str:` above `decide_claim()`
- [x] Strip the vendor string with `.strip()`
- [x] Split by whitespace with `.split()` (splits on any whitespace, collapses multiple spaces)
- [x] Join with single space: `" ".join(vendor.strip().split())`
- [x] Convert to uppercase with `.upper()`
- [x] Return the normalized string
- [x] Example: `"Cafe  Aroma "` → `"CAFE AROMA"`

**Why a helper:** We normalize once when building the duplicate set, and once for the claim being checked. A helper avoids repeating the normalization logic.

---

## Step 2: Initialize the checks list and parse expense_date
- [x] At the start of `decide_claim()`, create empty list: `checks = []`
- [x] Parse the expense date: `expense_date = date.fromisoformat(claim["expense_date"])`
- [x] This converts the string "2026-12-07" to `date(2026, 12, 7)` for date arithmetic

**Why parse early:** Both FIN-003 and FIN-008 need the date as a date object, so parse once at the start.

---

## Step 3: Implement FIN-001 meal limit check
- [x] Get the meal limit for the employee's grade: `limit = rules["meal_limit"].get(claim["grade"])`
- [x] If `limit is None` (grade not in dict or empty string key):
  - Set `fin001_passed = False`
  - Set `checked_text` to something like `"grade '{claim['grade']}' has no known meal limit"`
- [x] Else:
  - Compare `claim["amount"] <= limit`
  - Set `fin001_passed = (claim["amount"] <= limit)`
  - Set `checked_text` to `f"{claim['amount']} against limit {limit} for grade {claim['grade']}"`
- [x] Append to checks: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": checked_text, "passed": fin001_passed}`

**Key point:** If the limit is missing, the check fails but we don't return "refused"—we return "manager_review" later.

---

## Step 4: Implement FIN-003 deadline check
- [x] Calculate age in days: `age_days = (today - expense_date).days`
- [x] Get max age: `max_age = rules["max_age_days"]`
- [x] Compare: `fin003_passed = (age_days <= max_age)`
- [x] Build checked text: `f"expense date {claim['expense_date']} is {age_days} days old (limit {max_age})"`
- [x] Append to checks: `{"rule_id": "FIN-003", "name": "Submitted within deadline", "checked": checked_text, "passed": fin003_passed}`

**Key point:** 30 days old means `age_days == 30`, which passes. 31 days old (`age_days == 31`) fails.

---

## Step 5: Build duplicate detection set from earlier_claims
- [x] Create a set comprehension: `earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`
- [x] This builds the set once, with normalized vendors and date strings
- [x] Example: if earlier_claims has `{"vendor": "CAFE AROMA", "expense_date": "2026-12-07"}`, the set contains `("CAFE AROMA", "2026-12-07")`

**Why a set:** Checking if `(vendor, date)` is in a set is O(1). If we looped through earlier_claims for each check, it would be O(n).

---

## Step 6: Implement FIN-008 duplicate check
- [x] Normalize the claim's vendor: `normalized_vendor = _normalize_vendor(claim["vendor"])`
- [x] Create the tuple: `claim_key = (normalized_vendor, claim["expense_date"])`
- [x] Check if it's in the set: `fin008_passed = (claim_key not in earlier_set)`
- [x] Build checked text: `f"vendor '{claim['vendor']}' on {claim['expense_date']} against {len(earlier_claims)} earlier claims"`
- [x] Append to checks: `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": checked_text, "passed": fin008_passed}`

**Key point:** The check passes if the claim is NOT in the set (not a duplicate). It fails if the claim IS in the set (is a duplicate).

---

## Step 7: Determine decision and decided_by
- [x] Check failures in priority order (duplicate > deadline > meal limit):
  - If `not fin008_passed`: return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
  - Elif `not fin003_passed`: return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
  - Elif `not fin001_passed`: return `{"decision": "manager_review", "decided_by": "", "checks": checks}`
  - Else all passed: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`

**Key point:** The order matters. If both FIN-008 and FIN-003 fail, we return FIN-008 (the test `test_a_duplicate_wins_over_the_deadline` verifies this).

---

## Step 8: Remove the NotImplementedError
- [x] Delete the line `raise NotImplementedError("Module 4: fill in decide_claim()")`
- [x] The function now returns a result dict instead of raising

---

## Step 9: Review the implementation
- [x] Verify the function has no I/O (no open, no requests, no database calls)
- [x] Verify dates are compared as date objects, not strings
- [x] Verify duplicate detection uses a set built once
- [x] Verify all three checks are recorded in order: FIN-001, FIN-003, FIN-008
- [x] Verify the decision logic matches the requirements

**Common mistakes to avoid:**
1. Don't compare dates as strings (`"2026-11-09" >= "2026-11-08"` works but is fragile)
2. Don't loop through earlier_claims for each check—build the set once
3. Don't return "approved" when FIN-001 fails—return "manager_review"
4. Don't skip recording a check—all three go in the checks list
5. Don't forget to normalize vendors for both the set and the claim

---

## Testing order

After implementing:
1. Run `uv run pytest tests/test_module4.py::test_a_claim_that_passes_all_three_rules_is_approved` first (the happy path)
2. Run each individual test to verify each rule
3. Run the full test suite: `uv run pytest tests/test_module4.py`
4. Run all tests: `uv run pytest`
5. Run the manual receipt test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`
6. Run code quality: `uv run check.py`
