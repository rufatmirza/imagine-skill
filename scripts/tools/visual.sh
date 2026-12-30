#!/bin/zsh
# Makes the one PNG visual of a proposal in <fit>/visuals/<id>.png. Needs a Mac (uses swift).
#
# UI proposal (before screenshots first, then after screenshots; captions in the same order):
#   <fit>/tools/visual.sh ui P-008 "P-008 Tab bar" "Before: home|After: Today tab" before.png after.png
#
# Non-UI proposal (table spec in <fit>/visuals/specs/<id>.md, format at the top of table.swift):
#   <fit>/tools/visual.sh table P-001 [width, default 1500]
#
# Contact sheet of many screenshots (4 columns):
#   <fit>/tools/visual.sh sheet out.png shot1.png shot2.png ...
set -euo pipefail
here=${0:a:h}
out=$here/../visuals
mkdir -p $out/specs

case "${1:-}" in
  ui)
    id=$2; title=$3; captions=$4; shift 4
    SHEET_TITLE="$title" SHEET_CAPTIONS="$captions" swift $here/sheet.swift $out/$id.png $# 400 "$@"
    ;;
  table)
    id=$2
    swift $here/table.swift $out/specs/$id.md $out/$id.png ${3:-1500}
    ;;
  sheet)
    target=$2; shift 2
    swift $here/sheet.swift $target 4 300 "$@"
    ;;
  *)
    sed -n 2,12p "$0"; exit 1;;
esac
