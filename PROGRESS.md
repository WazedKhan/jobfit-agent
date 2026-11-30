# Progress

The single source of truth for where JobFit Agent stands. A new chat reads this first, before suggesting anything.

Last updated: 2026-11-30 (session 8)

## The goal

**(Reset 2026-11-30, session 8.)** The Evaboot deadline has passed, so the video is no longer the finish line.

In my words: treat JobFit as a **production app**. It is a portfolio project, but most importantly it is a **learning project**: more and more companies are putting LLMs into their apps and want developers who can handle that well. MLOps is the next thing to learn, but not now.

The product does not change: a small agent that reads a job post and says Apply or Skip, with a match %, gaps and resume highlights, and that is **measured** (eval numbers) and **observable** (tracing).

What "production" means in concrete terms, and what "done" is, is still open (see Open questions). Until it is decided, the critical path below stays the working order.

Anything that doesn't move the critical path forward goes in the parking lot, not into today's work.

**Scope (settled 2026-11-27, do not reopen):** the agent is for jobs **outside Bangladesh** only: remote roles open to someone in Bangladesh, or onsite/hybrid roles abroad with visa or relocation support. Local Bangladesh jobs are not a target. Don't design fields, rules or tests for local BD jobs, and don't ask about it again.

## Rules for Claude (anti-drift)

1. **Before suggesting anything,** read this file, `git log --oneline | head`, and the newest entries in `LEARNING.md`. If git or `LEARNING.md` is newer than "Last updated" above, this file is stale: update it first.
2. **Work only on the "Now" item below.** If something else comes up (a bug, an idea, a cool test), add it to the parking lot with one line and go back to "Now".
3. **Before proposing a test or feature, ask:** does this move the critical path forward? If not, park it.
4. **Don't redo work that's already logged.** Check `LEARNING.md` entry titles before suggesting a break test.
5. **At the end of every session,** update this file (where we are, decisions, session log, next) and give me the commit commands. Claude never commits.
6. **Don't guess. Check the code first.** Before suggesting a change, read the actual files involved (and `git status` / `git diff`). Never describe code, field names or behaviour from memory or from this file alone.
7. **Decisions are mine.** Claude can lay out options and trade-offs, but doesn't pick for me or write a decision into this file until I've said it. If Claude made a call to keep work moving, it says so and marks it "Claude's suggestion, not confirmed".
8. **Always fetch the latest docs before using a library.** Before writing or suggesting code that uses a library (google-genai, Pydantic, pytest, Langfuse, httpx, FastAPI, ...), look up its current official docs for the installed version (`uv.lock`). Don't rely on remembered APIs.
9. **Run `git diff` before every commit command.** Before giving me `git add` / `git commit`, run `git status` and `git diff` (and `git diff --staged`) on the real repo. Both of us write code, so changes I made can be outside Claude's sight. Only list files whose changes belong in that commit, and say if anything else is changed (test edits, debug code, files that must not be in git).
10. Follow `CLAUDE.md`: one step at a time, explain the concept first, no em dashes. **Who writes what** (CLAUDE.md): I type the agent logic myself; Claude may give it line by line, always with why. Claude may write utils, file organizing, cleanup and test code directly. Claude may plant **bug drills** (symptom only, hints in levels).
11. **Simple code over clever code.** Write the plainest code that works. If a plain `for` loop and a one-line comprehension give the same result in about the same time, use the `for` loop. No hard-to-read "fancy" code; use something more complex only when there is no simpler option, and say why.
12. **Check `READING.md` before solving a known problem.** For evals, prompt injection, bad or made-up model output, or cost and latency, read the matching article first. The `LEARNING.md` entry for that problem says which advice I used or rejected and what the numbers showed.

## Critical path

