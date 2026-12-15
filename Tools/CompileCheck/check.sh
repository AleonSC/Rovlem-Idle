#!/usr/bin/env bash
# Compiles Core (no Unity references allowed) and Game (against UnityStubs.cs). Fails on any warning.
# Then the size check (Tools/SizeCheck): files over 3000 lines or methods over 300 fail.
set -euo pipefail
cd "$(dirname "$0")/../.."
python3 Tools/SizeCheck/sizecheck.py
mkdir -p Tools/CompileCheck/out
CORE=$(find Assets/Scripts/Core -name '*.cs')
mcs -warnaserror -nologo -target:library -out:Tools/CompileCheck/out/Core.dll $CORE
mcs -warnaserror -nologo -target:library -out:Tools/CompileCheck/out/Game.dll \
  -r:Tools/CompileCheck/out/Core.dll Tools/CompileCheck/UnityStubs.cs $(find Assets/Scripts/Game -name '*.cs')
mcs -warnaserror -nologo -target:library -out:Tools/CompileCheck/out/Editor.dll \
  Tools/CompileCheck/UnityStubs.cs $(find Assets/Scripts/Editor -name '*.cs')
echo "COMPILE OK"
