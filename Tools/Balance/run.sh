#!/usr/bin/env bash
# Balance report: bots play the real Core (Assets/Scripts/Core). Usage: Tools/Balance/run.sh [hours=12]
# Needs: apt-get install -y mono-mcs mono-runtime
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p Tools/Balance/out
mcs -warnaserror -nologo -out:Tools/Balance/out/Balance.exe $(find Assets/Scripts/Core -name '*.cs') Tools/Balance/Balance.cs
mono Tools/Balance/out/Balance.exe "$@"
