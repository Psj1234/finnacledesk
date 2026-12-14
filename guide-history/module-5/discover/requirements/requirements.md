# Module 5 Requirements: Signed Links and "First Click Wins"

## Goal

Fill in four functions in `links.py` to enable managers to approve or reject claims through signed, time-limited links that cannot be forged and that record only the first decision.

## Functional Requirements

### FR1: Sign tokens with HMAC-SHA256
`sign(payload, key)` creates a cryptographic signature of the payload string using HMAC-SHA256 and returns it as 64 lowercase hexadecimal characters. The payload is encoded as UTF-8 before signing.

**Test:** The test `test_the_signature_is_hmac_sha256_in_hex()` verifies that `sign("EXP-0035.approve.1800172800", KEY)` produces the expected 64-character hex signature, different payloads produce different signatures, and different keys produce different signatures.

### FR2: Create signed tokens
`make_token(claim_id, decision, expires_at, key)` assembles a token in the format `claim_id.decision.expires_at.signature`, where the signature is produced by `sign()` over the first three parts joined by dots.

**Test:** The test `test_a_good_link_works()` verifies the token starts with "EXP-0035.approve." and contains exactly three dots, and that `check_token()` accepts it.

### FR3: Validate tokens securely
`check_token(token, key, now)` returns `(outcome, claim_id, decision)` where outcome is:
- `"invalid"` if the token format is wrong (not four dot-separated parts; claim_id doesn't match `EXP-\d+`; decision is not "approve" or "reject"; expiry is not digits; signature is not 64 hex characters) or if the signature doesn't match. Return `("invalid", "", "")`.
- `"expired"` if `now >= expires_at`. Return `("expired", claim_id, decision)` with the parsed values.
- `"ok"` if format, signature, and time are all valid. Return `("ok", claim_id, decision)`.

Signatures are compared using `hmac.compare_digest()`, never `==`, so the time taken doesn't reveal how much of a forged signature matched.

**Test:** `test_a_changed_letter_is_refused()` checks that changing any part invalidates the token. `test_a_link_signed_with_another_key_is_refused()` checks key validation. `test_a_badly_formed_token_is_refused()` checks format validation. `test_an_expired_link_is_refused()` checks that tokens at or after their expiry are refused.

### FR4: Record the first decision only
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to `'manager'`, but only if `status` is still `'manager_review'`. It uses one UPDATE statement with a WHERE clause that includes both conditions: `WHERE claim_id = ? AND status = 'manager_review'`. The function returns `True` if the UPDATE changed a row (this click was first) or `False` if it changed nothing (already decided). It does not commit; `approvals.py` manages the transaction.

**Test:** `test_the_first_click_records_the_decision()` verifies the first call returns `True` and updates the database. `test_a_second_click_changes_nothing()` verifies a second call returns `False` and leaves the database unchanged. `test_a_claim_that_is_not_waiting_is_never_changed()` verifies that claims not in `manager_review` status are never updated.

## Guardrails

### G1: Links cannot be forged
Every token carries an HMAC-SHA256 signature made with a secret key that only the desk holds. Changing a single character in the claim_id, decision, expiry, or signature makes the token invalid.

**Enforcement:** `sign()` uses `hmac.new()` with `hashlib.sha256`. `check_token()` recomputes the signature and compares it with `hmac.compare_digest()`, which takes constant time regardless of how much of the signature matches, preventing timing attacks that could reveal parts of valid signatures.

### G2: Only the first decision counts
If a manager clicks Approve and then Reject, or clicks the same link twice, only the first click records a decision. Even if two clicks arrive at exactly the same moment, only one will succeed.

**Enforcement:** `record_decision()` uses one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`. The database ensures that only one UPDATE can change a row from `manager_review` to something else; the second UPDATE finds no matching row and reports rowcount = 0. No separate read-then-write, so no race condition.

### G3: The secret key never leaves the system
The signing key in `data/approval.key` is never printed, logged, or committed to version control.

**Enforcement:** `links.py` receives the key as a bytes parameter and uses it only in memory. `data/approval.key` is already in `.gitignore`. The Finish checklist includes a grep for key patterns in staged files.

## Changes

Only `links.py` changes. The four functions are filled in; everything else (tests, approvals.py, approval_pages.py) is given and locked.
