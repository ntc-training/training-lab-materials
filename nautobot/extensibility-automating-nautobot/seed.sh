#!/usr/bin/env bash
# Loads the WEANPA start data into the running Nautobot (the Fundamentals stadium data). Run it once, after
# "docker compose up -d --wait". Safe to run again: it stops when the data exists.
set -euo pipefail
cd "$(dirname "$0")"
docker compose exec -T nautobot nautobot-server nbshell --command "exec(open('/opt/nautobot/seed/seed.py').read())"
