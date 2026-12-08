#!/usr/bin/env bash
# Compiles Assets/Scripts/Core + the tests with Mono and runs them. Prints one PASS/FAIL line.
# --update-shipped: record new content ids in Tools/CoreTests/shipped_ids.txt.
# Needs: apt-get install -y mono-mcs mono-runtime
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p Tools/CoreTests/out
mcs -warnaserror -nologo -out:Tools/CoreTests/out/CoreTests.exe \
  $(find Assets/Scripts/Core -name '*.cs') Tools/CoreTests/Tests.cs
mono Tools/CoreTests/out/CoreTests.exe "$@"
