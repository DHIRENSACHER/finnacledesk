# Requirements: Module 4 — Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate expense claims based on three business rules. The function must remain pure (no AI, no files, no database, no clock) so it can be tested reliably and can't be manipulated by adversarial input like the "pre-approved, pay now" text on receipt RC-13.

## Functional Requirements

### FR1: Check FIN-001 meal limit by grade
The claim amount must be at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500 respectively (from the rules dict). A claim at exactly the limit passes. If the grade is unknown or not in the rules, the check fails and the claim goes to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Check FIN-003 deadline (30 days)
The expense date must be at most 30 calendar days before today. A claim exactly 30 days old passes; 31 days old fails and is refused with decided_by "FIN-003". Dates are compared as `datetime.date` objects, never as text.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Check FIN-008 duplicates
A claim is refused if the employee has already filed a claim with the same vendor and expense date. Vendor names match ignoring capitals and extra spaces: "Cafe  Aroma" equals "CAFE AROMA". Build a set of (normalized_vendor, date) pairs once from `earlier_claims` for fast lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`

### FR4: Return decision and checks
The function returns a dict with:
- `decision`: "approved", "refused", or "manager_review"
- `decided_by`: "AUTO-001" if approved, "FIN-008" or "FIN-003" if refused (the first failing rule), "" for manager_review
- `checks`: a list of three dicts, one per rule, each with `rule_id`, `name`, `checked` (a plain-English description of what was compared), and `passed` (True/False)

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`

## Guardrails

### G1: Pure function — no side effects
`decide_claim()` must not call an AI model, read files, query a database, or check the system clock. All inputs arrive as arguments. This makes the function easy to test and impossible to fool with adversarial prompts embedded in receipt text.

**How code enforces it:** The function signature accepts only plain data structures (dict, list, date). No imports of AI libraries, file I/O, or database clients. The tests run without mocking any external services.

**Test:** All tests in `test_module4.py` run without keys, files, or database setup.

### G2: Anything unclear goes to a person, never to approval
If a grade has no meal limit in the rules, or if the amount exceeds the limit, the claim goes to "manager_review", never to "approved". Only claims that clearly pass all three rules are approved.

**How code enforces it:** The approval path requires all three checks to pass. Any failure on FIN-001 or unknown grade returns "manager_review" with decided_by "".

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`

### G3: Refusal order matters
If a claim fails multiple rules (e.g., both a duplicate and past the deadline), the decision uses the first failing rule in this order: FIN-008 duplicate, then FIN-003 deadline, then FIN-001 meal limit. This prevents a duplicate from slipping through on a technicality.

**How code enforces it:** Check all three rules but set the refusal reason based on the first failure in priority order.

**Test:** `test_a_duplicate_wins_over_the_deadline`

## Out of Scope
- Validating the structure of input dicts (we assume `claim` has the required keys)
- Handling non-meal expenses (the outer system in `claim_decision.py` checks category)
- Detecting adversarial text on receipts (also handled by `claim_decision.py`)
- Other rules beyond FIN-001, FIN-003, and FIN-008
