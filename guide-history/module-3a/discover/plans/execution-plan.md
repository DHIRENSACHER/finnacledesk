# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This includes:
- An empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- The `@mcp.tool()` decorated function `get_my_expense_claims`
- Logic to read `asker_id` from meta, validate it exists, read the CSV, filter by employee, sort newest first, return JSON

**Why here:** This is the MCP server file where tools live. The pattern is already established by `search_handbook`.

**Order:** Work from inside out: helper function (if needed), Pydantic model, then the tool function itself.

## Tests to Write

No new test files needed. The locked tests in `tests/test_module3a.py` already cover:
- Tool exists
- Returns only the asker's claims
- Sorts newest first
- Returns all described fields
- Takes no inputs
- Refuses calls with no asker
- Returns `[]` for unknown employees

**Verification:** Run `uv run pytest tests/test_module3a.py` and `uv run tools_check.py` with different employee IDs.

## What We Will Not Do

1. **Not changing** `mcp_runtime.py`: it already passes `asker_id` in meta correctly
2. **Not changing** `tests/test_module3a.py`: the tests are locked
3. **Not changing** `handler.py` or the agent logic: part 3b (later) adds the agent that calls this tool
4. **Not adding** authentication: the desk already authenticates; we trust `asker_id` in meta
5. **Not caching** the CSV: read fresh on every call per requirements
6. **Not creating** a separate CSV reader module: the tool is small enough to include CSV reading inline

## Implementation Note

The CSV reading will use Python's `csv.DictReader` to parse `data/expense_claims.csv`. The file path will be relative to the project root, which we can get from `Path(__file__).parent.parent` (since server.py is in `finnacle_mcp_server/`).
