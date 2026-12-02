# Changes the LibreNMS fixture locations to the stadium Site HOU01. Why it exists: the SSoT lab adds the LibreNMS
# devices to the existing stadium tree (Region > Site), not to new locations with names from another data set.
# It stops the build when a fixture does not have the expected locations, so a new fixture version is visible.
import json, sys
RENAME = {"City Hall": "HOU01", "GYM": "HOU01"}
d = sys.argv[1]
path = f"{d}/get_librenms_devices.json"
data = json.load(open(path))
seen = {x.get("location") for x in data["devices"]}
if not seen & set(RENAME):
    raise SystemExit(f"stadium.py: no expected location in {path}: {sorted(map(str, seen))}")
for x in data["devices"]:
    x["location"] = RENAME.get(x.get("location"), x.get("location"))
json.dump(data, open(path, "w"), indent=2)
path = f"{d}/get_librenms_locations.json"
data = json.load(open(path))
kept = [x for x in data["locations"] if x["location"] == "City Hall"]
if len(kept) != 1:
    raise SystemExit(f"stadium.py: expected 1 'City Hall' in {path}, found {len(kept)}")
kept[0]["location"] = "HOU01"
data["locations"], data["count"] = kept, 1
json.dump(data, open(path, "w"), indent=2)
print(f"stadium.py: devices now at {sorted({x.get('location') for x in json.load(open(d + '/get_librenms_devices.json'))['devices']})}; 1 location")
