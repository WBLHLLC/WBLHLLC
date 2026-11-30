#!/usr/bin/env bash
# WBLH Claude kit installer for macOS / Linux.  Usage:  bash install.sh "/path/to/Video Studio"
set -e
KIT="$(cd "$(dirname "$0")" && pwd)"; PROJECT="${1:-$PWD}"; SK="$HOME/.claude/skills"; TS=$(date +%Y%m%d%H%M%S)
mkdir -p "$SK" "$PROJECT"
echo "1/4 Installing skills into $SK"
for d in "$KIT"/skills/*/; do n=$(basename "$d"); [ -e "$SK/$n" ] && mv "$SK/$n" "$SK/$n.bak-$TS" && echo "   kept old $n as $n.bak-$TS"; cp -R "$d" "$SK/$n"; echo "   + $n"; done
echo "2/4 Memory bank into $PROJECT"
[ -f "$PROJECT/CLAUDE.md" ] && cp "$PROJECT/CLAUDE.md" "$PROJECT/CLAUDE.md.bak-$TS" && echo "   backed up your existing CLAUDE.md"
cp "$KIT/project/CLAUDE.md" "$PROJECT/CLAUDE.md"; cp -R "$KIT/project/memory" "$PROJECT/"
echo "3/4 Checking tools"
for t in node python3 ffmpeg; do command -v $t >/dev/null || { echo "   Missing $t (mac: brew install node python ffmpeg). Install it, then re-run."; exit 1; }; done
echo "4/4 Video engine dependencies"
bash "$SK/animated-shorts-studio/setup.sh"
echo "Done. Restart Claude so it finds the new skills, then open \"$PROJECT\" in Claude Code."
