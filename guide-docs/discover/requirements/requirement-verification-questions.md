# Requirement Verification Questions: Module 3a

## Question 1: What should happen when an employee has no expense claims?
The CSV shows some employees have no claims (E015, E018, E033, E036, E037 are in employees.csv but not in expense_claims.csv).

**Options:**
- A. Return an empty JSON list `[]` **(Recommended)**
- B. Return an error message stating "No claims found"
- C. Return `null`
- D. Other (please describe)

**Why A:** An empty list is cleaner for the AI model to handle and consistent with "here are your claims" (there happen to be zero).

**[Answer]:** A. Return an empty JSON list `[]`.

---

## Question 2: What fields should the tool return for each claim?
The CSV has: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

**Options:**
- A. All fields from the CSV **(Recommended)**
- B. All fields except decided_by (since it's internal)
- C. Only the fields mentioned in the prompt: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on
- D. Other (please describe)

**Why A:** More data helps the AI answer more questions, and decided_by is useful context (auto-approved vs manager-approved).

**[Answer]:** A. All fields (every column) from `data/expense_claims.csv`. Keep an empty `decided_by` as an empty value, and keep dates as `YYYY-MM-DD`.

---

## Question 3: How should the tool handle a malformed or missing CSV file?
During development or if the file gets deleted.

**Options:**
- A. Raise a clear error that the data file is missing or unreadable **(Recommended)**
- B. Return an empty list
- C. Let Python's default exception propagate
- D. Other (please describe)

**Why A:** A clear error helps diagnose the issue quickly during development and in production.

**[Answer]:** A. Raise a clear error that the data file is missing or unreadable. Read the CSV file on every call rather than caching it in memory.

---

## Question 4: Should amount values be returned as strings or numbers?
The CSV stores amounts as integers (650, 900, 1840, etc.).

**Options:**
- A. Return as integers (e.g., `4200`) **(Recommended)**
- B. Return as strings (e.g., `"4200"`)
- C. Return as floats (e.g., `4200.0`)
- D. Other (please describe)

**Why A:** The CSV has integers, they represent rupees (whole numbers), and JSON supports numbers natively.

**[Answer]:** A. Return as integers (whole numbers, as they are in the file, with no ₹ sign).

---

## Question 5: Should the tool validate that the asker_id matches an employee in employees.csv?
The test expects E999 (unknown employee) to get an empty list.

**Options:**
- A. No validation needed; just filter claims by the asker_id **(Recommended)**
- B. Validate against employees.csv and raise an error for unknown employees
- C. Validate and log a warning but still return results
- D. Other (please describe)

**Why A:** The test expects `[]` for E999, and the security model (asker from meta) means the system already authenticated them.

**[Answer]:** A. No validation needed; just filter claims by the `asker_id`. If `asker_id` is missing from `_meta`, raise an error that uses the word "asker" (e.g., "No asker_id in request metadata").

---

## Question 6: What should the tool's docstring emphasize for the AI model?
The model reads the docstring to understand when and how to use the tool.

**Options:**
- A. That it takes NO input and returns only the authenticated user's claims **(Recommended)**
- B. The detailed CSV structure and field meanings
- C. Security warnings about not sharing claims
- D. Other (please describe)

**Why A:** The key point for the model is "no input needed, you get the authenticated user's data automatically."

**[Answer]:** A. That it takes NO input at all (reads who is asking from `_meta`), returns only the authenticated user's claims newest first by `expense_date`, and describes each field and its format (dates as `YYYY-MM-DD`, amounts in rupees).

---

## Assumptions

Based on the prompt and existing code, I'm assuming:

1. **CSV file path:** The claims file is at `data/expense_claims.csv` relative to the project root (following the pattern of how `handbook_search.py` likely works).

2. **Date format in CSV:** Dates are stored as YYYY-MM-DD strings and will be returned as-is.

3. **Status values:** The CSV shows "approved" and "pending" as valid status values; no validation needed.

4. **Sorting:** "Newest first" means sort by `expense_date` descending, with `submitted_on` as a tiebreaker if needed.

5. **Error message wording:** When asker_id is missing from meta, raise ValueError with a message like "No asker_id in request metadata" (clear for debugging).

6. **Empty Pydantic model:** The input model will be an empty BaseModel subclass with no fields, ensuring the JSON schema has no properties.
