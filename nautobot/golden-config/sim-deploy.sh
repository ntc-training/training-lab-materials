#!/usr/bin/env bash
# Simulated deploy (Lab 06): applies each Approved config plan to the device's backup file on the course Git
# server, and sets the plan to Completed. The lab codespace has no devices, so this stands in for Deploy Selected.
# Then run the Perform Configuration Compliance Job again: the feature turns green.
# It fails, and says so, unless seed/sim_deploy.py printed its last line ("simulated: N") with N above 0.
set -uo pipefail
cd "$(dirname "$0")"
out=$(docker compose exec -T nautobot nautobot-server nbshell --command "exec(open('/opt/nautobot/seed/sim_deploy.py').read())" 2>&1)
rc=$?
printf '%s\n' "$out" | grep -vE '^(# |from |import )'
if [ $rc -ne 0 ] || ! printf '%s\n' "$out" | grep -qE '^simulated: [1-9]'; then
  echo "ERROR: the simulated deploy did not apply a plan. Read the lines above. Is Nautobot running? Check with: docker compose ps"
  exit 1
fi
echo "Done. Now run the Perform Configuration Compliance Job again."
