# Code Generation Plan: Module 3a

## Overview
Add `get_my_expense_claims` tool to `finnacle_mcp_server/server.py` following the security-first pattern established by `search_handbook`.

## Steps

### Step 1: Add the empty input model
- [x] Create `GetMyExpenseClaimsInput` class that extends `BaseModel` with no fields
- [x] Add a docstring explaining this ensures zero inputs in the tool's JSON schema
- [x] Place it after `SearchHandbookInput` to keep input models grouped together

**Why:** An empty Pydantic model generates a JSON schema with no `properties`, preventing the AI model from passing any arguments.

### Step 2: Add the tool function skeleton
- [x] Add `@mcp.tool()` decorator
- [x] Define function signature: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Note: No `Annotated` parameters since the tool takes zero inputs
- [x] Write comprehensive docstring for the AI model describing:
  - What it returns (employee's own expense claims)
  - That it takes NO input
  - Each field in the response (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on)
  - Date format (YYYY-MM-DD) and amount format (integers in rupees)
  - Sort order (newest first by expense_date)

**Why:** The docstring is what the AI model reads to understand when and how to use this tool.

### Step 3: Extract and validate asker_id
- [x] Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)` to read from meta object
- [x] Check if `asker_id is None`
- [x] If None, raise `ValueError("No asker_id in request metadata")`
- [x] Log to stderr: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** This enforces guardrail G2 (no asker means no access) and provides audit trail logging.

### Step 4: Read and parse the CSV file
- [x] Import `csv` and `Path` at the top of the file if not already imported
- [x] Calculate CSV path: `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Wrap file reading in try/except to catch `FileNotFoundError` and `OSError`
- [x] If file missing/unreadable, raise clear error: "expense_claims.csv not found or unreadable"
- [x] Use `csv.DictReader` to parse the file into a list of dictionaries

**Why:** Fresh reads per requirement FR5. Clear errors help with debugging. DictReader gives us field names automatically.

### Step 5: Filter claims for the asker
- [x] Filter the claims list: keep only where `claim["employee_id"] == asker_id`
- [x] Result will be an empty list if the employee has no claims (handles E999 and new employees)

**Why:** This enforces guardrail G1 (employee sees only their own claims) and requirement FR1.

### Step 6: Convert amount to integer
- [x] For each claim in the filtered list, convert `claim["amount"]` from string to `int`
- [x] Keep all other fields as strings (dates stay YYYY-MM-DD, status/vendor/etc. stay as-is)

**Why:** Requirement FR2 specifies amounts as integers. CSV stores everything as strings, so we convert.

### Step 7: Sort claims newest first
- [x] Sort the filtered claims by `expense_date` descending using `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`
- [x] This puts 2026-12-07 before 2026-11-20 because string comparison works for YYYY-MM-DD

**Why:** Requirement FR3. String sorting works because ISO date format is lexicographically sortable.

### Step 8: Return JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` to serialize the sorted claims
- [x] Return the JSON string (MCP expects string response)

**Why:** Follow the pattern from `search_handbook`. `ensure_ascii=False` preserves Unicode in vendor names if any.

### Step 9: Verify imports
- [x] Check that `import csv` and `from pathlib import Path` are at the top
- [x] Check that `import json` is already there (used by search_handbook)
- [x] No new dependencies needed; everything is in Python's standard library

**Why:** Keep dependencies minimal. All needed functionality is in stdlib.

## Code Generation Checklist

After writing the code, verify:
- [x] Empty Pydantic model: `GetMyExpenseClaimsInput(BaseModel)` with no fields
- [x] `asker_id` read with `getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Error raised if asker_id is None, mentioning "asker"
- [x] CSV path relative to project root using `Path(__file__).parent.parent`
- [x] Clear error if CSV file missing
- [x] All CSV fields included in response
- [x] Amount converted to int
- [x] Claims sorted by expense_date descending
- [x] Returns JSON string
- [x] Logging to stderr only via `logger.info()`
- [x] Docstring describes all fields, formats, and that it takes no input
- [x] No `print()` statements anywhere

## Files Modified
- `finnacle_mcp_server/server.py`

## Files Not Modified (locked)
- `tests/test_module3a.py`
- `mcp_runtime.py`
- `data/expense_claims.csv`
- All other existing files
