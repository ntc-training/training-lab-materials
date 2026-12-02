#!/bin/sh
# Creates the empty lab repositories on the first start, then runs the server. The repositories stay in a volume.
# jobs: the Job repository (Lab 2 Jobs, Demo 2). course-data: the data repository (Demo 1 and Lab 2): config_contexts/,
# config_context_schemas/, export_templates/ and jobs/.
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
