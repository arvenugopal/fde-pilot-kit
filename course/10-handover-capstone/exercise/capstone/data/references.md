---
title: "References for forward deployed engineers"
source: fde-pilot-kit docs/REFERENCES.md
---

# References for forward deployed engineers

The reading I point people to when they start doing customer-facing AI delivery. Each link was opened and
checked on 23 December 2026. Credit goes to the authors; nothing from these sources is copied into this repo.

## The role

| Link | Why it's worth your time |
|---|---|
| [What are Forward Deployed Engineers, and why are they so in demand?](https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers) (Gergely Orosz, The Pragmatic Engineer, Aug 2025) | Where the role came from at Palantir and how AI companies run it today. Best single overview. |
| [Trading Margin for Moat: Why the Forward Deployed Engineer Is the Hottest Job in Startups](https://a16z.com/services-led-growth/) (Joe Schmidt, a16z, Jun 2025) | The business case: why AI vendors accept services cost to win and keep enterprise accounts. Useful when you need to explain the role to finance. |
| [So You Want to Hire a Forward Deployed Engineer](https://review.firstround.com/so-you-want-to-hire-a-forward-deployed-engineer/) (First Round Review, Feb 2026) | When the role makes sense, what to hire for and how to stop it turning into unpaid consulting. Read it from the candidate side too. |
| [WTF is a forward deployed engineer?](https://posthog.com/blog/forward-deployed-engineer) (Jina Yoon, PostHog, Feb 2026) | Short, plain explainer of how the work differs from product engineering. Good to share with a customer team on day one. |

## Evals

| Link | Why it's worth your time |
|---|---|
| [Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/) (Hamel Husain, Mar 2024) | The case for domain-specific evals and the three levels of testing. The idea behind `fde eval --gate`. |
| [Task-Specific LLM Evals that Do & Don't Work](https://eugeneyan.com/writing/evals) (Eugene Yan, Mar 2024) | Which metrics hold up for classification, extraction, summarisation and safety, and which don't. Use it when choosing graders. |
| [promptfoo](https://github.com/promptfoo/promptfoo) (MIT) | CLI for evals and red-teaming. Pair it with this toolkit when the customer wants a larger attack library. |
| [Ragas](https://github.com/explodinggradients/ragas) (Apache-2.0; the link now forwards to the project's new home) | RAG metrics such as faithfulness and context recall, for when keyword facts are not enough. |

## Building the app

| Link | Why it's worth your time |
|---|---|
| [Building effective AI agents](https://www.anthropic.com/engineering/building-effective-agents) (Anthropic, Dec 2024) | Start with the simplest pattern that works and add agent loops only when they measurably help. The support agent here follows that rule. |
| [The Probabilistic Relevance Framework: BM25 and Beyond](https://staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf) (Robertson and Zaragoza, 2009) | The paper behind the BM25 retriever in `text.py`. Worth knowing before you reach for a vector database. |
| [Ollama](https://github.com/ollama/ollama) (MIT) | Runs open models on a laptop or a customer's own server. The default free model path in this toolkit. |
| [The Twelve-Factor App](https://12factor.net/) | Config in the environment, logs as event streams, disposable processes. The container and Terraform here follow it. |
| [OpenTelemetry semantic conventions for GenAI](https://github.com/open-telemetry/semantic-conventions-genai) | Standard span and metric names for model calls. Use them when the customer already has an observability stack. |

## Security and guardrails

| Link | Why it's worth your time |
|---|---|
| [OWASP Top 10 for LLM Applications 2025](https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/) | The shared vocabulary for LLM risks. Map each customer threat to it and add an `attack` eval item for each. |
| [The lethal trifecta for AI agents](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) (Simon Willison, Jun 2025) | Private data plus untrusted content plus a way to send data out equals a leak. Check every pilot design against it. |
| [Agentic AI and Security](https://martinfowler.com/articles/agentic-ai-security.html) (Korny Sietsma, martinfowler.com, Oct 2025) | Practical mitigations: least privilege, sandboxing, splitting tasks, people in the loop. |
| [Presidio](https://github.com/microsoft/presidio) (MIT) | Full PII detection and anonymisation with NLP models. Swap it in when regex and checksums are not enough. |
| [NeMo Guardrails](https://github.com/NVIDIA-NeMo/Guardrails) (Apache-2.0) | Programmable dialogue rails for conversational apps, for customers who need topic and flow control. |

## Governance (Singapore first, then global)

| Link | Why it's worth your time |
|---|---|
| [Model AI Governance Framework for Generative AI](https://aiverifyfoundation.sg/wp-content/uploads/2024/06/Model-AI-Governance-Framework-for-Generative-AI-6-June-2024.pdf) (IMDA and AI Verify Foundation, 2024) | Nine dimensions from accountability to incident reporting. The handover checklist lines up with it. |
| [Advisory Guidelines on use of Personal Data in AI Recommendation and Decision Systems](https://pdpc.gov.sg/guidelines-and-consultation/2024/02/advisory-guidelines-on-use-of-personal-data-in-ai-recommendation-and-decision-systems) (PDPC Singapore) | How the PDPA applies when personal data goes into AI systems. Read before any pilot touches customer or employee records. |
| [NIST AI 600-1: Generative AI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) (NIST, Jul 2024) | Risk list and suggested actions for GenAI under the NIST AI RMF. Useful for US and multinational customers. |
