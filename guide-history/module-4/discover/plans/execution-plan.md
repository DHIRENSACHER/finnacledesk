# Execution Plan: Module 4

## Files to Change
1. **`claim_rules.py`** — Replace the `NotImplementedError` in `decide_claim()` with the implementation of three business rules (FIN-001, FIN-003, FIN-008).

## Files NOT to Change
- `claim_decision.py` (given, orchestrates the flow)
- `tests/test_module4.py` (locked test file)
- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py` (given infrastructure)
- All other project files

## Implementation Order

### Step 1: Implement the three rule checks
In `decide_claim()`:
- **FIN-001 meal limit:** Look up the employee's grade in `rules["meal_limit"]`. If the grade isn't found or the amount exceeds the limit, the check fails.
- **FIN-003 deadline:** Parse `claim["expense_date"]` to a `date` object and calculate the age in days as `(today - expense_date).days`. If age > `rules["max_age_days"]`, the check fails.
- **FIN-008 duplicates:** Build a set of (normalized_vendor, date) tuples from `earlier_claims` at the start. Normalize by converting to uppercase and collapsing whitespace. Check if the current claim's normalized vendor and date are in the set.

### Step 2: Build the checks list
Create a list of three check dicts, one per rule, each with:
- `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
- `name`: human-readable rule name (e.g., "Meal limit", "30-day deadline", "Duplicate check")
- `checked`: plain-English description of what was compared
- `passed`: True if the check passed, False otherwise

### Step 3: Determine the decision
- If FIN-008 (duplicate) failed: return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
- Else if FIN-003 (deadline) failed: return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
- Else if all three checks passed: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`
- Otherwise (meal limit failed or unknown grade): return `{"decision": "manager_review", "decided_by": "", "checks": checks}`

## Tests to Run
1. `uv run pytest tests/test_module4.py` — All 11 tests for `decide_claim()`
2. `uv run pytest` — All tests including earlier modules
3. `uv run check.py` — Code quality checks (ruff, mypy)
4. Manual test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — Should show "Approved automatically (AUTO-001)"

## What We Will NOT Do
- Add validation for missing keys in input dicts (we assume well-formed inputs)
- Implement other rules beyond FIN-001, FIN-003, FIN-008
- Change the given files or test files
- Add AI calls, file I/O, or database queries inside `decide_claim()`
- Create a new test file (the existing tests are sufficient)
