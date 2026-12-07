#!/usr/bin/env bash
# Simulated deploy (Lab 06): applies each Approved config plan to the device's backup file on the course Git
# server, and sets the plan to Completed. The lab codespace has no devices, so this stands in for Deploy Selected.
# Then run the Perform Configuration Compliance Job again: the feature turns green.
# It fails, and says so, unless seed/sim_deploy.py applied every Approved plan (its exit code; the script also prints
# "simulated: N of M"). A run that applied only some of the Approved plans is not a success.
set -uo pipefail
cd "$(dirname "$0")"
out=$(docker compose exec -T nautobot nautobot-server nbshell --command "exec(open('/opt/nautobot/seed/sim_deploy.py').read())" 2>&1)
rc=$?
printf '%s\n' "$out" | grep -vE '^(# |from |import )'
if [ $rc -ne 0 ]; then
  echo "ERROR: the simulated deploy is not complete. Read the ERROR and SKIP lines above. Plans that were not applied stay Approved."
  echo "No lines at all? Check that Nautobot is running: docker compose ps"
  exit 1
fi
echo "Done. Now run the Perform Configuration Compliance Job again."
