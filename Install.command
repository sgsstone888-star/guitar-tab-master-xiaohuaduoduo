#!/bin/bash
# Copy only the bundled skill. No downloads, elevated permissions or shell changes.
set -eu
base="$(cd "$(dirname "$0")" && pwd)"
src="$base/guitar-tab-teaching"
root="${CODEX_HOME:-$HOME/.codex}/skills"
dest="$root/guitar-tab-teaching"
if [ ! -f "$src/SKILL.md" ] || [ ! -f "$src/scripts/render.py" ]; then
    echo "Extract the entire ZIP first. 请先完整解压安装包。"
    exit 1
fi
mkdir -p "$root"
if [ -e "$dest" ] || [ -L "$dest" ]; then
    echo "Already installed. Existing files kept. 已有同名 Skill，文件未改动。"
    echo "$dest"
    exit 0
fi
mkdir "$dest"
cp -R "$src/." "$dest/"
echo "Guitar Tab Master · 扒谱大神-小花朵朵"
echo "Installed · 已安装到 $dest"
echo "Restart Codex. Ask it to check Python, FFmpeg and the sample lesson."
echo "请重启 Codex，让它检查 Python、FFmpeg 并试跑示例。"
