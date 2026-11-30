# Reading list

Articles I follow for common problems in LLM apps. Each one is tagged with the JobFit step where it helps.

**How I use this file:** before solving a known problem (evals, prompt injection, bad or made-up model output, cost and latency), I read the matching article first. In the `LEARNING.md` entry for that problem, I write which advice I used or rejected and what my numbers showed.

## What this kind of project is

- **Field:** AI engineering (LLM engineering). Building products on top of existing models through their APIs.
- **Ops side:** LLMOps. Evals, tracing, prompt versioning, cost monitoring.
- **Architecture:** JobFit is a **workflow** (prompt chaining: extract, rules, score, decide), not an agent. The code decides the path, not the model.

## The list

| # | Article | Helps with | JobFit step |
| --- | --- | --- | --- |
| 1 | [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) (Anthropic) | Workflow vs agent, why a fixed path, use the API directly before frameworks | Architecture, README |
| 2 | [Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/) (Hamel Husain) | Eval levels, unit tests for LLM output, looking at traces, pass rate as a product decision | 4 (eval set), 6 (improve) |
| 3 | [What We've Learned From A Year of Building with LLMs](https://applied-llms.org/) (Yan, Bischof, Frye, Husain, Liu, Shankar) | Common pitfalls: output when it shouldn't, hallucinations, dev vs prod data, prompting | 3 (missing evidence), 4, 6 |
| 4 | [Patterns for Building LLM-based Systems & Products](https://eugeneyan.com/writing/llm-patterns/) (Eugene Yan) | Evals, guardrails, defensive UX, caching | 3, 4, 6 |
| 5 | [OWASP Top 10 for LLM Applications 2026](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/) | Prompt injection (still no. 1), cost and resource abuse, output handling | 6 (injection fix, #14), time/cost budget |
| 6 | [The Rise of the AI Engineer](https://www.latent.space/p/ai-engineer) (swyx) | What the role is, how to describe this project in a job search | Job search, README |

## Notes per article

Add a short line here after reading each one: the one idea I'm taking into JobFit.

- 1:
- 2:
- 3:
- 4:
- 5:
- 6:
