#!/usr/bin/env bash
# Why: login through the codespace address fails with "CSRF verification failed" until Nautobot
# trusts that address and http://localhost:8080. The address changes per codespace, so this script
# writes it at each start into the development/creds.env of every App in the course folder.
# invoke creates creds.env from creds.example.env only on its first run, after the codespace starts,
# so this script creates it the same way first.
set -euo pipefail
course="nautobot/creating-nautobot-apps"
if [ -z "${CODESPACE_NAME:-}" ] || [ -z "${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-}" ]; then
  echo "csrf-origins: not in a codespace, nothing to do"
  exit 0
fi
line="NAUTOBOT_CSRF_TRUSTED_ORIGINS=https://${CODESPACE_NAME}-8080.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN},http://localhost:8080"
found=0
for example in "$course"/*/development/creds.example.env; do
  [ -f "$example" ] || continue
  found=1
  env="${example%creds.example.env}creds.env"
  [ -f "$env" ] || cp "$example" "$env"
  grep -v '^NAUTOBOT_CSRF_TRUSTED_ORIGINS=' "$env" > "$env.tmp" || true
  echo "$line" >> "$env.tmp"
  mv "$env.tmp" "$env"
  echo "csrf-origins: wrote $env"
done
if [ "$found" -eq 0 ]; then
  echo "csrf-origins: no App found in $course"
fi
echo "csrf-origins: after you create a new App, run: bash .devcontainer/creating-nautobot-apps/csrf-origins.sh"
