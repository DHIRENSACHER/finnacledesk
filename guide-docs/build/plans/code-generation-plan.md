# Code Generation Plan: Module 4

## File: `claim_rules.py`

### Step 1: Import datetime.date if needed
- [x] Verify `from datetime import date` is already imported at the top of the file

### Step 2: Helper function to normalize vendor names
- [x] Create a helper function `_normalize_vendor(vendor: str) -> str` that converts to uppercase and collapses all whitespace to single spaces using `" ".join(vendor.split()).upper()`

### Step 3: Build the duplicate detection set
- [x] At the start of `decide_claim()`, create a set of (normalized_vendor, date) tuples from `earlier_claims`
- [x] For each claim in `earlier_claims`, parse `expense_date` string to a `date` object using `date.fromisoformat()`
- [x] Store as: `seen = {(_normalize_vendor(c["vendor"]), date.fromisoformat(c["expense_date"])) for c in earlier_claims}`

### Step 4: Parse the current claim's expense date
- [x] Convert `claim["expense_date"]` from string to `date` object: `expense_date = date.fromisoformat(claim["expense_date"])`

### Step 5: Check FIN-008 duplicate
- [x] Normalize the current claim's vendor: `normalized_vendor = _normalize_vendor(claim["vendor"])`
- [x] Check if `(normalized_vendor, expense_date)` is in the `seen` set
- [x] Store result: `duplicate_found = (normalized_vendor, expense_date) in seen`
- [x] Build check dict with `rule_id="FIN-008"`, `name="Duplicate check"`, `checked=` description, `passed=not duplicate_found`

### Step 6: Check FIN-003 deadline
- [x] Calculate age in days: `age_days = (today - expense_date).days`
- [x] Check if `age_days <= rules["max_age_days"]`
- [x] Store result: `within_deadline = age_days <= rules["max_age_days"]`
- [x] Build check dict with `rule_id="FIN-003"`, `name="30-day deadline"`, `checked=` description including age and limit, `passed=within_deadline`

### Step 7: Check FIN-001 meal limit
- [x] Get the employee's grade: `grade = claim["grade"]`
- [x] Look up limit: `limit = rules["meal_limit"].get(grade)`
- [x] If limit is None (grade not found), the check fails
- [x] If limit exists, check if `claim["amount"] <= limit`
- [x] Store result: `within_limit = limit is not None and claim["amount"] <= limit`
- [x] Build check dict with `rule_id="FIN-001"`, `name="Meal limit"`, `checked=` description including amount, grade, and limit (or "unknown grade"), `passed=within_limit`

### Step 8: Assemble checks list
- [x] Create `checks = [fin001_check, fin003_check, fin008_check]` in the order FIN-001, FIN-003, FIN-008 (the order the docstring lists them)

### Step 9: Determine decision and decided_by
- [x] If `duplicate_found`: return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
- [x] Elif `not within_deadline`: return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
- [x] Elif all three checks passed (`within_limit and within_deadline and not duplicate_found`): return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`
- [x] Else (meal limit failed or unknown grade): return `{"decision": "manager_review", "decided_by": "", "checks": checks}`

### Step 10: Verify the implementation
- [x] Remove the `raise NotImplementedError(...)` line
- [x] Ensure all code paths return the correct dict structure
- [x] Double-check that vendor normalization uses both `.upper()` and whitespace collapsing
- [x] Double-check that date comparison uses `date` objects, not strings
