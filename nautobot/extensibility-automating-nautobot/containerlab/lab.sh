#!/usr/bin/env bash
# Starts or stops an optional device topology. Why it exists: it checks what a deploy needs (containerlab, the
# running lab stack, the image) and says what to do, instead of a long containerlab error.
# Usage: ./lab.sh up|down srlinux|ceos
set -euo pipefail
cd "$(dirname "$0")"
ACTION=${1:-}; TOPO=${2:-}
case "$TOPO" in srlinux|ceos) ;; *) echo "Usage: ./lab.sh up|down srlinux|ceos"; exit 1;; esac
FILE="$TOPO.clab.yml"
command -v containerlab >/dev/null || { echo "ERROR: containerlab is not installed. Run ./install.sh first."; exit 1; }
case "$ACTION" in
  up)
    docker network inspect extensibility-lab_default >/dev/null 2>&1 || { echo "ERROR: the lab is not running. In the kit folder: docker compose up -d --wait"; exit 1; }
    IMAGE=$(sed -n 's/^ *image: *//p' "$FILE")
    if ! docker image inspect "$IMAGE" >/dev/null 2>&1; then
      if [ "$TOPO" = ceos ]; then
        echo "ERROR: the image $IMAGE is not on this machine. NTC does not provide it. To get it:"
        echo "  1. Register at arista.com (free; a business email address is necessary)."
        echo "  2. Support > Software Download: download a cEOS-lab file, for example cEOS64-lab-4.34.2F.tar.xz."
        echo "  3. Upload the file to this codespace (drag it into the Explorer), then:"
        echo "       xz -d cEOS64-lab-*.tar.xz   # only if the file ends in .xz"
        echo "       docker import cEOS64-lab-*.tar $IMAGE"
        exit 1
      fi
      echo "Pulling $IMAGE (about 3 GB, 2 minutes)..."; docker pull -q "$IMAGE"
    fi
    sudo containerlab deploy -t "$FILE" ;;
  down) sudo containerlab destroy -t "$FILE" --cleanup ;;
  *) echo "Usage: ./lab.sh up|down srlinux|ceos"; exit 1 ;;
esac
