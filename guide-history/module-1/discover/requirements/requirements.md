# Requirements — Module 1: Fill `call_gemini()`

## Goal

Add the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so that
FinnacleDesk can ask Gemini a question and get back a reply with accurate token counts.

---

## Functional requirements

### FR-1 — Ask Gemini and return the reply

`call_gemini` must call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and
`client.models.generate_content(model=MODEL_NAME, contents=message_text,
config=types.GenerateContentConfig(system_instruction=system_instruction))`.

It must return a dict with:
- `reply`: the answer text (`""` if the response carries no text).
- `usage_metadata`: `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}` — read
  from `response.usage_metadata.prompt_token_count`, `candidates_token_count`, `total_token_count`.
  These numbers must never be estimated or hard-coded.
- `duration`: the total seconds the call took (a float ≥ 0), including any retries.

**Tested by:** `test_it_returns_the_answer`, `test_it_returns_the_real_token_counts`,
`test_it_sends_the_question_and_the_instruction`, `test_it_reports_how_long_the_call_took`.

### FR-2 — Retry on failure, give up after three attempts

If the API call raises any exception, retry. At most 3 attempts in total, waiting 1 second before
the second attempt and 2 seconds before the third. After 3 failures, raise `GeminiAPIError` with
a short message so `handler.py` can return a friendly reply to the employee.

**Tested by:** `test_a_failure_is_retried`, `test_it_gives_up_after_three_attempts`.

---

## Guardrails (what must never happen)

| Rule | How the code enforces it |
|---|---|
| The API key must stay in `.env`, loaded via `load_dotenv()`, and must never be printed, logged, written to any file, or committed to version control. | The key is read with `os.getenv("GEMINI_API_KEY")` only inside the client constructor; it is never stored in a variable that gets logged; `.env` is listed in `.gitignore`. |
| Token counts must never be invented. | They are always read from `response.usage_metadata`; there is no fallback number. |
| The `@traceable` decorator must stay in place. | The decorator is in the given file and is not touched. |
| No other given file is changed. | Only `gemini_client.py` body is written. |

---

## How each requirement is tested

- FR-1 is covered by four unit tests in `tests/test_module1.py` using a fake Gemini client (no key needed).
- FR-2 is covered by two unit tests in the same file.
- The full end-to-end check runs with `uv run ask.py "What is FinnacleDesk?" --as E012` and
  `uv run check.py`.
