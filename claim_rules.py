"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize a vendor name: collapse spaces and uppercase for duplicate detection."""
    return " ".join(vendor.strip().split()).upper()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    checks = []
    
    # Parse the expense date once at the start
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # FIN-001: Meal limit for grade
    limit = rules["meal_limit"].get(claim["grade"])
    if limit is None:
        fin001_passed = False
        checked_text = f"grade '{claim['grade']}' has no known meal limit"
    else:
        fin001_passed = claim["amount"] <= limit
        checked_text = f"{claim['amount']} against limit {limit} for grade {claim['grade']}"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_text,
        "passed": fin001_passed
    })
    
    # FIN-003: Deadline (30 days)
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Submitted within deadline",
        "checked": f"expense date {claim['expense_date']} is {age_days} days old (limit {max_age})",
        "passed": fin003_passed
    })
    
    # FIN-008: Duplicate detection
    # Build set of (normalized_vendor, date) pairs once
    earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    normalized_vendor = _normalize_vendor(claim["vendor"])
    claim_key = (normalized_vendor, claim["expense_date"])
    fin008_passed = claim_key not in earlier_set
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']} against {len(earlier_claims)} earlier claims",
        "passed": fin008_passed
    })
    
    # Determine decision based on which checks failed (priority: duplicate > deadline > meal limit)
    if not fin008_passed:
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    elif not fin003_passed:
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    elif not fin001_passed:
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
    else:
        # All three rules passed
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
