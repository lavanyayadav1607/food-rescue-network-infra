#!/bin/bash
# 2026-12-28 · Operate on the new dedicated instance only. A code update uses
# the same database and secrets. See docs/AWS.md for rollout and rollback.
set -euo pipefail
base=/opt/food-rescue
release=$(pwd -P)
test "$EUID" = 0
[[ "$release" = "$base"/releases/* ]]
test ! -e .env
test -s app/static/js/react-ui.js
test -s /etc/letsencrypt/live/vikrota.com/fullchain.pem
if ! id -u foodrescue >/dev/null 2>&1; then
    useradd --system --home /nonexistent --shell /usr/sbin/nologin foodrescue
fi
if [ ! -x "$base/venv/bin/python" ]; then python3 -m venv "$base/venv"; fi
"$base/venv/bin/python" -m pip install --disable-pip-version-check --only-binary=:all: -q -r deploy/aws/runtime.txt
"$base/venv/bin/python" -m pip check
# 2026-12-28 · Prevent interactive password output from entering the terminal
# during automated install. Python writes the handoff to a root-only tmpfs file.
if [[ ${1:-} = --first-install ]]; then
    "$base/venv/bin/python" deploy/aws/seed.py </dev/null
fi
test -s /etc/food-rescue/app.env
ln -sfn "$release" "$base/next"
mv -Tf "$base/next" "$base/current"
install -m 0644 deploy/aws/food-rescue*.service deploy/aws/food-rescue-backup.timer /etc/systemd/system/
systemctl daemon-reload
systemctl enable food-rescue.service food-rescue-backup.timer
systemctl restart food-rescue
systemctl start food-rescue-backup.timer
# 2026-12-28 · Test the new socket and database before enabling public traffic.
curl -fsS --retry-connrefused --retry 6 --retry-all-errors --retry-delay 2 --unix-socket /run/food-rescue/web.sock -H 'Host: vikrota.com' http://localhost/healthz
install -m 0644 deploy/aws/nginx.conf /etc/nginx/sites-available/food-rescue
nginx -t
systemctl reload nginx
systemctl start food-rescue-backup.service
