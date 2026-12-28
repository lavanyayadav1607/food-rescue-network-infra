#!/bin/bash
# 2026-12-28 · The single-disk demo needs protection from accidental edits.
# Atomic daily snapshots retain the main data, exclude disposable Lab races
# and cannot recover from loss of the instance volume. See docs/AWS.md.
set -euo pipefail
umask 077
dir=/var/backups/food-rescue
install -d -m 0700 "$dir"
dest="$dir/$(date -u +%F).sql.gz"
temp=$(mktemp "$dir/.snapshot-XXXXXX")
trap 'rm -f "$temp"' EXIT
mysqldump --protocol=socket --single-transaction --set-gtid-purged=OFF --no-tablespaces --routines --triggers --databases food_rescue_network | gzip -1 > "$temp"
gzip -t "$temp"
mv -f "$temp" "$dest"
find "$dir" -type f -name '????-??-??.sql.gz' -mtime +6 -delete
