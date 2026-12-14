# Module 5 Requirements Verification Questions

This module fills in four functions in `links.py` for signed approval links and "first click wins" decision recording. The given files, tests, and docstrings define most of the contract, but I need to verify a few implementation details.

## Question 1: When is a token expired?

A. `now > expires_at` (strictly after the expiry time)  
B. `now >= expires_at` (at or after the expiry time) ✓ **Recommended**  
C. `now > expires_at + 1` (one second grace period)  
D. Use a different comparison  
E. Other (please describe)

**Why:** The test `test_an_expired_link_is_refused()` checks both `NOW - 1` and `NOW` as expired, which means "at or after" is correct.

[Answer]: B

---

## Question 2: For an expired token, what should check_token() return?

A. `("expired", "", "")` (empty claim_id and decision, like invalid)  
B. `("expired", claim_id, decision)` (still parse and return the claim and decision) ✓ **Recommended**  
C. `("invalid", "", "")` (treat expired the same as invalid)  
D. Something else  
E. Other (please describe)

**Why:** The test shows `check_token(token, KEY, NOW) == ("expired", "EXP-0035", "reject")`, so the claim_id and decision are returned even when expired.

[Answer]: B

---

## Question 3: What columns does record_decision() update?

A. Only `status`  
B. `status` and `decided_by` ✓ **Recommended**  
C. `status`, `decided_by`, and a timestamp column  
D. Only if there's a specific column list in the requirements  
E. Other (please describe)

**Why:** Looking at `approvals.py` line in `decide()`, it shows the UPDATE should set `decided_by = 'manager'`, so both columns need updating.

[Answer]: B

---

## Question 4: If the token format is wrong (not four dot-separated parts, or wrong patterns), when should check_token() detect this?

A. Before checking the signature (validate format first) ✓ **Recommended**  
B. After checking the signature (signature check first)  
C. At the same time (try to parse everything)  
D. Format doesn't matter as long as signature is valid  
E. Other (please describe)

**Why:** Validating format first prevents wasting time on signature checks for malformed tokens, and the test for badly formed tokens expects "invalid" without needing a valid signature.

[Answer]: A

---

## Question 5: Should check_token() validate that claim_id matches the pattern EXP-\d+?

A. Yes, enforce the EXP-\d+ pattern ✓ **Recommended**  
B. No, accept any non-empty string as claim_id  
C. Only check that it's not empty  
D. Let the database validate it  
E. Other (please describe)

**Why:** The docstring says "claim IDs look like EXP-0035" and the test `test_a_badly_formed_token_is_refused()` likely expects this validation.

[Answer]: A

---

## Question 6: What encoding should sign() use for the payload string?

A. UTF-8 ✓ **Recommended**  
B. ASCII  
C. Latin-1  
D. The default Python string encoding  
E. Other (please describe)

**Why:** The docstring explicitly says "payload (as UTF-8)", and UTF-8 is the standard for HMAC operations in Python.

[Answer]: A
