#!/usr/bin/env bash
# Compiles Assets/Scripts/Core + the tests with Mono and runs them. Prints one PASS/FAIL line.
# --update-shipped: record new content ids in Tools/CoreTests/shipped_ids.txt.
# --update-theme: rewrite the generated colour-scheme USS (Core/Cosmetics/ThemeColors.cs).
# Needs: apt-get install -y mono-mcs mono-runtime
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p Tools/CoreTests/out
mcs -warnaserror -nologo -out:Tools/CoreTests/out/CoreTests.exe \
  $(find Assets/Scripts/Core -name '*.cs') Tools/CoreTests/*.cs
mono Tools/CoreTests/out/CoreTests.exe "$@"
