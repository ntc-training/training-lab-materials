#!/bin/sh
# Creates the empty lab repositories on the first start, then runs the server. The repositories stay in a volume.
# jobs: the Job repository (Demo 4, Labs 6 and 7). course-data: the data repository (Demo 2, Labs 3 and 4):
# config_contexts/, config_context_schemas/, export_templates/, jobs/ and custom_validators.py.
set -eu
for name in jobs course-data; do
  repo="/srv/git/$name.git"
  if [ ! -d "$repo" ]; then
    git init --bare --initial-branch=main "$repo" >/dev/null
    git -C "$repo" config http.receivepack true
    echo "Created $repo"
  fi
done
exec python -u /app/server.py
