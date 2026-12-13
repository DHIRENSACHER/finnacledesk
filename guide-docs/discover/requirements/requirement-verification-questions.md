# Requirements Verification Questions

## Question 1: Date comparison boundary
When checking if a claim is within the 30-day deadline, should we:
- **A. Compare as calendar dates only (recommended)** — A claim from Nov 9 on Dec 9 is exactly 30 days old and passes; Nov 8 is 31 days old and fails.
- B. Include time-of-day — Use datetime with hours/minutes for the comparison.
- C. Use business days only — Exclude weekends and holidays.
- D. Other (please describe)

**Recommendation:** A. The docstring says "30 days passes, 31 fails" and we receive `today` as a `date` object, not a datetime. Calendar-day arithmetic is simplest and matches the test expectations.

[Answer]:

## Question 2: Vendor normalization
When comparing vendor names for duplicates, "Cafe  Aroma" should match "CAFE AROMA". Should we:
- **A. Normalize to uppercase, collapse all whitespace to single spaces (recommended)** — Simple and covers the stated requirement.
- B. Also handle punctuation differences (e.g., "Cafe-Aroma" vs "Cafe Aroma").
- C. Use fuzzy matching for typos.
- D. Other (please describe)

**Recommendation:** A. The docstring explicitly says "ignoring capitals and extra spaces" — nothing about punctuation or fuzzy matching. Keep it simple.

[Answer]:

## Question 3: Unknown grade handling
If a claim has an empty grade ("") or a grade not in the rules (e.g., "4"), should we:
- **A. Send to manager_review with decided_by="" (recommended)** — The docstring says "anything not clearly fine goes to a person."
- B. Refuse the claim with a specific rule_id.
- C. Assume a default grade.
- D. Other (please describe)

**Recommendation:** A. The docstring states explicitly: "otherwise 'manager_review' with decided_by '' (for example over the meal limit, or no limit known for the grade)."

[Answer]:

## Question 4: Check order and early exit
If a claim fails multiple rules (e.g., both duplicate and over deadline), should we:
- **A. Check all three rules, return the first failure in order: FIN-008, then FIN-003, then meal limit (recommended)** — The docstring says "in this order" and the test `test_a_duplicate_wins_over_the_deadline` confirms this.
- B. Stop at the first failing rule and skip the remaining checks.
- C. Report all failures.
- D. Other (please describe)

**Recommendation:** A. The test shows a duplicate that is also past the deadline returns FIN-008, which means duplicates are checked before deadline. We'll check all rules but decide based on the first failure.

[Answer]:

## Question 5: Checks structure
Each check in the returned list should include `rule_id`, `name`, `checked`, and `passed`. For the `checked` field, should we:
- **A. Write a plain-English description of what was compared (recommended)** — e.g., "₹2,600 against the grade 3 limit of ₹2,500" or "expense date 2026-11-08 is 31 days old, over the 30-day limit."
- B. Use a structured format like JSON.
- C. Use technical/code-like format.
- D. Other (please describe)

**Recommendation:** A. The test `test_each_check_says_what_was_compared` only checks that `check["checked"]` is truthy (non-empty) and is a string. Plain English is clearest for humans reviewing the decision.

[Answer]:

## Assumptions
1. The `claim` dict always has the required keys: `employee_id`, `grade`, `vendor`, `expense_date`, `amount`.
2. The `rules` dict always has `meal_limit` (a dict mapping grade strings to floats) and `max_age_days` (an int).
3. The `earlier_claims` list contains dicts with at least `vendor` and `expense_date` keys.
4. The `expense_date` values in both `claim` and `earlier_claims` are strings in YYYY-MM-DD format, which we convert to `date` objects for comparison.
5. The `today` parameter is already a `date` object.
6. We will check all three rules every time and record the results, but the decision logic will prioritize refusals in the specified order (duplicate first, then deadline).
