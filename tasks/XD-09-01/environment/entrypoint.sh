#!/bin/bash
set -euo pipefail
if [ -d /logs/verifier ]; then
  chown root:root /logs/verifier 2>/dev/null || true
  chmod 0755 /logs/verifier 2>/dev/null || true
fi
up() { python3 -I -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8972/health', timeout=2)" 2>/dev/null; }
if ! up; then
  # The image's own start and Harbor's start-up check can both get here: the lock lets one server run
  nohup flock -n /run/tcb_world.lock python3 -I /opt/world/world.py \
    --config /opt/world/world_config.json \
    --documents /opt/world/documents \
    --state /var/lib/world \
    --port 8972 >/var/log/world.log 2>&1 &
  for _ in $(seq 1 360); do up && break; sleep 0.5; done
  up
fi
exec "$@"
