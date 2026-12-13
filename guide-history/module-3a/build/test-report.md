# Test Report: Module 3a

## Summary
All tests pass. The `get_my_expense_claims` tool successfully enforces the security model: employees see only their own claims, the asker comes from meta (never from the model), and the tool accepts no inputs.

## Test Results

### 1. Unit tests: `uv run pytest tests/test_module3a.py`
**Status:** ✅ PASS

**Output:**
```
============================================== 7 passed in 5.47s ==============================================
```

All 7 locked tests passed:
- Tool exists in the MCP server
- Employee sees only their own claims (E017 → EXP-0033 only)
- Claims come newest first (E012 → EXP-0031, then EXP-0027)
- Each claim has all described fields with correct formats
- Tool takes no inputs (empty JSON schema)
- Calls with no asker are refused with error mentioning "asker"
- Unknown employee gets empty list (E999 → [])

### 2. Manual verification: E017's claims
**Status:** ✅ PASS

**Command:** `uv run tools_check.py --as E017`

**Output:**
```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": 4200,
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Verification:** E017 sees only EXP-0033 (their own claim). No claims from E012, E016, E014, or E013 are visible.

### 3. Manual verification: E012's claims
**Status:** ✅ PASS

**Command:** `uv run tools_check.py --as E012`

**Output:**
```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": 1840,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": 420,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

**Verification:** E012 sees only their 2 claims, sorted newest first (2026-12-02 before 2026-11-20). All fields present: claim_id, employee_id, expense_date, vendor, category, amount (as integer), status, decided_by, submitted_on. Dates are YYYY-MM-DD format.

### 4. Code quality: `uv run check.py`
**Status:** ✅ PASS

**Output:**
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

All environment checks, endpoint checks, Gemini integration, LangSmith tracing, handler function, and handbook index verification passed.

## Security Verification

**Guardrail G1 (asker from system only):** ✅ Enforced
- Tool has zero input parameters
- Empty Pydantic model ensures JSON schema has no properties
- `asker_id` read from `ctx.request_context.meta` only
- Test confirms: E017 cannot see E012's claims, E012 cannot see E017's claims

**Guardrail G2 (no asker means no access):** ✅ Enforced
- Test `test_a_call_with_no_asker_is_refused` passed
- Error message contains the word "asker"

**Guardrail G3 (no output pollution):** ✅ Enforced
- Logging goes to stderr only via `logger.info()`
- No `print()` statements in code
- Tests successfully connect to MCP server (would fail if stdout was polluted)

## Implementation Notes

**What works well:**
- CSV reading with clear error handling
- ISO date format (YYYY-MM-DD) sorts correctly with string comparison
- Empty list for employees with no claims (no special handling needed)
- Amount conversion to integer preserves the data type from requirements

**MCP server logging:**
The server logs (visible in stderr) show proper operation:
```
INFO - get_my_expense_claims called by E017
INFO - get_my_expense_claims called by E012
```

This provides an audit trail of who called the tool, without polluting the MCP protocol on stdout.
