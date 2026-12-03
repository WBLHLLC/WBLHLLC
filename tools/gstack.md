# gstack

**Repo:** https://github.com/garrytan/gstack (MIT license, by Garry Tan, CEO of Y Combinator)

gstack adds slash commands to Claude Code so it works like a small engineering team.

| Command | What it does |
|---|---|
| `/office-hours` | Pushes back on an idea and writes a design doc before any code |
| `/autoplan` | Reviews the plan from CEO, design and engineering angles |
| `/review` | Reads your changes for bugs that pass tests but break production |
| `/qa` | Tests the site in a real browser, fixes bugs, adds tests |
| `/gstack-ship` | Runs tests and reviews, then opens a pull request |

## Install (on your computer, once)

```bash
git clone --single-branch --depth 1 https://github.com/garrytan/gstack.git ~/.claude/skills/gstack && cd ~/.claude/skills/gstack && ./setup
```

Needs Claude Code, Git and Bun. Setup also adds hooks to `~/.claude/settings.json`, including a guard against destructive commands. See the repo's `docs/install.md` and `docs/uninstall.md`.

Start with `/review` on a branch that has changes.
