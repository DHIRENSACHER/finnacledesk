# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text from the handbook, should the text include everything between the rule's heading and the next heading, including bullet points and block quotes?

**Options:**
- A. Yes, include all content (paragraphs, bullets, block quotes) between headings ✓ **Recommended**
- B. Only include plain paragraph text, exclude formatted content
- C. Only include the first paragraph after the heading
- D. Other (please describe)

**Reasoning:** The tests check that FIN-001's text contains "2,500" (which appears in a block quote with bullet points), so we need all content between headings.

**[Answer]:** A. Include all content (paragraphs, bullets, block quotes) from the end of the rule's heading (found with the given `RULE_ID_PATTERN`) to the start of the next rule heading, or to the end of the handbook, so no rule ever runs into the next one. Skip any section with no valid rule ID.

---

## Question 2: Score calculation from ChromaDB
ChromaDB's query() returns distances. Should the score be clamped to [0, 1] after computing 1 - distance, or can we assume ChromaDB cosine distances are always in [0, 2]?

**Options:**
- A. Clamp to [0, 1] using max(0, min(1, 1 - distance)) ✓ **Recommended**
- B. Trust that 1 - distance will always be in [0, 1]
- C. Use the raw distance as the score
- D. Other (please describe)

**Reasoning:** The requirement says scores are "from 0 to 1" and "kept between 0 and 1". Clamping ensures we never violate this contract even if ChromaDB returns unexpected values.

**[Answer]:** A. 1 minus the cosine distance that Chroma returns, clamped between 0 and 1, so a higher score always means a closer match. Return passages best first (in the order Chroma returns them). Return an empty list only when the search finds nothing; if the index hasn't been built, the given `open_collection()` raises a clear error asking to run `build_index.py`, and `search()` must not catch that error so I see it.

---

## Question 3: Rule ID matching in found_rule_ids()
When searching for rule IDs in the reply, should we match case-sensitively (FIN-001 only) or case-insensitively (fin-001, Fin-001, FIN-001)?

**Options:**
- A. Case-sensitive only (FIN-001) ✓ **Recommended**
- B. Case-insensitive (any capitalization)
- C. Normalize to uppercase before matching
- D. Other (please describe)

**Reasoning:** The handbook uses uppercase format consistently (FIN-001), and the RULE_ID pattern expects uppercase letters. The existing handler code and tests use uppercase, so case-sensitive matching aligns with the system.

**[Answer]:** A. Case-sensitive exact match only (FIN-001), as the given `RULE_ID` pattern in `handbook_search.py` does.

---

## Question 4: Order of rule IDs in found_rule_ids()
If the reply mentions "FIN-001" twice (e.g., at the start and in a later sentence), should FIN-001 appear once or twice in the returned list?

**Options:**
- A. Each rule ID appears at most once, in order of first mention ✓ **Recommended**
- B. Each rule ID appears every time it's mentioned (duplicates allowed)
- C. Deduplicate but keep all occurrences in order
- D. Other (please describe)

**Reasoning:** The function returns "rule IDs the reply mentions" (plural IDs, not mentions), and handler.py uses the result to build a citations list where each rule appears once. The test shows a reply with "FIN-001" appearing twice but expects it once in the result.

**[Answer]:** A. Plain Python with no AI call: return each rule ID once, in the order the reply first names it, and keep only IDs that the search returned. Why: a made-up rule ID (like FIN-099) must never become a source, the AI can be wrong about which rules it cited, and a check in code gives the same result every time.

---

## Assumptions

1. **Whitespace handling:** Leading and trailing whitespace in rule text will be stripped, but internal whitespace (line breaks, indentation in block quotes) is preserved.

2. **Full content format:** The `full_content` field follows the exact format `"{rule_id} {title}\n\n{text}"` as shown in the docstring and test assertion.

3. **Empty rules:** If a rule heading appears with no text before the next heading (edge case), we include it with empty text rather than skipping it.

4. **ChromaDB query results:** The `collection.query()` returns a dict with `ids`, `distances`, and `metadatas` lists in parallel, where index 0 is the best match.

5. **TOP_K handling:** If the handbook has fewer than TOP_K rules total, `search()` returns all available rules, not exactly TOP_K.

6. **No regex in reply parsing:** The RULE_ID pattern in `found_rule_ids()` uses the module-level `RULE_ID` regex (`r"\b[A-Z]+-\d{3}\b"`), which finds word-bounded rule IDs anywhere in the reply text.

