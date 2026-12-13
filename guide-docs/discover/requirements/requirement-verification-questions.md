# Requirement Verification Questions: Module 4

## Question 1: Vendor normalization for duplicate detection
When comparing vendors, should we normalize by:

**Options:**
- A) Convert to uppercase and collapse multiple spaces to single spaces: "Cafe  Aroma " → "CAFE AROMA"
- B) Remove all spaces entirely: "Cafe Aroma" → "CAFEAROMA"
- C) Use casefold() for international characters: "café" matches "CAFÉ"
- D) Other (please describe)

**Recommended:** A — The docstring says "ignoring capitals and extra spaces" with the example "Cafe  Aroma" matching "CAFE AROMA". This means uppercase + collapsing spaces. The `.upper()` method is sufficient for the test data, and `.split()` + `.join()` collapses spaces.

**[Answer]:** A

---

## Question 2: Order of rule checking
The docstring lists the rules "in this order: FIN-001, FIN-003, FIN-008". Should we:

**Options:**
- A) Check all three rules always, record all checks, but return the first failure (or approval if all pass)
- B) Stop at the first failure and don't check the remaining rules
- C) Check duplicates (FIN-008) first since it's fastest, then deadline, then meal limit
- D) Other (please describe)

**Recommended:** A — The test `test_a_duplicate_wins_over_the_deadline` shows that when both FIN-008 and FIN-003 fail, FIN-008 is returned as `decided_by`. This means duplicates take precedence. But the test `test_a_claim_that_passes_all_three_rules_is_approved` checks `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`, meaning all three checks are recorded. So: check all three in order, record all, but return the first failure (with duplicates having highest priority).

**[Answer]:** A

---

## Question 3: Date comparison for the deadline check
When checking if a claim is within 30 days, should we:

**Options:**
- A) Parse expense_date to datetime.date, calculate (today - expense_date).days, pass if <= 30
- B) Use date arithmetic and pass if expense_date >= (today - timedelta(days=30))
- C) Both are equivalent; choose the clearer one
- D) Other (please describe)

**Recommended:** C (using A) — The test shows expense_date "2026-11-09" (30 days before TODAY of 2026-12-09) passes, and "2026-11-08" (31 days before) fails. `(today - expense_date).days <= max_age_days` is clearest. We need to parse the string "2026-12-07" to date(2026, 12, 7) using `date.fromisoformat()`.

**[Answer]:** C

---

## Question 4: What if the grade has no limit in the rules?
If `claim["grade"]` is "4" (not in `rules["meal_limit"]`), or empty string "", should we:

**Options:**
- A) Return "manager_review" with decided_by ""
- B) Treat it as a failed FIN-001 check and return "refused" with "FIN-001"
- C) Assume an infinite limit (always pass FIN-001)
- D) Other (please describe)

**Recommended:** A — The test `test_no_known_limit_for_the_grade_goes_to_the_manager` checks `decide(claim(grade=""))["decision"] == "manager_review"`. The docstring says "anything not clearly fine goes to a person, never to approval". No known limit means we can't decide, so manager review.

**[Answer]:** A

---

## Question 5: What if the amount exactly equals the limit?
If the claim amount is exactly the meal limit (e.g., 2500 for grade 3), should we:

**Options:**
- A) Pass (approved) — "at or under the limit"
- B) Fail (manager_review) — only under passes
- C) Other (please describe)

**Recommended:** A — The test `test_exactly_at_the_meal_limit_passes` checks `decide(claim(amount=2500))["decision"] == "approved"`. The docstring says "amount at or under the limit for the employee's grade passes". Exactly at the limit passes.

**[Answer]:** A

---

## Question 6: Structure of the checks list
Each check dict should contain what fields?

**Options:**
- A) {"rule_id": "FIN-001", "name": "Meal limit", "checked": "2500 against limit 2500 for grade 3", "passed": True}
- B) {"rule_id": "FIN-001", "name": "...", "checked": "...", "passed": True, "reason": "..."}
- C) {"rule_id": "FIN-001", "passed": True, "details": "..."}
- D) Other (please describe)

**Recommended:** A — The docstring specifies: `{"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}`. Four fields exactly. The test `test_each_check_says_what_was_compared` verifies `check["checked"]` exists and `check["passed"]` is a bool.

**[Answer]:** A

---

## Assumptions

1. **expense_date is always a valid YYYY-MM-DD string:** The claim dict passed to `decide_claim()` has been validated by the receipt flow, so we can safely call `date.fromisoformat(claim["expense_date"])` without error handling.

2. **amount is a number (int or float):** The docstring says "amount (rupees, a number)", and tests use `claim(amount=1200)` directly, so we can compare it numerically.

3. **earlier_claims is a list of dicts with "vendor" and "expense_date" keys:** These come from the claims database, which has consistent structure.

4. **The rules dict always has "meal_limit" and "max_age_days" keys:** `claim_decision.load_rules()` constructs this dict, so it's always present.

5. **The duplicate check compares (normalized_vendor, expense_date):** The date must match exactly (as a string or date object), not just the same day in different formats.

6. **If all three rules pass, the decision is "approved" with decided_by "AUTO-001":** This is what the test expects, and it means all three rules agree the claim is fine.

7. **If any rule fails, we return the first failure:** Duplicates (FIN-008) have highest priority, then deadline (FIN-003), then meal limit (FIN-001). But we still record all three checks in the checks list.

8. **Manager review has decided_by "":** When we can't decide (no limit for grade, over limit), we return `("manager_review", "")` not `("manager_review", "FIN-001")`.
