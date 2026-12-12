# Requirements - Module 2: RAG over the handbook

## Goal
FinnacleDesk answers Finance questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows only rules that were actually found as sources. This lets the Finance team verify every answer against the handbook.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What:** `split_into_rules()` in `build_index.py` splits the cleaned handbook markdown into 12 individual rules, each with its rule ID, title, text, and full content for embedding.

**How:** Use the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`. Each rule's text runs from the end of its heading to the start of the next rule heading (or end of handbook), including all paragraphs, bullets, and block quotes. The `full_content` field combines them as `"{rule_id} {title}\n\n{text}"` for embedding.

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` pass. FIN-001's text contains "2,500" (from its bullet list) and does not contain "FIN-003" (the next rule).

### FR2: Search by semantic similarity
**What:** `search()` in `handbook_search.py` finds the TOP_K (5) handbook rules closest in meaning to the question, ranked best first, each with a similarity score from 0 to 1.

**How:** Turn the question into a vector using the given `embed_question()`, query the ChromaDB collection with the given `open_collection()`, and compute each passage's score as `max(0, min(1, 1 - distance))` where distance is the cosine distance ChromaDB returns. Return passages in ChromaDB's order (best first), each as a dict with `rule_id`, `title`, `text`, `source`, and `score`. If the index hasn't been built, `open_collection()` raises a clear FileNotFoundError asking to run `build_index.py` - `search()` must not catch this error, letting it propagate so the user sees the actionable message.

**Test:** `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` pass. With the fake embedder, FIN-003 comes first with score > 0.99, and all scores are between 0 and 1, sorted descending.

### FR3: Filter out hallucinated rule IDs
**What:** `found_rule_ids()` in `handbook_search.py` returns only the rule IDs that (1) the reply mentions AND (2) the search actually found, in the order the reply first names them. A rule ID Gemini invents (like FIN-099) never becomes a source.

**How:** Plain Python with no AI call. Use the module-level `RULE_ID` regex (`r"\b[A-Z]+-\d{3}\b"`) to find all rule IDs in the reply text, deduplicate while preserving order of first mention, then filter to keep only IDs that appear in the passages list (by checking each passage's `rule_id` field).

**Test:** `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` pass. When the reply mentions "FIN-099 and FIN-001" but the search found only FIN-001 and FIN-003, the result is `["FIN-001"]`.

## Guardrails

### GR1: No invented sources
**Risk:** Gemini might cite a rule ID that doesn't exist (like FIN-099) or that wasn't in the search results. If shown as a source, the Finance team can't verify it.

**Mitigation:** `found_rule_ids()` uses plain Python (no AI) to filter the reply's rule IDs against the search results. Only IDs that appear in both lists are returned. Handler.py uses this filtered list to build the citations, so a hallucinated ID never reaches the UI.

**Verification:** Test `test_a_made_up_rule_is_never_shown_as_a_source` mocks the full flow: reply mentions FIN-099, but only FIN-001 appears in the search results, so only FIN-001 is a citation.

### GR2: Scores always in valid range
**Risk:** If ChromaDB returns an unexpected distance value (negative, or > 2 for cosine), the score could be outside [0, 1], breaking UI assumptions or sorting.

**Mitigation:** `search()` clamps the score using `max(0, min(1, 1 - distance))` after computing it from ChromaDB's distance. This guarantees every score is between 0 and 1.

**Verification:** Test `test_passages_are_best_first_with_all_their_fields` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

### GR3: Rule boundaries are precise
**Risk:** If a rule's text includes the next rule's heading or content, embeddings become inaccurate and searches return wrong rules.

**Mitigation:** `split_into_rules()` uses regex matching and position tracking to slice text exactly from one heading to the next, excluding the next heading itself. Each rule's text is `text[end_of_heading:start_of_next_heading].strip()`.

**Verification:** Test `test_each_rule_has_its_id_title_and_text` checks that FIN-001's text does not contain "FIN-003".

## Out of Scope
- Multi-turn conversation (history is passed but unused)
- Re-ranking or filtering passages by score threshold
- Highlighting which part of a rule answers the question
- Updating the index when the handbook changes (manual rebuild required)

