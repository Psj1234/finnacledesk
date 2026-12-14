# Module 5 Code Generation Plan

## Step 1: Add imports
- [x] Add `import hmac` at the top of links.py
- [x] Add `import hashlib` at the top of links.py
- [x] Add `import re` at the top of links.py

## Step 2: Implement sign()
- [x] Remove the `raise NotImplementedError` line
- [x] Encode payload as UTF-8: `payload_bytes = payload.encode('utf-8')`
- [x] Create HMAC: `h = hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return hex digest: `return h.hexdigest()`

## Step 3: Implement make_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Get the signature: `signature = sign(payload, key)`
- [x] Return the complete token: `return f"{payload}.{signature}"`

## Step 4: Implement check_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Split the token: `parts = token.split(".")`
- [x] Check for exactly 4 parts: if `len(parts) != 4`, return `("invalid", "", "")`
- [x] Extract parts: `claim_id, decision, expiry_str, signature = parts`
- [x] Validate claim_id pattern: if not `re.match(r'^EXP-\d+$', claim_id)`, return `("invalid", "", "")`
- [x] Validate decision: if `decision not in ("approve", "reject")`, return `("invalid", "", "")`
- [x] Validate expiry is digits: if not `expiry_str.isdigit()`, return `("invalid", "", "")`
- [x] Validate signature is 64 hex chars: if `len(signature) != 64 or not all(c in '0123456789abcdef' for c in signature)`, return `("invalid", "", "")`
- [x] Reconstruct payload: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute expected signature: `expected_sig = sign(payload, key)`
- [x] Compare signatures with timing-safe comparison: if not `hmac.compare_digest(signature, expected_sig)`, return `("invalid", "", "")`
- [x] Parse expiry: `expiry = int(expiry_str)`
- [x] Check if expired: if `now >= expiry`, return `("expired", claim_id, decision)`
- [x] Return success: `return ("ok", claim_id, decision)`

## Step 5: Implement record_decision()
- [x] Remove the `raise NotImplementedError` line
- [x] Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?", (new_status, 'manager', claim_id, 'manager_review'))`
- [x] Check the row count: `return cursor.rowcount == 1`

## Step 6: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and confirm all pass
- [x] Run `uv run pytest` and confirm all tests pass
- [x] Run `uv run check.py` and confirm all checks pass
