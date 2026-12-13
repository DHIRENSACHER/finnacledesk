# Requirements: Module 3a - Expense Claims Tool

## Goal
Add `get_my_expense_claims` to the MCP server so the AI agent can retrieve an employee's own expense claims. This is the desk's first tool for private data, establishing the security pattern: who is asking comes from the system (via `_meta`), never from the AI model's arguments.

## Functional Requirements

### FR1: Return claims for the authenticated employee only
The tool reads `asker_id` from `ctx.request_context.meta.asker_id` (an object attribute, not a dictionary key) and returns only the claims where `employee_id` matches that ID, newest first by `expense_date`. If the employee has no claims, return an empty JSON list `[]`.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 gets only EXP-0033. `test_an_unknown_employee_gets_no_claims` verifies E999 gets `[]`.

### FR2: Return all claim fields in the correct format
Each claim includes all CSV columns: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates remain as YYYY-MM-DD strings. Amounts are integers (rupees). Empty `decided_by` values stay empty.

**Test:** `test_each_claim_has_the_described_fields` checks all fields are present and `expense_date` is formatted correctly.

### FR3: Sort claims newest first
Claims are sorted by `expense_date` descending (most recent date first).

**Test:** `test_claims_come_newest_first` verifies E012's claims come back as EXP-0031 (2026-12-02) before EXP-0027 (2026-11-20).

### FR4: Accept no input parameters
The tool has zero input parameters. A Pydantic model with no fields enforces this, so the JSON schema has no `properties`. The AI model has no way to name an employee.

**Test:** `test_the_tool_takes_no_inputs` verifies the tool's input schema has no properties.

### FR5: Read CSV on every call
The tool reads `data/expense_claims.csv` fresh on each call, relative to the project root. If the file is missing or unreadable, raise a clear error stating that.

**Test:** Manual verification during development. Production monitoring would catch file errors.

## Guardrails

### G1: Asker identity from system only, never from model
The `asker_id` comes from `ctx.request_context.meta`, which `mcp_runtime.py` sets from the system's authentication. The tool accepts no parameters, so the AI model cannot specify an employee ID in any way. This prevents prompt injection attacks where a user asks "show me Alice's claims."

**How enforced:** Empty Pydantic input model. `asker_id` read with `getattr(ctx.request_context.meta, "asker_id", None)`.

**Test:** `test_the_tool_takes_no_inputs` confirms zero inputs. `test_an_employee_sees_only_their_own_claims` confirms isolation.

### G2: No asker means no access
If `asker_id` is missing from `_meta`, the tool raises an error containing the word "asker" (e.g., "No asker_id in request metadata"). This catches configuration bugs where the desk forgets to pass the authenticated user.

**How enforced:** Check `asker_id` is not `None` before proceeding. Raise `ValueError` with a clear message if missing.

**Test:** `test_a_call_with_no_asker_is_refused` verifies the tool fails with an error mentioning "asker" when meta is empty.

### G3: No output pollution
The MCP server uses standard output for its protocol. Any `print()` call breaks the connection. All logging goes to standard error only, using Python's `logging` module.

**How enforced:** Use `logger.info()` for diagnostics. No `print()` statements in the tool code.

**Test:** `test_module3a.py` calls the real MCP server; if it prints to stdout, the tests fail with a connection error.

## How Requirements Will Be Tested

1. **Unit tests (locked):** `uv run pytest tests/test_module3a.py` must pass all 7 tests.
2. **Manual verification:** `uv run tools_check.py --as E017` lists only EXP-0033. `uv run tools_check.py --as E012` lists EXP-0031 and EXP-0027 only, in that order.
3. **Code quality:** `uv run check.py` passes every line (no linting errors, no key leaks).
