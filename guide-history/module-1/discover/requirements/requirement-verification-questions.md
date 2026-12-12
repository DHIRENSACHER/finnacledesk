# Requirement Verification Questions — Module 1

These are the only questions whose answers could change what I build.
Please fill in the `[Answer]:` line under each one.

---

## Q1 — What counts as a retryable error?

The prompt says retry when Gemini fails, but Gemini can fail in different ways.
Should I retry on **any** exception from the API call, or only on specific ones
(for example, only server-side errors like 503, and not client errors like 400 Bad Request)?

- **A** Retry on any exception. *(simplest; might hide bad requests)*
- **B** Retry only on server/network errors (5xx, timeouts, connection errors); let 4xx errors
  (bad key, bad request) fail immediately.
- **C** Use tenacity's default (any exception), but let it be configurable later.
- **D** Other (please describe).

**Recommended:** A — the locked tests raise a plain `RuntimeError` to simulate failure, and
  `test_it_gives_up_after_three_attempts` expects exactly 3 attempts regardless of error type,
  so the tests only pass if we retry on any exception.

[Answer]:
Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them

---

## Q2 — What should `reply` be when the response text is missing?

The docstring says return `""` (empty string) if Gemini gives no text.
Is that the right behaviour, or should a missing text be treated as an error?

- **A** Return `""` as the docstring says.
- **B** Treat a missing reply as an error and retry.
- **C** Raise `GeminiAPIError` immediately (no retry).
- **D** Other (please describe).

**Recommended:** A — the docstring is explicit, and `handler.py` already handles an empty reply gracefully.

[Answer]:
Return the empty string as it is.
---

## Assumptions I am already making

(I will act on these unless you tell me otherwise before I write the requirements.)

1. **Retry on any exception.** The locked test raises a plain `RuntimeError`; the only way all tests
   pass is to retry on every exception type.

2. **`duration` covers the whole operation.** The timer starts before the first attempt and stops after
   the last one (whether it succeeds or fails), so retries are included in the reported time.

3. **`pyproject.toml` versions stay as they are.** I checked the import names and they match the
   installed packages; no version changes needed.

4. **No new files except `guide-docs/`.** The only application file I will touch is `gemini_client.py`.
