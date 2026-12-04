import os
import sys

import requests

url = os.environ.get("NAUTOBOT_URL", "http://localhost:8080").rstrip("/")
token = os.environ.get("NAUTOBOT_TOKEN")
if not token:
    sys.exit("Set NAUTOBOT_TOKEN first.")
site = sys.argv[1] if len(sys.argv) > 1 else "HOU01"
headers = {"Authorization": f"Token {token}", "Accept": "application/json"}
next_url = f"{url}/api/dcim/devices/"
params = {"location": site, "depth": 1, "limit": 2}   # a small page, to show the paging
names = []
while next_url:
    reply = requests.get(next_url, headers=headers, params=params, timeout=30)
    params = None   # the "next" link already holds the query
    if reply.status_code != 200:
        sys.exit(f"HTTP {reply.status_code}: {reply.text[:200]}")
    page = reply.json()
    names += [d["name"] for d in page["results"]]
    next_url = page["next"]
print(f"{len(names)} devices in {site}: {', '.join(sorted(names))}")
