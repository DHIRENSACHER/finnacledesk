# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Module 1: the main.py serves the chatui and the handler.py handles requests and errors and the gemini_client.py isolates the Gemini call and LangSmith @traceable logging verified by 6 unit tests in test_module1.py.
module 3b: added a langgraph agent with a model step and a tool step that loops until it has an answer or hits the 4 call limit and it uses the mcp tools to answer both handbook and claims questions
2.
module 2 : the handbook was split into 12 rules and search for the top 5 matching before gemini answers and then found rules id checks the reply and keeps only rule ids that coame from search results so a made up rule like in 099 is never shown it cited fin 001 with a score of 0.71 in the meal limit test
module 6: the eval suite runs 14 cases in replay mode with recorded answers and all 14 of 14 passed with 0 of 5 answer cases having any hallucination including the normal receipt approved by auto 001 and the hidden instruction receipt sent to manager review
3.
module 3a: only the authenticated employees own claims are returned and the model never gets to see or ask for anyone elses data because the asker id comes from system metadata not the user message
module 3b: the agent is also blocked from even running if the user message mentions another staff id like e012 because a guard checks the message before any ai call and refuses it and the agent is capped at 4 ai calls so it cannot loop forever and ever and ever and ever 
module 4: the agent is not allowed to decide claims itself because decide_claim in claim_rules.py runs in pure python with no ai no files no database and no clock anything unclear like an unknown grade or an amount over the meal limit goes to manager_review instead of approval and duplicates fin 008 or expired dates fin 003 are refused in order
module 5: the agent cannot approve claims that need human review and instead a manager has to click an approve or reject link signed with a secret key so no one can fake or change it
4. Module 1: call_gemini in gemini_client.py retries up to 3 times with exponential backoff (1s, then 2s) then raises gemini API error, which handler.py turns into a friendly apology.
5. Module 1: Only the user's message_text and system_instruction go to Gemini; api keys stay in env and are never pushed.
6.
module 2 the handbook search uses embeddings and cosine similarity in chromadb to find the top 5 closest rules by meaning the found rule id also uses a python set of the rule ids from the search results.
module 4: decide_claim in claim_rules.py builds a python set of vendor and date pairs from earlier_claims so each duplicate check fin 008 is one lookup however many claims there are and uses a rule card dict for grade meal limits 1500 2000 2500 and the 30 day deadline verified by 11 unit tests in test_module4.py
module 5: it uses an hmac sha256 signature with constant time comparison to catch any tampered link and one guarded database update that checks if the claim is still waiting so only the first click wins
7. Module 1: call_gemini() times the full call and reads exact token counts from response for langsmith.
module 2 searching the handbook and answering my meal limit question used 800 total tokens and took 3.95 seconds.
module 6: running all 14 eval cases took 16 ai calls with 16k somthing input tokens and 1.5k output costing 0.0090$ per run with a median latency of 3.73 seconds per case
8. Module 1: The server UI handler.py and test_module1.py were given, and the implementation of  call_gemini() in gemini_client.py using the G.U.I.D.E. workflow was done. passing all 6 unit tests.
module 2 build_index.py, handbook_search.py, and tests in test_module2.py were given with three empty functions, and i implemented split_into_rules, search, and found_rule_ids using the guide workflow. all 6 unit tests and all 8 checks in check.py passed.
