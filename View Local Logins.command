#!/bin/zsh
# 2026-12-28 · Keep initial local passwords off the website and out of the archive.
set -eu
cd "${0:A:h}"
if [[ ! -x .venv/bin/python ]]; then
  print 'Run Start Food Rescue.command first.'
else
  .venv/bin/python laptop.py --accounts
fi
read -r '?Press Return to close.'
