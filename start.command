#!/bin/sh
# macOS: double-click to run WTFTD from source (the counterpart of start.bat). Needs Python 3.14+ (compression.zstd).
cd "$(dirname "$0")"
for PY in python3.14 python3 ""; do
  [ -n "$PY" ] && "$PY" -c "import compression.zstd" 2>/dev/null && break
done
[ -n "$PY" ] || { echo "Python 3.14+ is required: https://www.python.org/downloads/"; read -r _; exit 1; }
"$PY" -m wtftd "$@"
