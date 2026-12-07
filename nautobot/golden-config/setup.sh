#!/usr/bin/env bash
# Prepares the Golden Config lab environment once: the Nautobot configuration file and the .env passwords file.
# Why it exists: each learner gets their own random Nautobot passwords; no Nautobot password is in the course files.
# The one fixed value is the lab device login (GC_DEVICE_*), which is not a Nautobot login.
# Shape copied from the Nautobot Fundamentals kit setup.sh: change both when a shared part changes.
# Safe to run again: it never replaces nautobot_config.py or the passwords in .env. In GitHub Codespaces it sets
# NAUTOBOT_ALLOWED_HOSTS and NAUTOBOT_CSRF_TRUSTED_ORIGINS in .env again on each run.
set -euo pipefail
cd "$(dirname "$0")"
# A failed step must not leave a half-written file behind; on success mv has already moved them.
trap 'rm -f nautobot_config.py.tmp .env.tmp' EXIT
command -v docker >/dev/null || { echo "ERROR: Docker is not installed. Open the lab in GitHub Codespaces (Lab 01)."; exit 1; }
VERSION=$(sed -n 's/^ARG NAUTOBOT_VERSION=//p' Dockerfile)
[ -n "$VERSION" ] || { echo "ERROR: no ARG NAUTOBOT_VERSION line in Dockerfile"; exit 1; }
# The base image is the Dockerfile FROM line, so the Python suffix is written in one place only.
IMAGE=$(sed -n 's/^FROM //p' Dockerfile | sed "s/\${NAUTOBOT_VERSION}/$VERSION/")
[ -n "$IMAGE" ] || { echo "ERROR: no FROM line in Dockerfile"; exit 1; }

if [ ! -f nautobot_config.py ]; then
  echo "Copying the default configuration from the Nautobot $VERSION image..."
  docker run --rm --entrypoint cat "$IMAGE" /opt/nautobot/nautobot_config.py > nautobot_config.py.tmp ||
    { echo "ERROR: could not read /opt/nautobot/nautobot_config.py from the image"; exit 1; }
  grep -q '^# PLUGINS = \[\]' nautobot_config.py.tmp || { echo "ERROR: the configuration file has no PLUGINS section"; exit 1; }
  # The Golden Config start state has no app. Lab 02 adds Golden Config to this PLUGINS line.
  cat >> nautobot_config.py.tmp <<'PY'

# Golden Config lab apps (added by setup.sh). Lab 02 adds the app names here.
PLUGINS = []
PY
  mv nautobot_config.py.tmp nautobot_config.py
fi

if [ ! -f .env ]; then
  command -v openssl >/dev/null || { echo "ERROR: openssl is not installed. Install it, then run setup.sh again."; exit 1; }
  # Make every value before .env exists, so a failed command cannot leave an empty password in .env.
  rnd() { openssl rand -hex "$1" || { echo "ERROR: openssl rand failed. .env was not created." >&2; exit 1; }; }
  DB_PW=$(rnd 16); SECRET=$(rnd 32); ADMIN_PW=$(rnd 8); TOKEN=$(rnd 20)
  umask 077
  # NAUTOBOT_ALLOWED_HOSTS: Nautobot splits this value on spaces, not commas.
  cat > .env.tmp <<ENV
NAUTOBOT_DB_HOST=postgres
NAUTOBOT_DB_NAME=nautobot
NAUTOBOT_DB_USER=nautobot
NAUTOBOT_DB_PASSWORD=$DB_PW
NAUTOBOT_REDIS_HOST=redis
NAUTOBOT_SECRET_KEY=$SECRET
NAUTOBOT_ALLOWED_HOSTS="localhost 127.0.0.1"
NAUTOBOT_CREATE_SUPERUSER=true
NAUTOBOT_SUPERUSER_NAME=admin
NAUTOBOT_SUPERUSER_EMAIL=admin@example.com
NAUTOBOT_SUPERUSER_PASSWORD=$ADMIN_PW
NAUTOBOT_SUPERUSER_API_TOKEN=$TOKEN
ENV
  mv .env.tmp .env
  echo "Created .env with new random passwords."
fi
# Device credentials for the Golden Config Secrets (Lab 02). Lab 03 gives the devices a Secrets Group, and from then
# on every Golden Config Job reads these two variables, also the Jobs that need no device: without them, Generate
# Intended fails with SecretValueNotFoundError. The values are the lab device login (the optional cEOS path uses it).
# Added only when missing, so running setup.sh again is safe and an older .env gets them too.
# A learner can edit .env by hand and leave no newline at the end. A line appended then joins the last line, so add
# the newline first. setup.sh itself always writes .env with a final newline.
endnl() { [ -z "$(tail -c1 .env)" ] || echo >> .env; }
for kv in GC_DEVICE_USERNAME=ntc GC_DEVICE_PASSWORD=ntc123; do
  grep -q "^${kv%%=*}=" .env || { endnl; echo "$kv" >> .env; echo "Added ${kv%%=*} to .env (lab device login)."; }
done
# In GitHub Codespaces, the browser opens Nautobot at https://<codespace>-8080.app.github.dev. Nautobot must accept
# that host name, or the page shows "Bad Request (400)". The Codespaces proxy also sends the login form with the
# origin http://localhost:8080, so Nautobot must trust that origin too, or the login shows "CSRF failure".
# Both values are written to .env each run, so running setup.sh again is safe.
if [ -n "${CODESPACE_NAME:-}" ]; then
  CS_HOST="${CODESPACE_NAME}-8080.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}"
  sed -i.bak -e '/^NAUTOBOT_ALLOWED_HOSTS=/d' -e '/^NAUTOBOT_CSRF_TRUSTED_ORIGINS=/d' .env
  rm -f .env.bak
  endnl
  printf 'NAUTOBOT_ALLOWED_HOSTS="localhost 127.0.0.1 %s"\nNAUTOBOT_CSRF_TRUSTED_ORIGINS=https://%s,http://localhost:8080\n' \
    "$CS_HOST" "$CS_HOST" >> .env
  echo "Codespaces: Nautobot accepts https://${CS_HOST}"
fi
echo "Ready. Next: docker compose up -d --wait"
echo "Your admin password: run  grep SUPERUSER_PASSWORD .env | cut -d= -f2"
