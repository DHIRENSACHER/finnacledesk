# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Add split_into_rules()
**What:** Implement the `split_into_rules(text)` function that parses cleaned handbook markdown into a list of rule dictionaries.

**Why:** The given code downloads and cleans the handbook, but needs this function to extract the 12 individual rules before embedding them.

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- Extract text between each heading and the next (or end of file)
- Build a dict for each rule with `rule_id`, `title`, `text` (stripped), and `full_content` in the format `"{rule_id} {title}\n\n{text}"`
- Return the list in handbook order

### 2. `handbook_search.py` - Add search()
**What:** Implement the `search(question)` function that returns the TOP_K closest handbook passages to a question.

**Why:** This is the core RAG retrieval step that finds relevant rules before giving them to Gemini.

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection (let any FileNotFoundError propagate)
- Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract parallel lists from the result: `ids`, `distances`, `metadatas`
- Build a list of passage dicts, each with metadata fields plus `score = max(0, min(1, 1 - distance))`
- Return the list (already in best-first order from ChromaDB)

### 3. `handbook_search.py` - Add found_rule_ids()
**What:** Implement the `found_rule_ids(reply, passages)` function that filters rule IDs from the reply to only those the search found.

**Why:** Prevents hallucinated rule IDs (like FIN-099) from appearing as sources in the UI.

**Changes:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply text
- Deduplicate while preserving order (use a dict or seen set with a list)
- Build a set of valid IDs from `passages` (each passage's `rule_id` field)
- Filter the reply's IDs to keep only those in the valid set
- Return the filtered list in order of first mention

## Tests to Write

No new tests needed - the locked `tests/test_module2.py` covers all three functions:
- `test_the_handbook_splits_into_its_12_rules` - tests split_into_rules() returns 12 rules
- `test_each_rule_has_its_id_title_and_text` - tests FIN-001 has correct structure
- `test_the_closest_rule_comes_first` - tests search() with fake index
- `test_passages_are_best_first_with_all_their_fields` - tests search() result format
- `test_only_rule_ids_the_search_found_are_kept` - tests found_rule_ids() logic
- `test_a_made_up_rule_is_never_shown_as_a_source` - tests end-to-end with handler
- `test_live_the_meal_question_finds_fin_001` - manual check with real index

## What We Will Not Do

- **Not changing:** Given helpers (`open_collection()`, `embed_question()`, `clean_markdown()`), the download logic, embedding logic, ChromaDB setup in `build_index.py`, `handler.py`, `main.py`, UI files, or the locked test file
- **Not adding:** Score threshold filtering, passage re-ranking, multi-turn context handling, or automatic index updates
- **Not creating:** New test files (the locked tests are sufficient)

## Verification Steps

After implementing the three functions:
1. Run `uv run pytest tests/test_module2.py` - all tests pass (live test skipped)
2. Run `uv run build_index.py` - ends with "Rules indexed: 12"
3. Run `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
4. Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - no citation for FIN-099
5. Run `uv run check.py` - all checks pass