| # | Step | Spec milestone | Status |
| --- | --- | --- | --- |
| 0 | v0: job text to Gemini, free-text apply/skip | | done |
| 1 | Structured output: `JobPost` + Pydantic, fallback, run log | M1 | done (break tests #13 to #16) |
| 2 | Deal-breaker rules in Python (`rules.py`) + first pytest tests | M2 | done (11 tests green) |
| 3 | Scoring (LLM) + match % and verdict in Python, `profile.yaml` | M2 | **now** (prompt loader sub-step) |
| 4 | Eval set: 15 labeled jobs, `eval` command, first real numbers | M4 | |
| 5 | Langfuse tracing (replaces the hand-made run log) | M3 | |
| 6 | Improve: fix the top eval failure, bump prompt version, rerun | M5 | |
| 7 | Show it: README diagram + write-up of failures and numbers (format open since the video is no longer required) | M7 | |
| 8 | URL fetch, SQLite, FastAPI | M6 | was "only if time"; may move into the core path now that it's a production app (open question) |

Spec M1 to M7 is the reference. I follow this ladder, which builds the same things in a "simple first, add when needed" order.

## Now

**Step 3: scoring. Current sub-step: the prompt loader is done (`prompt_loader.py`, `string.Template`).**

Where it stands:

- Found the bug through `test_value_containing_placeholder_is_not_substituted_again`: chained `.replace` re-scans text it already inserted, so a job post containing `{profile}` pulled the profile into the job section (reordering the passes only moves the problem).
- Tried `re.sub` with a `fill` callback, then `string.Template`. Chose `Template` (simpler code). Placeholders are now `$name`.
- All tests green on my machine (`uv run pytest`). Committed and pushed: `feat: load_prompt with string.Template, score prompt v1 draft` and `chore: instruction for claude for clean code`.
- After those commits the reflog shows `filter-branch: rewrite`, then `docs: record string.Template decision and session 7 progress`. The `PROGRESS.md` committed there is older than this copy.

Next:

1. Confirm `job.clean.txt` status: was it removed from history by the filter-branch? It is still not in `.gitignore`.
2. Decide what "production" means for this project (see Open questions).
3. Write `LEARNING.md` #17 for the chained-replace bug.
4. Back to the step 3 Learn phase and open questions (profile shape, soft skills, score output pointing back to requirements, bad quote or missing match).

## What's built

Flat files for now (not yet the `jobfit/` package layout from the spec):

| File | What it does |
| --- | --- |
| `models.py` | `Requirement` (text + options) and `JobPost` (title, company, location, work_mode (nullable), open_to_bd, visa_support, relocation_support, years_required, must_haves, nice_to_haves, salary). Title and company must be non-empty. |
| `llm.py` | `generate_json(prompt, schema)`: tries `MODELS` in order (3.6-flash, 3.5-flash, 3.5-flash-lite). SDK retries off, 30 s timeout per call. Falls back on 5xx, 429 and `httpx2.TransportError`. Raises on other 4xx (my bugs). Returns response, model used, attempts. Raises `AllModelsFailed`. |
| `main.py` | Reads `job.txt`, loads `prompts/extract_v2.md` (`PROMPT_VERSION`, filled with its own `str.replace`, not `load_prompt` yet), calls `generate_json`, saves the run (with `prompt_version`) to `runs/` before validating, validates with Pydantic, prints the JSON. Uses relative paths, not `paths.py`. |
| `paths.py` | `BASE_DIR` (repo root from `__file__`), `PROMPTS_DIR`, `RUNS_DIR`, `JOB_FILE`. Works from any working directory. |
| `prompt_loader.py` | `load_prompt(name, **values)`: reads `PROMPTS_DIR/{name}.md` into a `string.Template`, raises `ValueError` if a `$placeholder` (from `get_identifiers()`) has no value, then `substitute` fills all placeholders in one pass (values are never re-scanned). |
| `prompts/extract_v2.md` | Current extraction prompt: field rules for work_mode, open_to_bd, visa_support, relocation_support (v1 kept, had country). |
| `prompts/score_v1.md` | First score prompt draft: met / partial / missing per requirement with evidence, placeholders `$profile` and `$requirements`. Not called by any code yet. |
| `rules.py` | `check_deal_breakers(job) -> list[str]`: remote needs `open_to_bd is True`; onsite, hybrid or null mode needs visa or relocation support. Not called from `main.py` yet. |
| `tests/test_rules.py` | `make_job(**overrides)` helper + 11 parametrized deal-breaker cases, all green. |
| `tests/test_prompts.py` | 8 tests for `load_prompt` (single key, several keys, repeated placeholder, missing template, unfilled placeholder, value containing a placeholder, braces in a value, does not read `job.txt`), `$name` syntax. Patches `prompt_loader.PROMPTS_DIR` to `tmp_path`. |
| `profile.yaml`, `profile.example.yaml` | Exist in the repo; shape not reviewed or decided yet (step 3 open question). |
| `.pre-commit-config.yaml` | ruff-check (`--fix`) then ruff-format on commit. ruff and pre-commit are dev dependencies. |
| `try_models.py` | Lists the models my key can see and sends a tiny prompt to each. |
| `LEARNING.md` | Motto + 5 big lessons at the top, 16 failure entries. |
| `READING.md` | Reading list (Anthropic agents, Hamel evals, applied-llms, Eugene Yan patterns, OWASP LLM Top 10 2026, swyx AI engineer), each tagged with the JobFit step it helps. Notes per article still empty. |
| `docs/spec.md`, `CLAUDE.md`, `README.md` | Spec, working rules, public README. |

pytest 9.2 is a dev dependency; `pythonpath = ["."]` in `pyproject.toml` so tests can import the flat modules.

Not in git: `.env`, `job.txt`, `runs/`, `profile.yaml`. `job.clean.txt` was tracked and pushed and is still not in `.gitignore`; whether the filter-branch removed it from history is unconfirmed.

## Decisions (with date)

- 2026-11-21: LLM only does what code can't (reading the post, matching evidence). Rules, math and verdict in Python.
- 2026-11-21: field names `open_to_bd`, `must_haves`, `nice_to_haves`. Code and docs must match.
- 2026-11-21: log the exact prompt sent, before validating.
- 2026-11-21: Python 3.15.2, uv 0.13+. Gemini free tier, 3.6-flash first in the list.
- 2026-11-21: don't add fallback models without testing they answer and extract well.
- 2026-11-21: repo is public. No job text, no logs, no secrets in git.
- 2026-11-23: don't fix things I can't measure yet. Extraction issues (wording drift, `work_mode` guessing, and/or in options) wait for the eval set.
- 2026-11-24: deal-breaker rules, `rules.py` returns a list of reasons (empty = pass):
  - Remote: pass only if `open_to_bd is True`. Extraction sets it true for global/worldwide, a country list with Bangladesh, or a region containing it (APAC, Asia, South Asia); false otherwise, including silence.
  - Onsite, hybrid, or `work_mode` null (null treated as onsite): pass only if `visa_support` or `relocation_support` is True. (The original "pass if the job is in Bangladesh" part was reversed on 2026-11-27, see below.)
  - Relocation offered passes even if visa is explicitly false. Reason: missing a good lead costs more than checking a wrong job by hand. Watch the False Apply count in step 4.
- 2026-11-24: added `relocation_support: bool | None`, made `work_mode` nullable, added `country` (no reason was logged; it was a stand-in for the "in Bangladesh" check).
- 2026-11-24: prompts live in `prompts/<name>_vN.md`, version saved in every run. v1 is not committed or evaluated yet, so it can still change; after the first commit, changes go to v2.
- 2026-11-24: skip reason texts "Remote role not open to Bangladesh" and "Role outside Bangladesh without visa or relocation support". (Claude's suggestion, not confirmed.)
- 2026-11-27: scope is jobs outside Bangladesh only. No local-BD pass rule, no `based_in_bd` field. Closes the A/B/C open question.
- 2026-11-27: remove `country`. It duplicated `location` and no rule needs it. `location` stays as plain data (shown in output), never used in a rule.
- 2026-11-23: break tests stop at step 1. Validation-failure test moved to the parking lot so step 2 can start. (Claude's suggestion, not confirmed.)
- 2026-11-30: prompt values are data and must never be treated as template. Placeholders are filled in a single pass over the template (`load_prompt`), not with chained `str.replace`.
- 2026-11-30: prompt loader uses `string.Template` (`$name` placeholders), not `re.sub` with `{name}`. Reason: simpler code, no regex or callback. Cost: a literal `$` in a prompt file must be written `$$`. Loader lives in `prompt_loader.py` at the repo root.
- 2026-11-30: Evaboot deadline passed. The video is no longer the goal. Treat JobFit as a production app; it is a portfolio project but mainly a learning project for LLM integration. MLOps later, not now.
- 2026-11-30: keep a `READING.md` of standard articles and check it before solving a known LLM-app problem (rule 12). JobFit is a workflow (prompt chaining), not an agent, in Anthropic's terms.
- 2026-11-30: who writes what. I type the agent logic myself (Claude can give it line by line, each with why) so it goes into muscle memory. Claude can write non-core code directly: utils, organizing, cleanup, tests. Claude can plant bugs for me to fix (I may Google and ask for help). Drills on `drill/NN-name` branches, never on `main`: Claude's suggestion, not confirmed.

## Open questions

- **What "production" means here (new, session 8).** Which of these are in: an API (FastAPI), storage of results (SQLite/Postgres), Docker, CI running tests, config and secrets handling, error handling and retries, cost/latency budget, tracing and evals. And what counts as "done" (or a v1 release) now that the video is gone.
- `job.clean.txt`: confirm the filter-branch removed it from history, then add it to `.gitignore`.
- Skip reason wording: an onsite Dhaka job would get "Role outside Bangladesh without visa or relocation support" (correct skip, wrong text). Reword to e.g. "Onsite role without visa or relocation support", or keep. Not urgent.
- Time budget: per model vs total per run. Data: normal calls take 18 to 27 s against a 30 s limit (#16); worst run took 63 s (#15).
- Soft skills as must-haves ("Empathy", "Curious mindset"): decide in step 3.
- Step 3: shape of `profile.yaml` (skill list, free-text facts, or both). Evidence quotes need something quotable.
- Step 3: how a score result points back to its requirement (echo the text, or an index). Wording drifts between runs (#13, #16).
- Step 3: what code does when an evidence quote is not found in the profile, or the score call returns fewer matches than requirements.

## Parking lot (noticed, not now)

Each item says when it comes back.

- MLOps (model/prompt versioning, deployment, monitoring at scale): after the core app works end to end with evals and tracing.
- Switch `main.py` to `load_prompt` and `paths.py` (it still uses its own `str.replace` and relative paths): when the score call is wired into `main.py` in step 3. `extract_v2.md` still uses `{job_post}`, so this needs `extract_v3.md` with `$job_post` (prompt change, new version).
- `LEARNING.md` entry #17 for the chained-replace bug (what broke, how found, fix, regression test, interview line): before the step 3 commit.
- Validation-failure break test: when the spec's "retry once on validation failure" is added.
- `work_mode` guessing ("onsite" for Wolt, #16): `work_mode` is now nullable and v1 says "do not guess"; Wolt came back null once. Measure in step 4 eval.
- Requirement wording and `options` drift between runs (#13, #16): eval matching must not use exact strings (step 4).
- "And" read as "or" in `options` (#11), `options` undefined for single requirements (#15): fix in step 3 when scoring can show the effect.
- Prompt injection works on 3.5-flash-lite (#14): fix in step 6 (Improve), with a regression case in the eval set.
- Total time budget per run: decide before step 5.
- Test `gemini-3.1-flash-lite` / `gemini-2.5-flash-lite` as last-resort fallback: optional, only if outages block work.
- Remote job at a Bangladeshi company passes (`open_to_bd` is true). Fine for now; revisit only if it shows up in the eval set.
- Kafka scheduled search (I want to learn Kafka): after v1, not now.

## Gotchas

- The Gemini SDK uses `httpx2`, not `httpx`. Catch `httpx2` errors (#12).
- A listed model may still 404 (2.5-flash).
- The same 30 s timeout can come back as a 504 from Google or a `ReadTimeout` on my side.
- Copying a job page can pick up browser extension text (Simplify). Check `job.txt`.
- If `PROGRESS.md` is open in the editor while Claude writes it, saving the editor tab overwrites Claude's update (happened twice on 2026-11-30). Reload the tab from disk before saving.
- Chained `str.replace` for several placeholders re-scans inserted values: a `{profile}` inside the job text gets replaced too. Fill templates in one pass.
- `string.Template`: a literal `$` in a prompt file raises `ValueError` unless written `$$`. `$` inside a value is fine.
- The repo copy of `PROGRESS.md` can fall behind the project copy (session 8 found this). The project copy is the source of truth; copy it into the repo before committing.

## Session log

- 2026-11-21 (session 1): v0, structured output, fallback + timeouts, run log, `LEARNING.md` #1 to #12.
- 2026-11-22 (session 2): break tests: same job 3 runs (#13), prompt injection (#14), timeout changes output shape (#15). This file wasn't updated, which caused session 3 to repeat a test.
- 2026-11-23 (session 3): reran the same-job test on one model (#16: consistent is not correct). Rewrote this file to stop drift; added rules 6 to 8 (check code first, decisions are mine, latest library docs) here and in `CLAUDE.md`. Added "My motto" with dated evidence to the top of `LEARNING.md`. Step 2 not started. Next chat: start at the "Now" section, beginning with the `open_to_bd = null` decision.
- 2026-11-24 (session 4): settled the deal-breaker rules (null handling, relocation, remote eligibility). Added `relocation_support`, nullable `work_mode`, `country`. Moved the prompt to `prompts/extract_v1.md` with version in run logs. Wolt run: `work_mode` now null instead of a guess (one run, not proof). Wrote 13 rule tests. Next chat: decide A/B/C for the BD location field, then I write `rules.py`.
- 2026-11-27 (session 5): installed uv. Settled scope (jobs outside BD only), dropped `country` (prompt `extract_v2`), no `based_in_bd`. Wrote `rules.py`; 11 tests green. Committed and pushed.
- 2026-11-28 (session 6): Claude reviewed `rules.py` (no changes needed) and re-ran the tests (11 passed). Started step 3 Learn phase. Added `paths.py`, `prompt_loader.py` (`load_prompt`), `tests/test_prompts.py`, `prompts/score_v1.md`.
- 2026-11-30 (session 7): `test_value_containing_placeholder_is_not_substituted_again` exposed the chained `str.replace` bug. Learned `re.sub` with a callback (one pass, inserted values never re-scanned), then `string.Template`. Chose `Template`; moved the loader to `prompt_loader.py`, switched tests and `score_v1.md` to `$name`, enabled the last 2 tests (8 pass). Added pre-commit with ruff. Added rule 11 (simple code over clever code). Committed and pushed. Found `job.clean.txt` tracked in git. Next chat: decide on `job.clean.txt`, `LEARNING.md` #17, then step 3 Learn phase.
- 2026-11-30 (session 8): Evaboot deadline passed. Goal reset: production app, mainly for learning LLM integration; MLOps parked for later. Found the repo `PROGRESS.md` is behind the project copy and a `filter-branch` rewrite in the reflog. Added `READING.md` and rule 12. Set "who writes what" and bug drills in `CLAUDE.md` (also updated its goal and M7). Learned the names: AI engineering, LLMOps, and that JobFit is a workflow, not an agent.
