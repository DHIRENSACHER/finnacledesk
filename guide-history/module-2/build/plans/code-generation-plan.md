# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement split_into_rules() in build_index.py
- [x] Read the existing build_index.py to understand the context and location
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all matches with their span positions
- [x] Loop through matches, extracting each match's groups: group(1) = rule_id, group(2) = title
- [x] For each rule, calculate text boundaries: start = match.end(), end = next match.start() or len(text)
- [x] Extract and strip the text: `text[start:end].strip()`
- [x] Build the full_content string: `f"{rule_id} {title}\n\n{text}"`
- [x] Create dict with keys: rule_id, title, text, full_content
- [x] Return list of all rule dicts in handbook order

### Step 2: Implement search() in handbook_search.py
- [x] Read the existing handbook_search.py to understand the context and location
- [x] Call `embed_question(question)` to get the embedding vector (list of floats)
- [x] Call `open_collection()` to get the ChromaDB collection (let any error propagate)
- [x] Query ChromaDB: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract from result dict: `ids[0]`, `distances[0]`, `metadatas[0]` (each is a list)
- [x] Loop through parallel lists with zip() to build passage dicts
- [x] For each passage, compute score: `max(0.0, min(1.0, 1.0 - distance))`
- [x] Build dict with metadata fields (rule_id, title, text, source) plus score
- [x] Return list of passage dicts (already in best-first order from ChromaDB)

### Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- [x] Deduplicate while preserving order: use dict.fromkeys() or manual loop with seen set
- [x] Build a set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Filter the deduplicated reply IDs to keep only those in the valid set
- [x] Return the filtered list

### Step 4: Run tests
- [x] Run `uv run pytest tests/test_module2.py` and verify all tests pass (except live test skipped)
- [x] Check the pytest summary line shows all passed

### Step 5: Build the index
- [x] Run `uv run build_index.py` to build the real index with all 12 rules
- [x] Verify the output ends with "Rules indexed: 12"

### Step 6: Test with ask.py
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001 in the citations list
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation appears for FIN-099 (made-up rule)

### Step 7: Run check.py
- [x] Run `uv run check.py` to verify code style and linting
- [x] Verify all checks pass (every line shows PASS)

### Step 8: Write test report
- [x] Document all test results with actual quoted output
- [x] Confirm all success criteria are met

