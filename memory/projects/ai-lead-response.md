# AI Lead Response

**Status:** Active business (from README).
**What it is:** Automation for local service businesses. It texts back missed calls, follows up on every
lead and books the visit, so the work they miss still gets done.

## Building blocks to reuse (see memory/context/ai-app-library.md)
- Voice answering grounded in the client's own site/docs: awesome-llm-apps `customer_support_voice_agent`
  (Firecrawl crawls the client site → Qdrant → OpenAI voice agent).
- Answers that cite sources and refuse when unsure (safer for customer-facing use): `agentic_typed_rag_pydanticai`.
- Free/local version for demos: `local_rag_agent` (Llama 3.2 + Qdrant, no keys).
- Prospecting: `web_scraping_ai_agent` (directory scraping) + `ai_competitor_intelligence_agent_team`.
- Always-on pattern (scheduled follow-ups/briefs): `always_on_hn_briefing_agent` (ADK + FastAPI scheduler).

## Marketing
- Animated Short "The Plumber Who Missed 40 Calls" is the first ad-style story for it.
