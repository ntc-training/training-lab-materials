#!/usr/bin/env bash
# Loads the Golden Config start data into the running Nautobot: location NYC01 and the five lab devices.
# Run it once, after "docker compose up -d --wait". Safe to run again: it uses get_or_create.
# nbshell prints its import list first; this script hides those lines and shows only the seed result.
# It fails, and says so, unless seed.py printed its last line ("devices: ...").
set -uo pipefail
cd "$(dirname "$0")"
out=$(docker compose exec -T nautobot nautobot-server nbshell --command "exec(open('/opt/nautobot/seed/seed.py').read())" 2>&1)
rc=$?
printf '%s\n' "$out" | grep -vE '^(# |from |import )'
if [ $rc -ne 0 ] || ! printf '%s\n' "$out" | grep -q '^devices: '; then
  echo "ERROR: the seed did not finish. Read the lines above. Is Nautobot running? Check with: docker compose ps"
  exit 1
fi
echo "Ready. Five devices at NYC01: csr1, csr2, csr3, eos-leaf1, eos-leaf2."
