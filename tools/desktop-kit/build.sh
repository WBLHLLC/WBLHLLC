#!/usr/bin/env bash
# Build dist/wblh-claude-kit.zip (desktop installer) and one .skill per skill (claude.ai upload).
set -e
REPO="$(cd "$(dirname "$0")/../.." && pwd)"; OUT="$REPO/dist"; TMP="$(mktemp -d)"; K="$TMP/wblh-claude-kit"
mkdir -p "$K/skills" "$K/project" "$OUT"
cp -R "$REPO/skills/animated-shorts-studio" "$K/skills/"
for s in youtube-content-system first-reader scope-creep-detector dependency-doctor commit-archaeologist; do cp -R "$REPO/.claude/skills/$s" "$K/skills/"; done
find "$K/skills" \( -name node_modules -o -name __pycache__ -o -name .first-reader \) -prune -exec rm -rf {} +
# Desktop CLAUDE.md: skills live in ~/.claude/skills, not inside the repo
sed -e 's#`skills/animated-shorts-studio/`#`~/.claude/skills/animated-shorts-studio/`#g' \
    -e 's#in `\.claude/skills/`#in `~/.claude/skills/`#g' -e 's#`\.claude/skills/first-reader/`#`~/.claude/skills/first-reader/`#g' \
    -e 's#python3 \.claude/skills/#python3 ~/.claude/skills/#g' \
    "$REPO/CLAUDE.md" > "$K/project/CLAUDE.md"
cp -R "$REPO/memory" "$K/project/"
sed -i.bak -e 's#python3 \.claude/skills/#python3 ~/.claude/skills/#g' "$K/project/memory/context/coding.md" && rm "$K/project/memory/context/coding.md.bak"
cp "$REPO/tools/desktop-kit/install.ps1" "$REPO/tools/desktop-kit/install.sh" "$REPO/tools/desktop-kit/README.md" "$K/"
rm -f "$OUT/wblh-claude-kit.zip"; (cd "$TMP" && zip -qr "$OUT/wblh-claude-kit.zip" wblh-claude-kit)
mkdir -p "$OUT/skills"; for d in "$K"/skills/*/; do n=$(basename "$d"); rm -f "$OUT/skills/$n.skill"; (cd "$K/skills" && zip -qr "$OUT/skills/$n.skill" "$n"); done
rm -f "$OUT/animated-shorts-studio.skill"  # superseded by dist/skills/
rm -rf "$TMP"; ls -la "$OUT" "$OUT/skills"
