#!/bin/bash
# 2026-12-28 · Validate both hosts without taking nginx down. Keep the deploy
# hook in the renewal configuration, avoiding manual edits to certificate files.
set -euo pipefail
certbot certonly --non-interactive --agree-tos --register-unsafely-without-email \
    --webroot -w /var/lib/food-rescue/acme --cert-name vikrota.com \
    --keep-until-expiring -d vikrota.com -d www.vikrota.com \
    --deploy-hook 'nginx -t && systemctl reload nginx'
