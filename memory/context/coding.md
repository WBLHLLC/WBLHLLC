# How we write code at WBLH

Every lesson from the videos we learned (see memory/learnings/video-lessons.md), translated into
coding practice. The short version lives in CLAUDE.md under "Coding rules".

## 1. Start from a template, not a blank file (awesome-llm-apps reel)
- Before building any AI feature (voice agent, RAG bot, scraper, research/agent team, scheduled
  agent), check `memory/context/ai-app-library.md` for an Apache-2.0 template and adapt it.
- **Read every file of anything we copy or install** (we did this for all four skills we installed:
  first-reader, scope-creep-detector, dependency-doctor, commit-archaeologist). Look for network
  calls, subprocess calls, and writes outside the project.
- Keep the template's LICENSE and add a NOTICE saying where it came from and what we changed.
- Templates are demos: pin versions, add error handling and input validation, move keys to `.env`
  (never committed), and write a test before calling it ours.

## 2. Never ship version 1: draft → independent critic → fix → repeat (3D Shorts tutorial)
- After writing non-trivial code, get a review from a **fresh** agent that sees the code, not our
  reasoning (Agent tool, or the `code-review` / `second-opinion` / `find-bugs` skills). It reports
  findings with file:line and a failing input; we fix and re-review until nothing real is left.
- Same stopping rule as the video loop: stop when the critic finds nothing real, after 3 rounds, or
  when two rounds make no progress (then tell the owner what's limiting it).

## 3. Heavy lifting in scripts, small inputs for Claude (Free Shorts Kit tutorial)
- If a job is long or produces bulky output, put the deterministic work in a script that takes a
  small input file and prints a short summary (like `flat_short.py`: 15-line short.json in,
  12-line storyboard.txt + one JSON line out). Claude reads summaries, not per-frame data or logs.
- Long runs go in the background (`run_in_background`) and report when done. Show a cheap preview
  (stills, a dry run, a sample) before the expensive full run.

## 4. Deterministic and measurable
- Same input → same output. No unseeded randomness (the engines use `hash()`, never `Math.random()`),
  so bugs reproduce and tests are stable.
- "Done" means measured: tests pass, plus a check that proves the result (assemble.py prints audio
  levels, frozen and black spans; for apps, run them and look at the screen). Report failures as they are.

- Pipes hide failures: `cmd | tail` exits 0 even when `cmd` crashed. Use `set -o pipefail` (or no
  pipe) for anything whose success we report, and check that the expected output file exists.
- Long jobs: test the full length, not just one sample. A per-item leak only shows at the end (the
  3D renderer leaked textures per shot and crashed at 35.8 s of 39 s). Measure resource counts
  across a long run (see the memcheck approach in commit 8d6ba29) and dispose what each step owns.

## 5. Free first, with a fallback chain
- Default to free/local options; paid services are opt-in and each step that costs money says so.
- Chain providers so one outage doesn't stop the work (voice: ElevenLabs → Edge → Piper).
  Log which one actually ran.
- Never route Claude Code or app traffic through third-party "free model" gateways.

## 6. Departments own files (3D Shorts tutorial's parallel passes)
- When several agents work at once, give each its own files or fields so edits never collide.
  Shared files get one owner.

## 7. Before commit: the three code skills
| When | Skill | Command |
|---|---|---|
| Before every commit/PR | scope-creep-detector | `python3 .claude/skills/scope-creep-detector/scripts/scope_creep.py --repo . --base origin/main --intent "<what this change is for>"`, then split or justify anything flagged |
| When a manifest changes (requirements.txt, pyproject.toml, package.json) | dependency-doctor | `python3 .claude/skills/dependency-doctor/scripts/dep_doctor.py <manifest>` (offline; `--online` only with the owner's OK; it sends package names to pypi.org) |
| Before deleting or rewriting code that looks odd | commit-archaeologist | `python3 .claude/skills/commit-archaeologist/scripts/archaeologist.py <file> [--lines a-b]`: find out why it exists first |
| READMEs, docs, landing copy, release notes | first-reader | "be my first reader": where readers drop off |

## 8. Small, reviewable changes
- One feature per branch/PR. scope-creep-detector flagged our first content branch at 51 files /
  6.5K lines, too big to review well. Split skills, memory and engine work into separate PRs.

## 9. Originality and licensing
- Learn formats and techniques from others; never copy someone's code, assets or look without a
  licence that allows it. Bundled fonts/assets keep their licence files (e.g. Patrick Hand, OFL).
