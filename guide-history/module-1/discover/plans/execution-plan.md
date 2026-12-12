# Execution Plan — Module 1

## Files that change

| File | What changes |
|---|---|
| `gemini_client.py` | Body of `call_gemini()` only. Everything above the function stays exactly as given. |

## Files that do NOT change

`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`,
`tests/conftest.py`, `pyproject.toml`, `.env`, `.gitignore`.

## Work, in order

1. Write the body of `call_gemini()`:
   - Start a timer.
   - Define an inner function that makes one Gemini call and returns the response.
   - Wrap that inner function with tenacity's `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` so it retries on any exception.
   - If all three attempts fail, tenacity raises its own error; catch it and re-raise as `GeminiAPIError`.
   - On success, read `response.text` (default `""`) and the three token counts from `response.usage_metadata`.
   - Stop the timer and return the dict.

2. Run `uv run pytest tests/test_module1.py` and confirm all 6 non-live tests pass.

3. Run `uv run ask.py "What is FinnacleDesk?" --as E012` and confirm the reply and non-zero token counts print.

4. Run `uv run check.py` and confirm every line is PASS.

## What this plan does NOT do

- No changes to retry logic for specific HTTP status codes (out of scope; Q1 answer was "any exception").
- No conversation history (Module 3).
- No image support (out of scope for Module 1).
