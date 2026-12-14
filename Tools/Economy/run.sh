#!/usr/bin/env bash
# Economy report: every coin purchase in hours of income at its level, from the real Core. Usage: Tools/Economy/run.sh [--all]
# Needs: apt-get install -y mono-mcs mono-runtime
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p Tools/Economy/out
mcs -warnaserror -nologo -out:Tools/Economy/out/Economy.exe $(find Assets/Scripts/Core -name '*.cs') Tools/Economy/Economy.cs
mono Tools/Economy/out/Economy.exe "$@"
