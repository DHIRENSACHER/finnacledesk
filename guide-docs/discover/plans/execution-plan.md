# Execution Plan: Module 5

## Files to Change

### `links.py` (modify)
Implement the four functions that are currently raising `NotImplementedError`:

1. **`sign(payload, key)`** - Create HMAC-SHA256 signature
   - Use `hmac.new()` with SHA256 algorithm
   - Encode payload as UTF-8
   - Return hexdigest as lowercase hex string

2. **`make_token(claim_id, decision, expires_at, key)`** - Assemble token
   - Join claim_id, decision, and expires_at with dots
   - Call `sign()` to get signature
   - Append signature to create full token

3. **`check_token(token, key, now)`** - Validate token
   - Parse token into four parts (split by dot)
   - Validate format: claim_id matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex chars
   - Recompute signature and compare with `hmac.compare_digest()`
   - Check expiry: return "expired" if `now >= expires_at`
   - Return appropriate tuple based on validation outcome

4. **`record_decision(conn, claim_id, new_status)`** - Guarded database update
   - Execute UPDATE with WHERE clause checking `status = 'manager_review'`
   - Set status to new_status and decided_by to 'manager'
   - Return True if rowcount is 1, False if 0

## Tests to Write

No new tests are required. The locked test file `tests/test_module5.py` already covers:
- Signature correctness and uniqueness
- Token assembly and parsing
- Format validation for all token parts
- Signature verification with constant-time comparison
- Expiry checking
- First-click-wins behavior in the database

## Tests to Run

1. `uv run pytest tests/test_module5.py` - Verify the four functions work correctly
2. `uv run pytest` - Ensure earlier modules' tests still pass
3. `uv run approvals.py list` - Integration test: view waiting claims with links
4. `uv run approvals.py decide "<link>"` - Integration test: record and reject duplicate decisions
5. `uv run check.py` - Verify code quality (linting, type checking)

## What We Will Not Do

- **Not changing any given files:** `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` remain unchanged
- **Not adding new features:** Only implementing the four specified functions, no additional validation or logging
- **Not creating extra infrastructure:** The secret key management, database schema, and web pages are already complete
- **Not writing manual tests:** The automated tests and terminal commands are sufficient
