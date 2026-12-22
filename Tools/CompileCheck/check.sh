#!/usr/bin/env bash
# Compiles Core (no Unity references allowed) and Game (against UnityStubs.cs). Fails on any warning.
# Game is compiled again for each platform with code of its own (SaveFiles.cs), side by side.
# Then the size check (Tools/SizeCheck): files over 3000 lines or methods over 300 fail.
set -euo pipefail
cd "$(dirname "$0")/../.."
python3 Tools/SizeCheck/sizecheck.py
mkdir -p Tools/CompileCheck/out
CORE=$(find Assets/Scripts/Core -name '*.cs')
mcs -warnaserror -nologo -target:library -out:Tools/CompileCheck/out/Core.dll $CORE
mcs -warnaserror -nologo -target:library -out:Tools/CompileCheck/out/Game.dll \
  -r:Tools/CompileCheck/out/Core.dll Tools/CompileCheck/UnityStubs.cs $(find Assets/Scripts/Game -name '*.cs')
# The Android and iOS defines without LEMROV_NOTIFY: the notifications package has no stubs.
pids=()
for p in UNITY_EDITOR UNITY_ANDROID UNITY_IOS UNITY_STANDALONE_WIN; do
  mcs -warnaserror -nologo -target:library -d:$p -out:Tools/CompileCheck/out/Game.$p.dll \
    -r:Tools/CompileCheck/out/Core.dll Tools/CompileCheck/UnityStubs.cs $(find Assets/Scripts/Game -name '*.cs') &
  pids+=($!)
done
for pid in "${pids[@]}"; do wait "$pid"; done
mcs -warnaserror -nologo -target:library -out:Tools/CompileCheck/out/Editor.dll \
  Tools/CompileCheck/UnityStubs.cs $(find Assets/Scripts/Editor -name '*.cs')
echo "COMPILE OK"
