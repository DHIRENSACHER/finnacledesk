# Test Report - Module 2

## Summary
All tests pass. The three functions implement RAG over the handbook: parsing rules, searching by semantic similarity, and filtering hallucinated rule IDs.

## Test Results

### 1. Unit Tests (pytest)
**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✅ All passed
```
======================================== 6 passed, 1 skipped in 0.81s =========================================
```

**Details:**
- `test_the_handbook_splits_into_its_12_rules` - PASSED: split_into_rules() extracts 12 rules from handbook
- `test_each_rule_has_its_id_title_and_text` - PASSED: FIN-001 has correct structure, contains "2,500", doesn't contain "FIN-003"
- `test_the_closest_rule_comes_first` - PASSED: search() returns FIN-003 first with fake embedder
- `test_passages_are_best_first_with_all_their_fields` - PASSED: passages sorted by score, all fields present
- `test_only_rule_ids_the_search_found_are_kept` - PASSED: found_rule_ids() filters out FIN-099
- `test_a_made_up_rule_is_never_shown_as_a_source` - PASSED: handler uses found_rule_ids() to prevent hallucinations
- `test_live_the_meal_question_finds_fin_001` - SKIPPED: live test (runs only with RUN_LIVE=1)

### 2. Index Building
**Command:** `uv run build_index.py`

**Result:** ✅ Success
```
  - Rules indexed: 12
```

The index built successfully with all 12 rules embedded and stored in ChromaDB.

### 3. Meal Limit Question
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ FIN-001 cited
```json
{
  "reply": "Your meal limit depends on your grade, as set out in rule HR-017 and rule FIN-001...",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

The reply mentions both FIN-001 and HR-017, but only FIN-001 appears in citations (because only FIN-001 was in the search results). This demonstrates correct filtering.

### 4. Hallucination Test
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ No citation for FIN-099
```json
{
  "reply": "The handbook passages provided do not contain any information about rule FIN-099...",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

No "citations" field appears in the response, correctly preventing the made-up rule FIN-099 from being shown as a source.

### 5. Code Quality Checks
**Command:** `uv run check.py`

**Result:** ✅ All 8 checks passed
```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

## Success Criteria Verification

1. ✅ `uv run pytest tests/test_module2.py` passes (live test skipped) - **Quote:** "6 passed, 1 skipped in 0.81s"
2. ✅ `uv run build_index.py` ends with "Rules indexed: 12" - **Quote:** "Rules indexed: 12"
3. ✅ `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 - **Quote:** citations list contains `{"id": "FIN-001", "title": "Meals", "score": 0.71}`
4. ✅ `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099 - **Quote:** No "citations" field in response
5. ✅ `uv run check.py` passes every line - **Quote:** "Results: 8/8 checks passed"

## Implementation Notes

### split_into_rules()
Uses `RULE_ID_PATTERN.finditer()` to find all rule headings, then extracts text between consecutive headings. Each rule dict contains rule_id, title, text (stripped), and full_content in the format required for embedding.

### search()
Calls `embed_question()` to vectorize the question, queries ChromaDB with TOP_K=5, and builds passage dicts with scores computed as `max(0, min(1, 1 - distance))`. The FileNotFoundError from `open_collection()` propagates naturally if the index is missing.

### found_rule_ids()
Uses regex `RULE_ID.findall()` to extract all rule IDs from the reply, deduplicates while preserving order, then filters to keep only IDs that appear in the passages. This prevents hallucinated rule IDs from becoming sources.

