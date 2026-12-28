#!/bin/zsh
# 2026-12-28 · macOS Control Center occupied 5000 during validation.
# Use the same .env port as Flask and start only the optional local sandbox
# installed in this workspace. Standard installations use their MySQL service.
set -eu
cd "${0:A:h}"
# 2026-12-28 · A fresh archive has no venv or secrets. The original Mac
# keeps its private socket launcher. New laptops use the portable installer.
if [[ ! -x .local/start-db ]]; then
  if [[ -x .venv/bin/python ]]; then exec .venv/bin/python laptop.py; fi
  exec python3 laptop.py
fi
if [[ -x .local/start-db && -f .local/server.pid ]]; then
  if ! kill -0 "$(cat .local/server.pid)" 2>/dev/null; then .local/start-db; fi
elif [[ -x .local/start-db ]]; then
  .local/start-db
fi
port="$(.venv/bin/python -c 'import config,os;print(int(os.getenv("PORT",5000)))')"
url="http://127.0.0.1:$port"
if curl -fsS "$url/api/public/stats" >/dev/null 2>&1; then
  print "Food Rescue Network is already running at $url"
  open "$url"
else
  print "Open $url in your browser. Press Control-C here to stop Flask."
  (sleep 1.5; open "$url") &
  exec .venv/bin/python run.py
fi
