# WBLH Claude kit: install on your computer

Puts everything Claude learned into Claude on your desktop:
- **Skills** (personal, so every project gets them): animated-shorts-studio (3D ink episodes +
  flat 2D fast lane), youtube-content-system, first-reader, scope-creep-detector,
  dependency-doctor, commit-archaeologist. They go in `~/.claude/skills/` (Windows:
  `C:\Users\<you>\.claude\skills\`).
- **Memory bank** (`CLAUDE.md` + `memory/`) in the folder you work in, e.g. your Video Studio folder.
  An existing CLAUDE.md is backed up first, never lost.
- **Video engine tools**: three.js, Playwright's Chromium, and the pinned Python packages.

## Windows
1. Unzip `wblh-claude-kit.zip` (right-click → Extract All).
2. In the unzipped folder, Shift + right-click → "Open PowerShell window here", then run (use your
   real folder path):
   ```
   powershell -ExecutionPolicy Bypass -File install.ps1 -Project "C:\Users\<you>\Video Studio"
   ```
   If it says Node, Python or ffmpeg is missing, run the `winget install ...` line it prints, then
   run the command again.
3. Fully quit Claude (tray icon near the clock → Quit), then reopen it.

## Mac / Linux
```
unzip wblh-claude-kit.zip && cd wblh-claude-kit && bash install.sh "$HOME/Video Studio"
```
Then quit and reopen Claude.

## Try it
Open the project folder in Claude Code (desktop app or terminal) and say:
- "make a flat short about octopus hearts" (fast 2D explainer, ~5-15 min)
- "give me 10 animated short ideas about strange history" (3D ink episode)
- "be my first reader" with a script or landing page

## claude.ai only (no Claude Code)
Upload single skills instead: Customize → Skills → Upload, one file from `dist/skills/*.skill`.
The video engines need Node + ffmpeg on a real computer, so rendering works best in Claude Code.

## Notes
- ElevenLabs voices: set `ELEVENLABS_API_KEY` in your environment (optional; free voices work without it).
- Updating: download the new kit and run the installer again; old skill folders are kept as `.bak-<date>`.
