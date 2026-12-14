# Module 5 Execution Plan

## File to change

`links.py` - Fill in the four functions: `sign()`, `make_token()`, `check_token()`, and `record_decision()`.

## Implementation order

### 1. Import the required modules
Add `import hmac`, `import hashlib`, and `import re` at the top of `links.py`.

### 2. Implement sign()
Create the HMAC-SHA256 signature:
- Encode the payload string as UTF-8 bytes
- Use `hmac.new(key, payload_bytes, hashlib.sha256)` to create the HMAC
- Return `hexdigest()` which gives 64 lowercase hex characters

### 3. Implement make_token()
Assemble the token:
- Create the payload by joining `claim_id`, `decision`, and `str(expires_at)` with dots
- Call `sign(payload, key)` to get the signature
- Return the payload with the signature appended: `payload + "." + signature`

### 4. Implement check_token()
Validate the token in three stages:
- **Format validation:** Split by dots, check four parts, validate claim_id matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex chars. Return `("invalid", "", "")` if any check fails.
- **Signature validation:** Reconstruct the payload from the first three parts, call `sign()`, compare with `hmac.compare_digest()`. Return `("invalid", "", "")` if signatures don't match.
- **Expiry check:** Parse expiry as int, compare `now >= expiry`. Return `("expired", claim_id, decision)` if expired, otherwise `("ok", claim_id, decision)`.

### 5. Implement record_decision()
Execute the guarded UPDATE:
- Run one UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- Bind parameters: `(new_status, 'manager', claim_id, 'manager_review')`
- Check `cursor.rowcount`: return `True` if 1 (first click), `False` if 0 (already decided)
- Do not commit

## Tests to run

1. `uv run pytest tests/test_module5.py` - The locked test file for this module
2. `uv run pytest` - All tests including earlier modules
3. `uv run check.py` - Project-wide checks

## What we will not do

- We will not change any other files
- We will not modify the locked test file `tests/test_module5.py`
- We will not add logging or print statements that could expose the secret key
- We will not add extra validation beyond what the tests require
