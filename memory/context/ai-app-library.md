# AI App Library: awesome-llm-apps

**Source:** https://github.com/Shubhamsaboo/awesome-llm-apps (learned 2026-11-30 from a Code Nova reel,
https://www.facebook.com/share/r/1ADwBg826G/). ~140K stars, 100+ agents, skills and RAG apps.
**License:** Apache-2.0, so we can clone, modify, ship and sell, keeping the license + attribution.

## How to use it (the reel's whole method)
1. Find the app in the README catalog.
2. Give a coding agent (Claude Code) the clone command + the app's folder, e.g.
   `git clone --depth 1 https://github.com/Shubhamsaboo/awesome-llm-apps.git` then
   `cd awesome-llm-apps/<folder>`.
3. Ask Claude to build/adapt it for our use. Most apps are one Python file + `requirements.txt`,
   run with `streamlit run <file>.py`, and need 1-3 API keys.
Agent skills install in one line: `npx skills add https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/agent_skills/<name>`
(or copy the folder into `.claude/skills/`). **Read every file before installing**; we did for first-reader.

Our rules when using it:
- Treat it as starting templates, not finished products: pin versions, add error handling, no keys in code.
- Free-first (CLAUDE.md rule): prefer local/open models (Llama, Gemma, DeepSeek, Qdrant local) when a
  template offers a local version; say when a step needs a paid key.
- Keys go in a `.env` (never committed). Credentials for this cloud environment go through the
  environment's secret settings, never chat.

## Most useful for WB Legacy Holdings
| Need | Template (folder) | Stack / keys |
|---|---|---|
| **AI Lead Response**: answer callers from the client's own docs | `voice_ai_agents/customer_support_voice_agent` | OpenAI Agents SDK + voice, Firecrawl (crawls client site), Qdrant; OPENAI + FIRECRAWL keys |
| AI Lead Response: grounded answers with citations, refuse when unsure | `rag_tutorials/agentic_typed_rag_pydanticai` | Pydantic AI, Anthropic or OpenAI |
| AI Lead Response: fully local/free knowledge bot | `rag_tutorials/local_rag_agent`, `agentic_rag_embedding_gemma` | Llama 3.2 / EmbeddingGemma + Qdrant, no API keys |
| Prospect lists (scrape directories, websites) | `starter_ai_agents/web_scraping_ai_agent` (has `local_ai_scrapper.py`) | ScrapeGraphAI + Playwright; OpenAI or local model |
| Competitor teardowns for sales pitches | `advanced_ai_agents/multi_agent_apps/agent_teams/ai_competitor_intelligence_agent_team` | Agno, Firecrawl, DuckDuckGo; OpenAI |
| Sales battle cards | `.../agent_teams/ai_sales_intelligence_agent_team` | Google ADK; GOOGLE_API_KEY (Gemini, free tier) |
| Pre-meeting briefs for client calls | `advanced_ai_agents/single_agent_apps/ai_meeting_agent` | |
| Market research / strategy | `.../single_agent_apps/ai_consultant_agent`, `ai_deep_research_agent` | Firecrawl, OpenAI Agents SDK |
| Scheduled agent that emails/Slacks a daily brief (pattern for "always-on" services) | `always_on_agents/always_on_hn_briefing_agent` | Google ADK + FastAPI scheduler; Gemini |
| **YouTube**: research a niche by chatting with competitor videos | `advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos` | Embedchain + youtube-transcript-api; OpenAI |
| YouTube/podcast: turn an article into narrated audio | `starter_ai_agents/ai_blog_to_podcast_agent` | Agno, Firecrawl, ElevenLabs |
| Scripts/articles: research + write + edit | `advanced_ai_agents/single_agent_apps/ai_journalist_agent` | Agno, SerpAPI, OpenAI |
| Landing page critique + improved version | `.../agent_teams/multimodal_uiux_feedback_agent_team` | Gemini |
| Cut LLM costs 30-90% | `advanced_llm_apps/llm_optimization_tools/` (Toonify, Headroom) | |
| Learn agent frameworks | `ai_agent_framework_crash_course/` (Google ADK, OpenAI Agents SDK) | |

## Installed from it
- **first-reader** agent skill → `.claude/skills/first-reader/` (Apache-2.0, NOTICE file). Simulated
  beta readers who read a draft one passage at a time and report where they lose interest and what
  they remember. Use it as the final check on Shorts scripts, video descriptions, emails and landing
  copy ("be my first reader"). Stdlib Python, offline; its only network use is a 127.0.0.1 feed.

## Rest of the catalog (one line each, for search)
Agent skills: project-graveyard, scope-creep-detector, commit-archaeologist, dependency-doctor,
advisor-orchestrator-worker, thinking-out-loud, self-improving-agent-skills.
Standalone: ExcaliFlow (hand-drawn animated diagrams, MCP app), Needle (semantic page search extension),
Ripple (Google Doc consistency), Take Back Your TV.
Starters: data analysis (CSV/Excel Q&A), medical imaging, meme generator (browser), music generator,
travel agent, x402 paying agent, Gemini multimodal (video analysis), mixture of agents, xAI finance,
OpenAI research agent.
Advanced: home renovation (Nano Banana), DevPulse, VC due diligence, research planner, system architect,
financial coach, movie production, investment, earnings call analyst, health & fitness, product launch
intelligence, fraud investigation, mental wellbeing, self-evolving agent, news & podcast, Openwork
browser agent, trust-gated research team.
Teams: finance, game design, AG2 research, legal, recruitment, real estate, services agency (CrewAI),
teaching, multimodal coding, multimodal design, travel planner, LLM panel.
Voice: audio tour, insurance claim live team, voice RAG (OpenAI SDK), open-source dictation.
Generative UI: kanban starter, financial coach cards, dashboard canvas, MCP app builder, MCP apps
showcase, shadcn generator, deep research workspace.
Games: 3D PyGame (R1), chess, tic-tac-toe. MCP: browser, GitHub, Notion, travel planner, multi-MCP router,
OpenAI remote MCP bridge, dependency upgrade advisor.
RAG: corrective, autonomous, hybrid search (cloud/local), multimodal, vision, knowledge-graph with
citations, database routing, RAG-as-a-service, Cohere, Deepseek local, Gemini agentic, blog search,
failure diagnostics clinic. Memory apps: arXiv, travel, Llama3 stateful, personalized, local ChatGPT clone,
multi-LLM shared memory. Chat with: GitHub, Gmail, PDF, arXiv, Substack, YouTube.
Fine-tuning: Gemma 3 (Unsloth LoRA), Llama 3.2.
