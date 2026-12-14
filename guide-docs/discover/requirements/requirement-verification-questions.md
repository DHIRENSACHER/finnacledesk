# Requirement Verification Questions: Module 5

## Q1: Token expiry boundary
When checking if a link is expired, should a token whose expiry time exactly equals `now` be treated as expired or still valid?

**Options:**
- A. Expired (at or after the expiry means expired)
- B. Still valid (only strictly after the expiry means expired)
- C. Other (please describe)

**Recommended:** A
**Reason:** The docstring says "now is at or after the expiry" means expired, and the test confirms this: `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`.

[Answer]: A


## Q2: Invalid token return values
When a token fails validation (wrong format, bad signature, etc.), `check_token()` should return `("invalid", "", "")`. Should we also return empty strings for the expired case?

**Options:**
- A. No, return the actual claim_id and decision for expired tokens
- B. Yes, return empty strings for expired tokens too
- C. Other (please describe)

**Recommended:** A
**Reason:** The docstring says 'For "invalid", return "" for claim_id and decision' but doesn't say the same for "expired". The test shows expired tokens return the claim_id and decision: `check_token(token, KEY, NOW) == ("expired", "EXP-0035", "reject")`.

[Answer]: A


## Q3: Signature encoding
The signature must be HMAC-SHA256 written as 64 lowercase hexadecimal characters. Should uppercase hex letters in a received token be accepted (case-insensitive comparison)?

**Options:**
- A. No, only lowercase hex is valid
- B. Yes, accept both uppercase and lowercase
- C. Other (please describe)

**Recommended:** A
**Reason:** The docstring specifies "64 lower-case hexadecimal characters" and the validation should enforce the exact format to prevent any ambiguity in what constitutes a valid token.

[Answer]: A


## Q4: Claim ID format validation
The docstring says claim IDs "look like EXP-0035". Should we validate that the claim_id portion of a token matches this exact pattern?

**Options:**
- A. Yes, enforce the pattern EXP-\d+ (EXP- followed by digits)
- B. No, accept any claim_id string
- C. Other (please describe)

**Recommended:** A
**Reason:** The docstring explicitly states this format, and consistent validation prevents accepting malformed tokens. The test examples all use this pattern.

[Answer]: A


## Q5: Database transaction handling
`record_decision()` doesn't commit because `approvals.py` manages the transaction. Should this function catch and handle any database exceptions, or let them bubble up?

**Options:**
- A. Let exceptions bubble up to the caller
- B. Catch and return False for any error
- C. Other (please describe)

**Recommended:** A
**Reason:** The function's contract is simple: return True if the row was updated, False if it wasn't. Database errors (locked database, constraint violations) should propagate so `approvals.py` can roll back and handle them appropriately.

[Answer]: A


## Q6: Status update specifics
`record_decision()` sets `status` to `new_status` and `decided_by` to 'manager'. Should we also update any timestamp columns like `decided_at` or `updated_at`?

**Options:**
- A. No, only update status and decided_by
- B. Yes, also update timestamps
- C. Other (please describe)

**Recommended:** A
**Reason:** The docstring specifies exactly what to update: "set status to new_status and decided_by to 'manager'". The timestamp update is handled by `approvals.py` in the `approval_requests` table, not in the claims table itself.

[Answer]:A


## Assumptions

1. **HMAC key encoding**: The secret key is provided as bytes, and the payload for signing should be encoded as UTF-8 before hashing (as specified in the `sign()` docstring).

2. **Token parsing order**: When validating a token, we check format first (correct number of parts, correct format of each part), then signature (using constant-time comparison), then expiry. This prevents timing attacks and gives the clearest error outcome.

3. **Race condition safety**: The guarded UPDATE (`WHERE status = 'manager_review'`) handles concurrent clicks safely because SQLite serializes writes. No additional locking is needed beyond what `approvals.py` provides with `BEGIN IMMEDIATE`.

4. **No logging or key exposure**: The functions in `links.py` never log the secret key or expose it in error messages, following the security rule that keys stay hidden.
