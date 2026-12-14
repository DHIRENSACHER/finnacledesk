# Code Generation Plan: Module 5

## Implementation Steps

### Step 1: Import required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` for token format validation

### Step 2: Implement `sign(payload, key)`
- [x] Encode payload as UTF-8 bytes
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return hexdigest as lowercase hex string (64 characters)

### Step 3: Implement `make_token(claim_id, decision, expires_at, key)`
- [x] Join claim_id, decision, and str(expires_at) with dots to create payload
- [x] Call `sign(payload, key)` to get the signature
- [x] Return payload + "." + signature

### Step 4: Implement `check_token(token, key, now)`
- [x] Strip whitespace from token
- [x] Split token by "." and verify exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, signature from parts
- [x] Validate claim_id format: regex `^EXP-\d+$`
- [x] Validate decision: must be "approve" or "reject"
- [x] Validate expiry_str: all digits, convert to int
- [x] Validate signature: exactly 64 lowercase hex characters (regex `^[0-9a-f]{64}$`)
- [x] If any format check fails: return `("invalid", "", "")`
- [x] Recompute expected signature using `sign()` on first three parts
- [x] Compare signatures using `hmac.compare_digest(expected, signature)`
- [x] If signature doesn't match: return `("invalid", "", "")`
- [x] Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

### Step 5: Implement `record_decision(conn, claim_id, new_status)`
- [x] Execute UPDATE query: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get cursor rowcount to check if a row was updated
- [x] Return `True` if rowcount == 1, `False` otherwise
- [x] Do NOT call `conn.commit()`

### Step 6: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` to ensure no regressions
- [x] Run `uv run check.py` to verify code quality
- [x] Run integration tests with `uv run approvals.py list` and `decide`

## Security Checkpoints

Each step includes these security considerations:

- **Step 2 (sign)**: UTF-8 encoding ensures consistent byte representation across platforms
- **Step 4 (check_token)**: 
  - Format validation happens before signature verification to prevent processing malformed input
  - `hmac.compare_digest()` prevents timing attacks by always comparing the full length
  - Lowercase-only hex validation prevents case-variation attacks
- **Step 5 (record_decision)**: 
  - Guarded UPDATE with status check prevents race conditions
  - No commit call respects transaction boundaries
