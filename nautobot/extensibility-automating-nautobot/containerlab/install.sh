#!/usr/bin/env bash
# Installs containerlab for the OPTIONAL network-device labs. Why it exists: the default labs need no devices, so
# containerlab is opt-in; this script installs one pinned release and checks its SHA-256 before it installs it.
# Tested on GitHub Codespaces (Ubuntu, amd64). Safe to run again.
set -euo pipefail
VERSION=0.82.0
SHA256=770e18f19ef75732eb9f4e362541f509abb2b6eeadde2d5c98140190b19b519a   # checksums.txt of the v0.82.0 release
[ "$(uname -s)" = Linux ] || { echo "ERROR: containerlab needs a Linux host. On a Mac, use GitHub Codespaces or a Linux VM."; exit 1; }
[ "$(uname -m)" = x86_64 ] || { echo "ERROR: this script installs the amd64 package. This machine is $(uname -m)."; exit 1; }
command -v dpkg >/dev/null || { echo "ERROR: no dpkg. Install containerlab $VERSION by hand: https://containerlab.dev/install/"; exit 1; }
if command -v containerlab >/dev/null && containerlab version 2>/dev/null | grep -q "version: $VERSION"; then
  echo "containerlab $VERSION is installed already."; exit 0
fi
DEB=$(mktemp --suffix=.deb)
trap 'rm -f "$DEB"' EXIT
curl -fsSL -o "$DEB" "https://github.com/srl-labs/containerlab/releases/download/v$VERSION/containerlab_${VERSION}_linux_amd64.deb"
echo "$SHA256  $DEB" | sha256sum -c --quiet - || { echo "ERROR: the downloaded package does not match the pinned SHA-256. Not installed."; exit 1; }
sudo dpkg -i "$DEB" >/dev/null
containerlab version | grep -E "version"
