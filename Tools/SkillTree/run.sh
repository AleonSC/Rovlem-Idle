#!/usr/bin/env bash
# Skill tree page: every skill, what it brings in and at what level, from the game's content as it is now.
# Writes Tools/SkillTree/out/skill_tree.html (open it in a browser). Needs Mono and Pillow.
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p Tools/SkillTree/out
mcs -warnaserror -nologo -out:Tools/SkillTree/out/SkillTree.exe $(find Assets/Scripts/Core -name '*.cs') Tools/SkillTree/SkillTree.cs
mono Tools/SkillTree/out/SkillTree.exe Tools/SkillTree/out/data.json
python3 Tools/SkillTree/build.py
