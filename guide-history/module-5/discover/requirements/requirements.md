# Requirements: Module 5 - Signed Approval Links

## Goal
Implement four functions in `links.py` that enable secure manager approval links with two guarantees: links cannot be forged or altered (cryptographic signature), and only the first decision counts (guarded database update).

## Functional Requirements

### FR1: Cryptographic Signing
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload using the secret key, returned as 64 lowercase hexadecimal characters. The signature proves the payload was created by someone who holds the key.

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature format, that different inputs produce different signatures, and that changing the key changes the signature.

### FR2: Token Generation
`make_token(claim_id, decision, expires_at, key)` creates a token in the form `claim_id.decision.expires_at.signature`, where the signature covers the first three parts joined by dots. This binds the approval action (approve or reject) to a specific claim with a time limit.

**Test:** `test_a_good_link_works()` verifies the token format and that a well-formed token passes validation.

### FR3: Token Validation
`check_token(token, key, now)` validates a token and returns `(outcome, claim_id, decision)`:
- Format check: claim_id matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 lowercase hex characters
- Signature check: recompute the signature and compare with `hmac.compare_digest()` (constant-time, prevents timing attacks that reveal how much of a forged signature is correct)
- Expiry check: token is expired if `now >= expires_at`
- Return `("invalid", "", "")` for format or signature failures, `("expired", claim_id, decision)` for expired tokens, `("ok", claim_id, decision)` for valid tokens

**Tests:** `test_a_changed_letter_is_refused()`, `test_a_link_signed_with_another_key_is_refused()`, `test_a_badly_formed_token_is_refused()`, and `test_an_expired_link_is_refused()` cover all validation paths.

### FR4: First-Click-Wins Decision Recording
`record_decision(conn, claim_id, new_status)` updates the claim's status only if it is still waiting for manager review. Uses one guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The row count tells whether the update happened (1 = this click was first, 0 = already decided). Returns `True` if the decision was recorded, `False` if another decision was already recorded. Never commits; `approvals.py` manages the transaction.

**Tests:** `test_the_first_click_records_the_decision()`, `test_a_second_click_changes_nothing()`, and `test_a_claim_that_is_not_waiting_is_never_changed()` verify the guarded update behavior.

## Guardrails

### G1: Signature Timing Attack Prevention
Signatures must be compared with `hmac.compare_digest()`, never with `==`. The `==` operator returns as soon as it finds a different character, so an attacker can measure response times to discover the signature byte by byte. `hmac.compare_digest()` takes constant time regardless of where the difference is.

**Enforced by:** Using `hmac.compare_digest()` in `check_token()`.

### G2: Race Condition Safety
Two clicks at the same instant must not both succeed. The guarded UPDATE with `WHERE status = 'manager_review'` ensures only one click changes the row. SQLite serializes writes, so the second click's UPDATE finds `status` already changed and updates zero rows.

**Enforced by:** Single UPDATE statement with status check in the WHERE clause; no separate read-then-write.

### G3: Transaction Boundary Respect
`record_decision()` must not commit, because `approvals.py` wraps it in a transaction that also updates the `approval_requests` table. If `record_decision()` committed, the outer transaction would be broken.

**Enforced by:** No `conn.commit()` call in `record_decision()`.

### G4: Key Confidentiality
The secret key never appears in logs, error messages, or committed files. It lives only in `data/approval.key` (already in `.gitignore`) and is passed as a parameter between functions.

**Enforced by:** No print, log, or file writes involving the key in `links.py`.

## How Requirements Are Tested

- **Unit tests:** `tests/test_module5.py` exercises each function directly with known inputs and checks the outputs.
- **Integration test:** `uv run approvals.py list` and `decide` commands test the full flow: token creation, validation, and decision recording through the database.
- **Concurrency:** The test `test_a_second_click_changes_nothing()` simulates the race by calling `record_decision()` twice in sequence; the guarded UPDATE ensures the second call returns `False`.
- **Format compliance:** `uv run check.py` runs linters and type checkers to verify code quality.
