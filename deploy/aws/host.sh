#!/bin/bash
# 2026-12-28 · Only for a fresh dedicated Ubuntu 26.04 instance. See docs/AWS.md.
# The host has 1 GiB. Leave room for the OS during package setup and hash checks.
set -euo pipefail
test "$(id -u)" -eq 0
. /etc/os-release
test "$ID:$VERSION_ID" = ubuntu:26.04
if ! test -f /swap-food-rescue; then
    install -m 0600 /dev/null /swap-food-rescue
    fallocate -l 1G /swap-food-rescue
    mkswap /swap-food-rescue
fi
grep -q '^/swap-food-rescue ' /proc/swaps || swapon /swap-food-rescue
grep -q '^/swap-food-rescue ' /etc/fstab || echo '/swap-food-rescue none swap sw 0 0' >> /etc/fstab
# 2026-12-28 · Keep the demo’s disk available for MySQL. Limit journal growth.
install -d /etc/systemd/journald.conf.d
printf '[Journal]\nSystemMaxUse=120M\nRuntimeMaxUse=32M\n' > /etc/systemd/journald.conf.d/food-rescue.conf
systemctl restart systemd-journald
export DEBIAN_FRONTEND=noninteractive
apt-get -q update
apt-get -y --no-install-recommends install nginx mysql-server python3-venv certbot
# 2026-12-28 · No inbound database port. Ubuntu socket-authenticated root is for offline setup only.
install -m 0644 mysql.cnf /etc/mysql/mysql.conf.d/zz-food-rescue.cnf
mysqld --validate-config
systemctl restart mysql
systemctl enable --now mysql nginx certbot.timer
mysql --protocol=socket -e "SELECT VERSION(),@@skip_networking,@@innodb_buffer_pool_size;SELECT User,plugin FROM mysql.user WHERE User='root'"
# 2026-12-28 · Only the ACME challenge and a maintenance response can be served before TLS is active.
install -d /var/lib/food-rescue/acme
install -m 0644 bootstrap.conf /etc/nginx/sites-available/food-rescue
ln -sfn /etc/nginx/sites-available/food-rescue /etc/nginx/sites-enabled/food-rescue
if [ "$(readlink /etc/nginx/sites-enabled/default || true)" = /etc/nginx/sites-available/default ]; then
    unlink /etc/nginx/sites-enabled/default
fi
nginx -t
systemctl reload nginx
free -m
