#!/usr/bin/env bash
set -euo pipefail
MACHIN="${MACHIN:-machin}"
"$MACHIN" encode words.src > words.mfl
"$MACHIN" build words.mfl -o machin-words
echo "built ./machin-words"
