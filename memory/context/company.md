# Company context

## WB Legacy Holdings LLC
Holding company that builds and owns businesses meant to last; each has its own customers, offer and
revenue, run in-house. Site: wblegacyholdings.com. Repo: github.com/WBLHLLC/WBLHLLC.

## Repo layout
| Path | What |
|---|---|
| `CLAUDE.md` | memory hot cache + standing rules |
| `memory/` | glossary, projects, context, learnings |
| `.claude/skills/youtube-content-system/` | YouTube system skill |
| `.claude/skills/first-reader/` | beta-reader skill (Apache-2.0, from awesome-llm-apps) |
| `.claude/skills/scope-creep-detector/`, `dependency-doctor/`, `commit-archaeologist/` | code-review helpers (Apache-2.0, from awesome-llm-apps); how/when: `memory/context/coding.md` |
| `skills/animated-shorts-studio/` | animated Shorts engine (3D ink + flat 2D); run `setup.sh` once |
| `dist/wblh-claude-kit.zip` | desktop installer: all skills → `~/.claude/skills`, memory bank → project folder (built by `tools/desktop-kit/build.sh`; rebuild after any skill/memory change) |
| `dist/skills/*.skill` | one uploadable package per skill for claude.ai (Customize → Skills → Upload) |
| branch `website-brand-film` | brand film assets + About page section |

## Owner's computer
**GW_Workspace**, project folder **Video Studio**. It's in the Remote Control list but not offered to
cloud sessions, so cloud Claude can't reach it; install there with `dist/wblh-claude-kit.zip`.

## Connected tools (in Claude sessions)
Video/media: vidIQ (YouTube research, titles, thumbnails), Runway, Fal, Canva. Hosting: Netlify,
Vercel. Business: Gmail, Google Drive/Docs/Sheets/Calendar, Stripe, Shopify, QuickBooks (via plugin),
Apollo/Lusha/RocketReach (leads). Composio is the preferred connector for app actions.
Cloud sandbox limits: Edge TTS is blocked (use Piper); ElevenLabs needs a key.
