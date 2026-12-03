#!/bin/sh
# 以 NDK 編譯 sgrun（Git Bash）。輸出到 outputs/phone-native/sgrun（不進 Git）。
set -e
NDK_BIN=${NDK_BIN:-/c/Users/DefaultUser/AppData/Local/Android/Sdk/ndk/27.1.12297006/toolchains/llvm/prebuilt/windows-x86_64/bin}
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=${OUT:-$HERE/../../outputs/phone-native}
mkdir -p "$OUT"
"$NDK_BIN/aarch64-linux-android30-clang.cmd" -O2 -Wall -Wextra -Wno-unused-parameter -o "$OUT/sgrun" "$HERE/sgrun.c"
echo "built $OUT/sgrun"
