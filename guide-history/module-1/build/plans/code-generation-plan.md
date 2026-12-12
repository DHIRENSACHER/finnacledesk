# Code Generation Plan — Module 1

## Steps

- [ ] **Step 1 — Write the body of `call_gemini()`** in `gemini_client.py`.

  The structure in plain words:

  ```
  record start time

  define _call() — one Gemini attempt:
      build client with genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
      call client.models.generate_content(
          model=MODEL_NAME,
          contents=message_text,
          config=types.GenerateContentConfig(system_instruction=system_instruction)
      )
      return the response

  wrap _call with tenacity retry:
      stop after 3 attempts in total
      wait: exponential, multiplier=1, min=1, max=4  (gives ~1 s then ~2 s)
      retry on: any exception

  try:
      response = _call_with_retry()
  except Exception:
      # tenacity raises RetryError (a subclass of Exception) after all attempts fail;
      # any other unexpected exception is also caught here.
      raise GeminiAPIError("Gemini did not respond after 3 attempts.")

  read reply   = response.text or ""
  read tokens  = response.usage_metadata  →  prompt_token_count,
                                              candidates_token_count,
                                              total_token_count
  record end time → duration = end - start

  return {
      "reply": reply,
      "usage_metadata": {
          "input_tokens":  prompt_token_count,
          "output_tokens": candidates_token_count,
          "total_tokens":  total_token_count,
      },
      "duration": duration,
  }
  ```

- [ ] **Step 2 — Run tests** (`uv run pytest tests/test_module1.py`) and quote the summary line.

- [ ] **Step 3 — Run `ask.py`** (`uv run ask.py "What is FinnacleDesk?" --as E012`) and quote the output.

- [ ] **Step 4 — Run `check.py`** (`uv run check.py`) and quote the output.
