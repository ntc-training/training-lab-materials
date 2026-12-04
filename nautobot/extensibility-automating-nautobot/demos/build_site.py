"""Build one stadium site, its racks and its devices in Nautobot from a YAML file. A second run changes nothing.

Why it exists: Demo 6 and Lab 9. It has five properties: arguments, the token from the environment,
a safe re-run (get, then create), 3.2 results, and logic in a function that a Job can call later.

Usage (in the codespace terminal):
    export NAUTOBOT_URL=http://localhost:8080 NAUTOBOT_TOKEN=<your API token>
    python3 build_site.py DEN01 stadiums.yml
"""

import argparse
import os
import sys

import pynautobot
import yaml


def ensure(endpoint, lookup, create):
    """Get the object that matches `lookup`, or create it. Returns the object and '+' (new) or '=' (already there)."""
    obj = endpoint.get(**lookup)
    if obj:
        return obj, "="
    return endpoint.create(**lookup, **create), "+"


def need(endpoint, what, **lookup):
    """Get one object that must exist already, or stop with a clear line that names it."""
    obj = endpoint.get(**lookup)
    if obj is None:
        sys.exit(f"No {what} {lookup} in Nautobot. Check the name in the YAML file.")
    return obj


def build_site(nb, name, spec):
    """Make the site, its racks and its devices. Returns one line for each object; '+' marks a new object."""
    tenant = need(nb.tenancy.tenants, "tenant", name=spec["tenant"])
    site, mark = ensure(nb.dcim.locations, {"name": name}, {
        "location_type": need(nb.dcim.location_types, "location type", name="Site").id,
        "parent": need(nb.dcim.locations, "parent location", name=spec["parent"]).id,
        "status": "Active", "tenant": tenant.id, "facility": spec.get("facility", "")})
    lines = [(mark, "location", name)]
    for rack_name in spec["racks"]:
        _, mark = ensure(nb.dcim.racks, {"name": rack_name, "location": site.id},
                         {"status": "Active", "tenant": tenant.id, "u_height": 48})
        lines.append((mark, "rack", rack_name))
    for dev in spec["devices"]:
        _, mark = ensure(nb.dcim.devices, {"name": dev["name"], "location": site.id}, {
            "role": need(nb.extras.roles, "role", name=dev["role"]).id,
            "device_type": need(nb.dcim.device_types, "device type", model=dev["device_type"]).id,
            "platform": need(nb.dcim.platforms, "platform", name=dev["platform"]).id,
            "rack": need(nb.dcim.racks, "rack", name=dev["rack"], location=site.id).id,
            "position": dev["position"], "face": "front", "status": "Active", "tenant": tenant.id})
        lines.append((mark, "device", dev["name"]))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("site", help="the stadium name, a key in the YAML file, for example DEN01")
    parser.add_argument("file", help="the YAML file, for example stadiums.yml")
    args = parser.parse_args()
    if not os.environ.get("NAUTOBOT_TOKEN"):
        sys.exit("Set NAUTOBOT_TOKEN to your API token. The script never holds a token.")
    with open(args.file) as f:
        sites = yaml.safe_load(f)
    if args.site not in sites:
        sys.exit(f"No site {args.site!r} in {args.file}. Sites in the file: {', '.join(sites)}")
    spec = sites[args.site]

    nb = pynautobot.api(os.environ.get("NAUTOBOT_URL", "http://localhost:8080").rstrip("/"), token=os.environ["NAUTOBOT_TOKEN"])
    try:
        lines = build_site(nb, args.site, spec)
    except pynautobot.RequestError as err:
        sys.exit(f"Nautobot refused the request: HTTP {err.req.status_code}: {err.error}")
    for mark, kind, name in lines:
        print(f"{mark} {kind:<9}{name}")
    created = sum(mark == "+" for mark, _, _ in lines)
    print(f"{created} created, {len(lines) - created} already there." if created else "No change: everything is already there.")


if __name__ == "__main__":
    main()
