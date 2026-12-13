# Requirement Verification Questions: Module 3a

## Questions

### Q1: How to handle an employee with no claims
If an employee exists (e.g., E015) but has no expense claims in the CSV, should the tool return an empty list `[]` or an error message?

**Options:**
- A. Return an empty list `[]` (Recommended)
- B. Return an error message like "No claims found"
- C. Return `null`
- D. Other (please describe)

**Recommendation:** A. Return an empty list. An employee with zero claims is a valid state, not an error. The model can handle an empty list and tell the user "You have no claims yet."

[Answer]: A

---

### Q2: Sort order for claims with the same submission date
If multiple claims were submitted on the same date, how should they be ordered?

**Options:**
- A. Maintain CSV order among same-date claims (Recommended)
- B. Sort by claim_id alphabetically within same date
- C. Sort by amount (highest first) within same date
- D. Other (please describe)

**Recommendation:** A. CSV order is simplest and predictable. The test verifies newest first by submission date; within the same date, the order doesn't affect correctness.

[Answer]: A

---

### Q3: Date format in the output
The CSV has dates as YYYY-MM-DD. Should the tool return them in the same format, or convert them?

**Options:**
- A. Keep YYYY-MM-DD format from the CSV (Recommended)
- B. Convert to DD/MM/YYYY for Indian locale
- C. Convert to ISO 8601 with time (YYYY-MM-DDTHH:MM:SSZ)
- D. Other (please describe)

**Recommendation:** A. Keep YYYY-MM-DD. The requirement says "dates as YYYY-MM-DD" explicitly. Don't convert unless asked.

[Answer]: A

---

### Q4: Empty decided_by field handling
Some claims have an empty `decided_by` field (e.g., pending claims). How should this be represented in the JSON output?

**Options:**
- A. Include the field with an empty string `""` (Recommended)
- B. Include the field with `null`
- C. Omit the field entirely from the JSON
- D. Other (please describe)

**Recommendation:** A. Empty string matches the CSV representation. All claims have the same structure, making it easier for the model to parse.

[Answer]: A

---

### Q5: Error message wording when asker_id is missing
When a call has no asker_id in _meta, what should the error message say?

**Options:**
- A. "Missing asker: this tool requires an employee ID" (Recommended)
- B. "Unauthorized access"
- C. "No asker_id found in request metadata"
- D. Other (please describe)

**Recommendation:** A. Clear and specific. The test checks that "asker" appears in the error message (case-insensitive), and this phrasing explains what's wrong in plain language.

[Answer]: C and Authentication Required

---

### Q6: Amount field format
The CSV has amounts as plain numbers (e.g., 650, 4200). Should they be returned as numbers or strings, and with currency symbols?

**Options:**
- A. Return as numbers (integers) without currency symbols (Recommended)
- B. Return as strings with ₹ prefix (e.g., "₹650")
- C. Return as floating-point numbers (e.g., 650.0)
- D. Other (please describe)

**Recommendation:** A. Numbers without symbols. The description says "amounts in rupees" to tell the model the currency, but JSON should have numbers for calculations. The UI can format them.

[Answer]: A

---

## Assumptions

1. **CSV structure is stable**: The expense_claims.csv has exactly these columns in this order: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

2. **Employee IDs are unique and don't change**: Each employee_id (e.g., E012, E017) is permanent and identifies one person.

3. **The CSV file is always present and readable**: data/expense_claims.csv exists and is valid UTF-8. The tool doesn't need to handle missing or corrupted files.

4. **MCP meta structure**: `ctx.request_context.meta` is an object with an `asker_id` attribute when the desk calls the tool. When called without meta (e.g., directly via MCP inspector), it raises an error.

5. **Newest first means sorted by submitted_on descending**: The test checks that EXP-0031 (submitted 2026-12-02) comes before EXP-0027 (submitted 2026-11-21) for E012.

6. **No pagination needed**: All claims for one employee fit in one response. The test data has at most 2 claims per employee, so there's no need to limit or page results.

7. **Status values are as-is**: The status field (approved, pending) is returned exactly as it appears in the CSV, with no validation or translation.

8. **FastMCP handles JSON serialization**: The tool returns a Python list of dicts, and FastMCP converts it to JSON for the MCP protocol. We don't manually call json.dumps() like search_handbook does.
